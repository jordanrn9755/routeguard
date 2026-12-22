import os, logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import httpx
from django.core.cache import cache
log=logging.getLogger(__name__)
class WeatherApi:
 key=os.getenv('WEATHERAPI_KEY',''); endpoint='https://api.weatherapi.com/v1/forecast.json'; timeout=httpx.Timeout(connect=4,read=12,write=4,pool=4)
 def one(self,lon,lat):
  ck=f'weatherapi:{lat:.3f}:{lon:.3f}'
  if (v:=cache.get(ck)) is not None:return v
  if not self.key:return RuntimeError('WeatherAPI fallback is not configured')
  try:
   with httpx.Client(timeout=self.timeout) as c:r=c.get(self.endpoint,params={'key':self.key,'q':f'{lat},{lon}','days':3,'aqi':'no','alerts':'no'})
   if r.status_code==429: cache.set('weatherapi:cooldown',True,max(60,int(r.headers.get('Retry-After','3600'))));return RuntimeError('WeatherAPI cooldown active')
   r.raise_for_status(); hs=[h for d in r.json()['forecast']['forecastday'] for h in d['hour']]
   v={'time':[datetime.fromtimestamp(h['time_epoch'],timezone.utc).strftime('%Y-%m-%dT%H:00') for h in hs],'wind_speed_10m':[h['wind_mph'] for h in hs],'rain':[h['precip_in'] if float(h.get('snow_cm') or 0)==0 else 0 for h in hs],'snowfall':[float(h.get('snow_cm') or 0)/2.54 for h in hs],'temperature_2m':[h['temp_f'] for h in hs],'weather_code':[h['condition']['code'] for h in hs]};cache.set(ck,v,1800);return v
  except (httpx.HTTPError,KeyError,ValueError) as e:log.warning('weatherapi_error kind=%s',type(e).__name__);return RuntimeError('WeatherAPI forecast unavailable')
 def many(self,points):
  out=[None]*len(points)
  with ThreadPoolExecutor(max_workers=3) as p:
   jobs={p.submit(self.one,lon,lat):i for i,(lon,lat) in enumerate(points)}
   for j in as_completed(jobs):out[jobs[j]]=j.result()
  return out
