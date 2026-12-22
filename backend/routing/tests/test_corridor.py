from routing.services.corridor import corridor_points, frames
def hourly(): return {'time':['2026-12-22T10:00','2026-12-22T11:00'],'wind_speed_10m':[25,55],'rain':[.1,0],'snowfall':[0,0],'temperature_2m':[40,40]}
def test_corridor_is_bounded_and_surrounds_geometry():
 p=corridor_points([[-87.6,41.8],[-86.7,36.1]])
 assert 3 <= len(p) <= 81 and any(x != -87.6 for x,y in p)
def test_frames_select_requested_hour():
 data=frames([(-87.6,41.8)],[hourly()],20000,'2026-12-22T10:30:00Z',2)
 assert data[0]['geojson']['features'][0]['properties']['risk']==1
 assert data[1]['geojson']['features'][0]['properties']['risk']==4
