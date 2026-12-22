import httpx
from django.core.cache import cache
class OpenMeteo:
    params={'hourly':'wind_speed_10m,rain,snowfall,temperature_2m,weather_code','wind_speed_unit':'mph','temperature_unit':'fahrenheit','precipitation_unit':'inch','timezone':'UTC','forecast_days':16}
    def hourly(self, lat, lon):
        key=f'weather:{lat:.3f}:{lon:.3f}'
        if cached:=cache.get(key): return cached
        params={**self.params,'latitude':lat,'longitude':lon}
        with httpx.Client(timeout=10) as c:
            r=c.get('https://api.open-meteo.com/v1/forecast',params=params); r.raise_for_status(); data=r.json()['hourly']; cache.set(key,data,1800); return data
    def many_hourly(self, points):
        """Open-Meteo supports comma-separated coordinates; one bounded request for the field."""
        uncached=[]; results=[None]*len(points)
        for i,(lon,lat) in enumerate(points):
            cached=cache.get(f'weather:{lat:.3f}:{lon:.3f}')
            if cached: results[i]=cached
            else: uncached.append((i,lon,lat))
        if uncached:
            params={**self.params,'latitude':','.join(str(x[2]) for x in uncached),'longitude':','.join(str(x[1]) for x in uncached)}
            with httpx.Client(timeout=18) as c:
                r=c.get('https://api.open-meteo.com/v1/forecast',params=params); r.raise_for_status(); data=r.json()
            data=data if isinstance(data,list) else [data]
            for (i,lon,lat),item in zip(uncached,data):
                results[i]=item['hourly']; cache.set(f'weather:{lat:.3f}:{lon:.3f}',results[i],1800)
        return results
