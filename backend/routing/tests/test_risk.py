import pytest
from routing.services.risk_engine import Risk, assess, wind, rain, snow
@pytest.mark.parametrize('v,e',[(24.99,Risk.LOW),(25,Risk.MODERATE),(34.99,Risk.MODERATE),(35,Risk.HIGH),(44.99,Risk.HIGH),(45,Risk.SEVERE),(54.99,Risk.SEVERE),(55,Risk.NO_TRAVEL)])
def test_wind(v,e): assert wind(v)==e
@pytest.mark.parametrize('v,e',[(.09,Risk.LOW),(.10,Risk.MODERATE),(.25,Risk.HIGH),(.50,Risk.SEVERE),(1,Risk.SEVERE),(1.01,Risk.NO_TRAVEL)])
def test_rain(v,e): assert rain(v)==e
@pytest.mark.parametrize('v,e',[(.49,Risk.LOW),(.5,Risk.MODERATE),(1,Risk.HIGH),(2,Risk.SEVERE),(3,Risk.SEVERE),(3.01,Risk.NO_TRAVEL)])
def test_snow(v,e): assert snow(v)==e
def test_strict_load_boundaries():
 assert assess(45,0,0,50,30000).level==Risk.SEVERE
 assert assess(45,0,0,50,30001).level==Risk.NO_TRAVEL
 assert assess(35,0,0,50,40000).level==Risk.HIGH
 assert assess(35,0,0,50,40001).level==Risk.SEVERE
def test_missing_unknown(): assert assess(None,0,0,50,1).level is None
