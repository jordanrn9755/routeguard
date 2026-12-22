from dataclasses import dataclass
from enum import IntEnum
from typing import Optional

class Risk(IntEnum): LOW=0; MODERATE=1; HIGH=2; SEVERE=3; NO_TRAVEL=4
@dataclass(frozen=True)
class RiskResult:
    level: Optional[Risk]
    reasons: list[str]
def wind(v):
    return Risk.LOW if v<25 else Risk.MODERATE if v<35 else Risk.HIGH if v<45 else Risk.SEVERE if v<55 else Risk.NO_TRAVEL
def rain(v):
    return Risk.LOW if v<.10 else Risk.MODERATE if v<.25 else Risk.HIGH if v<.50 else Risk.SEVERE if v<=1 else Risk.NO_TRAVEL
def snow(v):
    return Risk.LOW if v<.5 else Risk.MODERATE if v<1 else Risk.HIGH if v<2 else Risk.SEVERE if v<=3 else Risk.NO_TRAVEL
def assess(wind_mph:float|None, rain_in:float|None, snow_in:float|None, temp_f:float|None, load_lbs:float)->RiskResult:
    if any(v is None for v in (wind_mph,rain_in,snow_in,temp_f)): return RiskResult(None,['Weather coverage is incomplete; risk is unknown.'])
    values=[wind(wind_mph),rain(rain_in),snow(snow_in)]
    reasons=[]
    if wind_mph>=55: values.append(Risk.NO_TRAVEL); reasons.append(f'No-travel wind risk: {wind_mph:g} mph.')
    elif wind_mph>=45 and load_lbs>30000: values.append(Risk.NO_TRAVEL); reasons.append(f'No-travel wind risk: {wind_mph:g} mph with load above 30,000 lbs.')
    elif wind_mph>=35 and load_lbs>40000: values.append(Risk.SEVERE); reasons.append(f'Severe wind risk: {wind_mph:g} mph with load above 40,000 lbs.')
    level=max(values)
    labels={Risk.MODERATE:'Moderate',Risk.HIGH:'High',Risk.SEVERE:'Severe',Risk.NO_TRAVEL:'No-travel'}
    if not reasons and level>Risk.LOW: reasons.append(f'{labels[level]} weather risk based on forecast conditions.')
    if not reasons: reasons.append('Forecast conditions are low risk.')
    return RiskResult(level,reasons)
