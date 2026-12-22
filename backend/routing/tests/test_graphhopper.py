from routing.providers.graphhopper import GraphHopper

def path(coords): return {'points':{'coordinates':coords}}
def test_duplicate_geometry_is_rejected_by_overlap_metric():
    base=path([[-74+i*.01,40-i*.01] for i in range(100)])
    duplicate=path([[-74+i*.01,40-i*.01] for i in range(100)])
    distinct=path([[-74+i*.01,41-i*.01] for i in range(100)])
    assert not GraphHopper._distinct(duplicate,base)
    assert GraphHopper._distinct(distinct,base)
