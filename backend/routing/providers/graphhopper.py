import os, httpx
from math import cos, radians
class GraphHopper:
    base='https://graphhopper.com/api/1/route'
    def _request(self, points, alternative=False):
        key=os.getenv('GRAPHHOPPER_API_KEY')
        if not key: raise RuntimeError('Routing is not configured. Set GRAPHHOPPER_API_KEY on the backend.')
        params=[*[("point",f"{p['latitude']},{p['longitude']}") for p in points],('profile','car'),('points_encoded','false'),('key',key)]
        if alternative: params += [('algorithm','alternative_route'),('alternative_route.max_paths','3'),('alternative_route.max_weight_factor','1.6'),('alternative_route.max_share_factor','0.85')]
        with httpx.Client(timeout=12) as c:
            r=c.get(self.base,params=params); r.raise_for_status(); return r.json()['paths']
    def alternatives(self, origin, destination):
        raw=self._request([origin,destination],alternative=True)
        paths=[]
        for candidate in raw:
            if all(self._distinct(candidate, existing) for existing in paths): paths.append(candidate)
        if len(paths)>=3:return paths
        # A bounded real-routing fallback: route via points on opposite sides of
        # the corridor midpoint. GraphHopper snaps each to an accessible road.
        mid_lat=(origin['latitude']+destination['latitude'])/2; mid_lon=(origin['longitude']+destination['longitude'])/2
        dlat=30/69; dlon=30/(69*max(.2,cos(radians(mid_lat))))
        candidates=[{'latitude':mid_lat+dlat,'longitude':mid_lon-dlon},{'latitude':mid_lat-dlat,'longitude':mid_lon+dlon}]
        best=paths[0] if paths else None
        for via in candidates:
            try: candidate=self._request([origin,via,destination])[0]
            except (httpx.HTTPError,IndexError): continue
            if best and candidate['distance']>best['distance']*1.8: continue
            if not all(self._distinct(candidate,p) for p in paths): continue
            paths.append(candidate)
            if len(paths)==3: break
        return paths
    @staticmethod
    def _distinct(a,b):
        """Reject substantial geometry overlap using coarse, order-independent cells."""
        cells=lambda p:{(round(x/0.04),round(y/0.04)) for x,y in p['points']['coordinates'][::max(1,len(p['points']['coordinates'])//250)]}
        aa,bb=cells(a),cells(b); overlap=len(aa&bb)/max(1,min(len(aa),len(bb)))
        return overlap<.85
