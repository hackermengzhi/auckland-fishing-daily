"""Hourly activity scoring recovered from Global Tide 6.2.1.
This is an environmental heuristic, not fish detections or catch probability.
"""
import math
from lunardate import LunarDate


def season_weight(day):
    md=(day.month,day.day)
    if (3,14)<=md<=(4,11) or (9,22)<=md<=(11,9):
        return 3.5
    if (3,5)<=md<=(5,22) or (8,7)<=md<=(12,23):
        return 2.5
    return 2.0


def hourly_activity(day,points,peaks,sunrise,sunset):
    lunar=LunarDate.from_solar_date(day.year,day.month,day.day)
    tide_class='spring' if lunar.day in (1,2,3,15,16,17) else 'neap' if lunar.day in (8,9,10,22,23,24) else 'middle'
    base=season_weight(day)+{'spring':4,'middle':3,'neap':0}[tide_class]
    stage_weights={0:0,1:1,2:1,3:2,4:2,5:3,6:4,7:4,8:4,9:4,10:0,-1:4,-2:4,-3:4,-4:4,-5:3,-6:2,-7:2,-8:1,-9:1,-10:0}
    bins=[[] for _ in range(24)]
    rise=sunrise.hour*60+sunrise.minute;setting=sunset.hour*60+sunset.minute
    for h,value in points:
        if not 0<=h<24:
            continue
        minute=round(h*60)
        before,after=next((a,b) for a,b in zip(peaks,peaks[1:]) if a[0]<=h<=b[0])
        fraction=(value-before[1])/(after[1]-before[1])
        # Math.rint in the App uses ties-to-even, as does Python round.
        stage=round(fraction*10)*(1 if after[1]>before[1] else -1)
        light=3 if rise-30<=minute<=rise+60 or setting-60<=minute<=setting+30 else 1
        bins[minute//60].append(stage_weights[stage]+light)
    if any(len(values)!=12 for values in bins):
        raise ValueError('Activity needs twelve five-minute tide samples per hour')
    levels=[math.floor((base+sum(values)/12)/16*10+.5) for values in bins]
    windows=[];start=None
    for hour,level in enumerate(levels+[0]):
        if level>=7 and start is None:
            start=hour
        if level<7 and start is not None:
            windows.append([start,hour]);start=None
    return {'hourly_scores':levels,'blue_windows':windows,'lunar_day':lunar.day,'tide_class':tide_class}
