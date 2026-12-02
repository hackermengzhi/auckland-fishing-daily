"""13-constituent OLAT harmonic prediction for the Auckland report point.
Numerical equations independently expressed from the OTPS-style method used by
Global Tide 6.2.1. No application binaries or authentication are required.
"""
import math
import struct
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NAMES = ('m2','s2','n2','k2','k1','o1','p1','q1','m4','ms4','mn4','mm','mf')
FREQ = (1.405189e-4,1.454441e-4,1.378797e-4,1.458423e-4,7.292117e-5,6.759774e-5,7.252295e-5,6.495854e-5,2.810377e-4,2.85963e-4,2.783984e-4,2.6392e-6,5.3234e-6)
PHASE = (1.731557546,0,6.050721243,3.487600001,.173003674,1.558553872,6.110181633,5.877717569,3.463115091,1.731557546,1.499093481,1.96402161,1.756042456)
TZ=ZoneInfo('Pacific/Auckland')

def f32(x):
    return struct.unpack('f',struct.pack('f',x))[0]

def nodal(mjd):
    jd=mjd+2400000.5
    year=datetime.fromtimestamp((mjd-40587)*86400,ZoneInfo('UTC')).year
    dt=67.5+(year-2015)*.3
    t=(jd+dt/86400-2451545)/36525
    p=((-1.249172e-5*t-.01032)*t+4069.0137287)*t+83.3532465
    n=((2.22222e-6*t+.0020708)*t-1934.136261)*t+125.04452
    rad=.017453292522222223
    sn,cn=f32(math.sin(n*rad)),f32(math.cos(n*rad))
    s2,c2=f32(math.sin(2*n*rad)),f32(math.cos(2*n*rad))
    s3,c3=f32(math.sin(2*p*rad)),f32(math.cos(2*p*rad))
    terms={
      'm2':complex(1-.03731*cn+.00052*c2,-.03731*sn+.00052*s2),
      's2':1+0j,
      'k2':complex(1+.2853*cn+.0324*c2,-.3108*sn-.0324*s2),
      'k1':complex(1+.1158*cn-.0028*c2,-.1554*sn+.0031*s2),
      'o1':complex(1+.1886*cn-.0058*c2-.0065*c3,.1886*sn-.0058*s2-.0065*s3),
      'p1':complex(1-.0112*cn,-.0112*sn),
      'q1':complex(1+.1886*cn,.1886*sn),
      'mm':complex(1-.1308*cn-.0534*c3-.0219*math.cos((2*p-n)*rad),-.0534*s3-.0219*math.sin((2*p-n)*rad)),
      'mf':complex(1+.04324*c3+.41465*cn+.03873*c2,-.04324*s3-.41465*sn-.03873*s2),
    }
    terms['n2']=terms['ms4']=terms['m2']
    terms['m4']=terms['mn4']=terms['m2']**2
    return terms

def minor(mjd,hc):
    d=mjd-51544.4993
    s,h,p,n=((218.3164+13.17639648*d)%360,(280.4661+.98564736*d)%360,(83.3535+.11140353*d)%360,(125.0445-.05295377*d)%360)
    a=15*(mjd%1)*24; b=2*a
    args=[a-4*s+h+2*p-90,a-4*s+3*h-90,a-3*s+3*h-p-90,a-s+h-p+90,a-s+h+p+90,a-s+3*h-p+90,a-2*h+282.8-90,a+3*h+90,a+s-h+p+90,a+s+h-p+90,a+2*s+h+90,b-4*s+2*h+2*p,b-4*s+4*h,b-3*s+4*h-p,b-s+p+180,b-s+2*h-p+180,b-s+2*h+p,b-h+282.8]
    q,o,k,nn,m,ss=(hc[x] for x in ('q1','o1','k1','n2','m2','s2'))
    amps=[.263*q-.0252*o,.297*q-.0264*o,.164*q+.0048*o,.014*o+.0101*k,.0389*o+.0282*k,.0064*o+.006*k,.003*o+.0171*k,-.0015*o+.0152*k,-.0065*o+.0155*k,-.0389*o+.0836*k,-.0431*o+.0613*k,.264*nn-.0253*m,.298*nn-.0264*m,.165*nn+.00487*m,.004*m+.0074*ss,.0131*m+.0326*ss,.0033*m+.0082*ss,.0585*ss]
    sn,cn=math.sin(math.radians(n)),math.cos(math.radians(n));s2,c2=math.sin(math.radians(2*n)),math.cos(math.radians(2*n))
    factors=[1.]*18; offsets=[0.]*18
    def mag(x,y):return math.hypot(x,y)
    def ang(x,y):return math.degrees(math.atan2(y,x))
    for i in (1,2,3):factors[i]=mag(1+.189*cn-.0058*c2,.189*sn-.0058*s2)
    for i,c in [(4,.185),(5,.201),(6,.221),(10,.198),(17,.441)]:factors[i]=mag(1+c*cn,c*sn)
    factors[11]=mag(1+.64*cn+.134*c2,.64*sn+.134*s2)
    for i in (12,13,14,16):factors[i]=mag(1-.0373*cn,.0373*sn)
    for i in (0,1,2):offsets[i]=ang(1+.189*cn-.0058*s2,.189*sn-.0058*s2)
    offsets[3]=ang(1+.185*cn,.185*sn)
    for i,c in [(4,.201),(5,.221),(9,.198),(17,.441)]:offsets[i]=ang(1+c*cn,-c*sn)
    offsets[10]=ang(1+.64*cn+.134*c2,-.64*sn-.134*s2)
    for i in (11,12,13,15):offsets[i]=ang(1-.0373*cn,-.0373*sn)
    return sum(f*(z.real*math.cos(math.radians(a+u))-z.imag*math.sin(math.radians(a+u))) for z,f,a,u in zip(amps,factors,args,offsets))

def height(mjd,coefficients,datum):
    hc=dict(zip(NAMES,[complex(*v) for v in coefficients]));n=nodal(mjd)
    total=float(datum)+minor(mjd,hc)
    for name,w,p in zip(NAMES,FREQ,PHASE):
        z=n[name];theta=w*(mjd-48622)*86400+p+math.atan2(z.imag,z.real)
        c=hc[name];total+=abs(z)*(c.real*math.cos(theta)-c.imag*math.sin(theta))
    return total

def predict(day,coefficients,datum):
    start=datetime.combine(day,datetime.min.time(),TZ)
    points=[]
    for minute in range(-1440,2881,5):
        when=start+timedelta(minutes=minute)
        points.append((minute/60,height(when.timestamp()/86400+40587,coefficients,datum)))
    peaks=[p for i,p in enumerate(points) if 0<i<len(points)-1 and (p[1]-points[i-1][1])*(points[i+1][1]-p[1])<0]
    return points,peaks
