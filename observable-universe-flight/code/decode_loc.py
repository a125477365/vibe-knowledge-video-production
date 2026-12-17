import json,re,math
import numpy as np
raw=json.load(open('loc_measurements_raw.json'))
# add mars center manually from first save
raw['loc_mars_center']='Pos\t\t(-16BBFC2FE376A200 -6EB1AF6E8D78500 -82461C03A26BB800)\nRot\t\t(-1 0 0 0)'
def dec(s): return int(s[1:],16)*(1 if s[0]=='+' else -1)/2**80
out={}
for k,v in raw.items():
    m=re.search(r'Pos\s+\(([^)]+)\)',v); r=re.search(r'Rot\s+\(([^)]+)\)',v)
    if m:
        pos=[dec(x) for x in m.group(1).split()]
        out[k]=dict(pos_pc=pos,pos_km=[x*3.08567758149137e13 for x in pos],rot=[float(x) for x in r.group(1).split()] if r else None)
for k in sorted(out): print(k,[round(x/1.495978707e8,6) for x in out[k]['pos_km']],'AU rot',out[k]['rot'])
json.dump(out,open('loc_measurements.json','w'),indent=1)
# axis deltas
for body in ['sol','earth','mars','jup']:
    c=np.array(out[f'loc_{body}_center']['pos_km'])
    for ax in 'xyz':
        d=(np.array(out[f'loc_{body}_{ax}']['pos_km'])-c)/1.495978707e8
        print(body,ax,'delta AU',np.round(d,6))
