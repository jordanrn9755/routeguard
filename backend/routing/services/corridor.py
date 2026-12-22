"""Bounded, real-forecast sampling for the route weather field."""
from datetime import datetime, timezone
from math import cos, radians
from routing.services.risk_engine import assess

MAX_POINTS = 81
def corridor_points(coordinates, spacing_miles=18, half_width_miles=18):
    """Return a deterministic, bounded strip of points surrounding road geometry."""
    step=max(1, len(coordinates)//max(1, MAX_POINTS//3))
    bases=coordinates[::step]
    if coordinates[-1] != bases[-1]: bases.append(coordinates[-1])
    points=[]
    for lon,lat in bases:
        # latitude/longitude degree offsets: three samples across the corridor.
        dlat=half_width_miles/69.0; dlon=half_width_miles/(69.0*max(.1,cos(radians(lat))))
        for x,y in ((lon-dlon,lat),(lon,lat),(lon+dlon,lat+dlat),(lon+dlon,lat-dlat)):
            key=(round(x,4),round(y,4))
            if key not in points: points.append(key)
            if len(points)>=MAX_POINTS: return points
    return points

def frames(points, forecasts, load_lbs, start_time, hours=49):
    start=datetime.fromisoformat(start_time.replace('Z','+00:00')).astimezone(timezone.utc).replace(minute=0,second=0,microsecond=0)
    output=[]
    for offset in range(hours):
        wanted=(start.timestamp()+offset*3600)
        features=[]
        for (lon,lat),hourly in zip(points,forecasts):
            if isinstance(hourly,Exception): continue
            times=hourly.get('time',[])
            iso=datetime.fromtimestamp(wanted,tz=timezone.utc).strftime('%Y-%m-%dT%H:00')
            idx=times.index(iso) if iso in times else -1
            if idx<0: continue
            result=assess(hourly['wind_speed_10m'][idx],hourly['rain'][idx],hourly['snowfall'][idx],hourly['temperature_2m'][idx],load_lbs)
            features.append({'type':'Feature','geometry':{'type':'Point','coordinates':[lon,lat]},'properties':{'risk':int(result.level) if result.level is not None else None,'wind_mph':hourly['wind_speed_10m'][idx],'rain_in_per_hr':hourly['rain'][idx],'snow_in_per_hr':hourly['snowfall'][idx],'temperature_f':hourly['temperature_2m'][idx]}})
        output.append({'time':datetime.fromtimestamp(wanted,tz=timezone.utc).isoformat(),'geojson':{'type':'FeatureCollection','features':features}})
    return output
