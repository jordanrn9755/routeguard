from datetime import datetime, timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from routing.providers.graphhopper import GraphHopper
from routing.providers.open_meteo import OpenMeteo
from routing.services.checkpoints import generate
from routing.services.risk_engine import assess, Risk
from routing.services.recommendation import recommend
from routing.services.corridor import corridor_points, frames

def err(message, code=status.HTTP_400_BAD_REQUEST): return Response({'error':{'message':message}},status=code)
class HealthView(APIView):
    def get(self,request): return Response({'status':'ok','service':'routeguard'})
class GeocodeView(APIView):
    def get(self,request):
        q=request.query_params.get('q','').strip()
        if len(q)<2:return err('Query must be at least 2 characters.')
        import httpx
        with httpx.Client(timeout=6) as c:
            r=c.get('https://photon.komoot.io/api/',params={'q':q,'limit':5}); r.raise_for_status()
        return Response([{'name':f['properties'].get('name','Unknown')+', '+f['properties'].get('state','')+', '+f['properties'].get('country',''),'latitude':f['geometry']['coordinates'][1],'longitude':f['geometry']['coordinates'][0]} for f in r.json()['features']])
class AnalyzeView(APIView):
    def post(self,request):
        body=request.data
        try:
            origin,destination=body['origin'],body['destination']; load=float(body['load_weight_lbs']); interval=float(body.get('sampling_interval_miles',25)); departure=datetime.fromisoformat(body['departure_time'].replace('Z','+00:00'))
            if not (0<=load<=200000 and interval in (10,25,50)): raise ValueError('Invalid load or sampling interval.')
            if origin['latitude']==destination['latitude'] and origin['longitude']==destination['longitude']: raise ValueError('Origin and destination must differ.')
        except (KeyError,ValueError,TypeError) as e:return err(str(e) or 'Invalid analysis request.')
        try: paths=GraphHopper().alternatives(origin,destination)
        except Exception as e:return err(str(e),status.HTTP_503_SERVICE_UNAVAILABLE)
        routes=[]
        for i,p in enumerate(paths):
            checkpoints,total=generate(p['points']['coordinates'],interval,departure,p['time']/1000)
            weather=OpenMeteo()
            try: responses=weather.many_hourly([(c['longitude'],c['latitude']) for c in checkpoints])
            except Exception as exc: responses=[exc]*len(checkpoints)
            known=0; bins={x:0. for x in ['low','moderate','high','severe','no_travel','unknown']}; weighted=0
            for n,(c,w) in enumerate(zip(checkpoints,responses)):
                c['id']=f'r{i+1}-c{n+1}'; c['represented_segment_miles']=(checkpoints[n+1]['distance_miles']-c['distance_miles']) if n<len(checkpoints)-1 else 0
                if isinstance(w,Exception): result=assess(None,None,None,None,load); values={}
                else:
                    hour=c['eta'][:13]+':00'; idx=w['time'].index(hour) if hour in w['time'] else -1
                    values={} if idx<0 else {'wind_mph':w['wind_speed_10m'][idx],'rain_in_per_hr':w['rain'][idx],'snow_in_per_hr':w['snowfall'][idx],'temperature_f':w['temperature_2m'][idx]}
                    result=assess(values.get('wind_mph'),values.get('rain_in_per_hr'),values.get('snow_in_per_hr'),values.get('temperature_f'),load)
                c.update(values); c['risk']=result.level.name if result.level is not None else 'UNKNOWN'; c['risk_explanation']=' '.join(result.reasons)
                name=c['risk'].lower(); bins[name]+=c['represented_segment_miles']
                if result.level is not None: known+=c['represented_segment_miles']; weighted+=c['represented_segment_miles']*int(result.level)
            summary={f'{k}_miles':round(v,2) for k,v in bins.items()}; summary.update({'weather_coverage':round(100*known/total,1) if total else 0,'weighted_average_risk':round(weighted/known,2) if known else None,'maximum_risk':max((c['risk'] for c in checkpoints),key=lambda x: {'LOW':0,'MODERATE':1,'HIGH':2,'SEVERE':3,'NO_TRAVEL':4,'UNKNOWN':5}[x]),'checkpoint_count':len(checkpoints)})
            routes.append({'id':f'route-{i+1}','name':f'Route {chr(65+i)}','geometry':{'type':'Feature','properties':{},'geometry':p['points']},'distance_miles':round(p['distance']/1609.344,1),'duration_seconds':round(p['time']/1000),'arrival_time':checkpoints[-1]['eta'],'checkpoints':checkpoints,'summary':summary})
        rec,explanation=recommend(routes)
        return Response({'routes':routes,'recommended_route_id':rec,'recommendation_explanation':explanation,'provider':{'routing':'GraphHopper','weather':'Open-Meteo'},'analysis_timestamp':datetime.now(timezone.utc).isoformat(),'warnings':[] if rec else ['Weather-based routing is advisory. Check official road restrictions and closures.']})
class CorridorView(APIView):
    def post(self,request):
        try:
            submitted=request.data['geometry']; geometry=(submitted.get('geometry') or submitted)['coordinates']; load=float(request.data['load_weight_lbs']); departure=request.data['departure_time']
            if len(geometry)<2 or not 0<=load<=200000: raise ValueError('Invalid route geometry or load.')
            points=corridor_points(geometry)
            forecast=OpenMeteo().many_hourly(points)
            return Response({'points':len(points),'frames':frames(points,forecast,load,departure),'provider':'Open-Meteo','units':{'wind':'mph','rain':'in/hour','snow':'in/hour','temperature':'F'}})
        except (KeyError,ValueError,TypeError) as e: return err(str(e) or 'Invalid corridor request.')
        except Exception: return err('Weather corridor provider is temporarily unavailable.',status.HTTP_503_SERVICE_UNAVAILABLE)
