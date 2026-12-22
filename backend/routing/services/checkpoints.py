from datetime import timedelta
from math import asin, cos, radians, sin, sqrt
R=3958.7613
def miles(a,b):
    la,lo=map(radians,a); lb,lbng=map(radians,b); dlat=lb-la; dlon=lbng-lo
    return 2*R*asin(sqrt(sin(dlat/2)**2+cos(la)*cos(lb)*sin(dlon/2)**2))
def point(a,b,ratio): return (a[0]+(b[0]-a[0])*ratio,a[1]+(b[1]-a[1])*ratio)
def generate(coords, interval, departure, duration_seconds):
    pts=[tuple(reversed(c)) for c in coords]; total=sum(miles(a,b) for a,b in zip(pts,pts[1:])); out=[]; target=0.; traversed=0.
    out.append({'latitude':pts[0][0],'longitude':pts[0][1],'distance_miles':0.,'eta':departure.isoformat()})
    for a,b in zip(pts,pts[1:]):
        seg=miles(a,b)
        while target+interval <= traversed+seg:
            target+=interval; p=point(a,b,(target-traversed)/seg); out.append({'latitude':p[0],'longitude':p[1],'distance_miles':target,'eta':(departure+timedelta(seconds=duration_seconds*target/total)).isoformat()})
        traversed+=seg
    if out[-1]['distance_miles'] < total-.001: out.append({'latitude':pts[-1][0],'longitude':pts[-1][1],'distance_miles':total,'eta':(departure+timedelta(seconds=duration_seconds)).isoformat()})
    return out,total
