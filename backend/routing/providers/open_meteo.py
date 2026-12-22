import logging, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import httpx
from django.core.cache import cache
from routing.providers.weatherapi import WeatherApi
log=logging.getLogger(__name__)
class OpenMeteo:
    endpoint='https://api.open-meteo.com/v1/forecast'
    params={'hourly':'wind_speed_10m,rain,snowfall,temperature_2m,weather_code','wind_speed_unit':'mph','temperature_unit':'fahrenheit','precipitation_unit':'inch','timezone':'UTC','forecast_days':16}
    batch_size=max(1,min(25,int(os.getenv('OPEN_METEO_BATCH_SIZE','20')))); workers=max(1,min(3,int(os.getenv('OPEN_METEO_MAX_CONCURRENCY','3')))); timeout=httpx.Timeout(connect=4,read=12,write=4,pool=4)
    def _fetch(self,batch):
        if cache.get('open_meteo:cooldown'):
            log.warning('open_meteo_cooldown_active batch=%d',len(batch)); return [RuntimeError('Open-Meteo cooldown active')]*len(batch)
        params={**self.params,'latitude':','.join(str(x[2]) for x in batch),'longitude':','.join(str(x[1]) for x in batch)}; started=time.monotonic()
        for attempt in range(3):
            try:
                with httpx.Client(timeout=self.timeout) as client: response=client.get(self.endpoint,params=params)
                if response.status_code==429:
                    try: retry_after=max(1,int(float(response.headers.get('Retry-After','60'))))
                    except ValueError: retry_after=60
                    cache.set('open_meteo:cooldown',True,retry_after); log.warning('open_meteo_rate_limited batch=%d duration_ms=%d retry_after=%d',len(batch),int((time.monotonic()-started)*1000),retry_after)
                    return [RuntimeError('Open-Meteo cooldown active')]*len(batch)
                response.raise_for_status(); data=response.json(); data=data if isinstance(data,list) else [data]
                log.info('open_meteo_success batch=%d status=%d duration_ms=%d remaining=%s',len(batch),response.status_code,int((time.monotonic()-started)*1000),response.headers.get('X-RateLimit-Remaining')); return [item['hourly'] for item in data]
            except (httpx.TimeoutException,httpx.ConnectError,httpx.NetworkError) as exc: log.warning('open_meteo_transport_error batch=%d kind=%s duration_ms=%d',len(batch),type(exc).__name__,int((time.monotonic()-started)*1000))
            except httpx.HTTPStatusError as exc:
                log.warning('open_meteo_http_error batch=%d status=%d message=%s duration_ms=%d',len(batch),exc.response.status_code,exc.response.reason_phrase[:80],int((time.monotonic()-started)*1000))
                if 400<=exc.response.status_code<500: break
            except (ValueError,KeyError) as exc: log.warning('open_meteo_response_error batch=%d kind=%s duration_ms=%d',len(batch),type(exc).__name__,int((time.monotonic()-started)*1000)); break
            if attempt<2: time.sleep(.4*(2**attempt))
        return [RuntimeError('Open-Meteo forecast unavailable')]*len(batch)
    def hourly(self,lat,lon): return self.many_hourly([(lon,lat)])[0]
    def many_hourly(self,points):
        uncached=[]; results=[None]*len(points)
        for i,(lon,lat) in enumerate(points):
            value=cache.get(f'weather:{lat:.3f}:{lon:.3f}')
            if value is not None: results[i]=value
            else: uncached.append((i,lon,lat))
        batches=[uncached[i:i+self.batch_size] for i in range(0,len(uncached),self.batch_size)]
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            futures={pool.submit(self._fetch,b):b for b in batches}
            for future in as_completed(futures):
                batch=futures[future]
                try: values=future.result()
                except Exception: values=[RuntimeError('Open-Meteo forecast unavailable')]*len(batch)
                for (index,lon,lat),value in zip(batch,values):
                    results[index]=value
                    if not isinstance(value,Exception): cache.set(f'weather:{lat:.3f}:{lon:.3f}',value,1800)
        failed=[i for i,value in enumerate(results) if isinstance(value,Exception)]
        if failed and WeatherApi.key and not cache.get('weatherapi:cooldown'):
            fallback=WeatherApi().many([points[i] for i in failed])
            for index,value in zip(failed,fallback): results[index]=value
        return results
