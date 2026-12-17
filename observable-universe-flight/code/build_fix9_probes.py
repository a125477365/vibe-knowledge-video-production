#!/usr/bin/env python3
"""fix9 probes: default exposure (user 2026-12-16), all body types shown.
A earth bright departure, B solar continuous lookback + labels->太阳系 only,
C nebula/MW visibility, D universe edge stop + lookback hold."""
import json, re, os
TAG=os.environ.get('RUN_TAG','fix9')
BASE = '.'
MF=json.load(open(f'{BASE}/manifest_v9.json'))['units']
WP_LINE={}
for m in MF:
    for l in open(f"{BASE}/se_v9/{m['key']}.se"):
        mm=re.match(r'Waypoint "([^"]+)"',l)
        if mm and mm.group(1) not in WP_LINE: WP_LINE[mm.group(1)]=l.strip()
HEADER=['// fix9 probe: DEFAULT exposure, all body types shown, no dark crush',
'Date "1982.03.31 00:00:00"','StartTime','TimeScale 0','PauseMusic','FOV 45',
'HideAllDialogs','HideAllToolbars','Hide SelPointer','Hide Vectors','Show Markers','Show Labels',
'Set LabelsSize 1.2','Set MarkersSize 1.2']
for k in ['Planets','Moons','Suns','Stars','Nebulae','Galaxies','Clusters','DwarfPlanets','Barycenters','DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
for k in ['Asteroids','Comets']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets','Moons','DwarfPlanets','Asteroids','Comets','Suns','Barycenters','DwarfMoons','Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
# SpaceEngine defaults: ExposureComp 0, DSOBrightness 1; magn limits opened
HEADER+=['Set ExposureComp 0','Set DSOBrightness 1','Set GalaxyMagnLimit 10',
'Set NebulaMagnLimit 10','Set ClusterMagnLimit 10','Set StarMagnLimit 8',
'Hide Orbits','Set ShowLabelsWaypoints true']
def parse(key):
    txt=open(f'{BASE}/se_v9/{key}.se').read().splitlines()
    i=txt.index('ClearSplinePaths')
    j=next(n for n,l in enumerate(txt) if l.startswith('Select '))
    block=txt[i:j]
    knots=[l for l in block if l.startswith('(')]
    meta=[l for l in block if not l.startswith('(') and l not in ('}','SplineData {','ClearSplinePaths')]
    return meta,knots
def kt(l): return float(l[1:].split(',')[0])
def spline_block(name,meta,knots,dur,hold=0.0):
    ks=list(knots)
    if hold>0 and ks:
        last=ks[-1]
        ks.append(re.sub(r'^\(\d+\.\d+',f'({dur:.3f}',last))
    out=['ClearSplinePaths',f'SplinePath "{name}" {{']
    for l in meta:
        if l.startswith('Duration '): out.append(f'Duration {dur:.4f}')
        elif l.startswith('SplinePath '): continue
        else: out.append(l)
    out.append('SplineData {'); out+=ks; out+=['}','}',
        f'Select "{name}"','Goto { Time 0 }',f'PlaySplinePath "{name}"',f'Wait {dur:.4f}']
    return out
def wp(names): return ['ClearWaypoints']+[WP_LINE[n] for n in names]
def seg(lines,key,lo,hi,wps,hold=0.0,name=None):
    meta,knots=parse(key)
    ks=[re.sub(r'^\(\d+\.\d+',f'({kt(l)-lo:.3f}',l) for l in knots if lo-1e-9<=kt(l)<=hi+1e-9]
    lines+=wp(wps)
    dur=hi-lo+hold
    lines+=spline_block(name or f'{TAG}_{key}',meta,ks,dur,hold=hold)
    print(key,lo,hi,'play',round(dur,2),'knots',len(ks))
    return dur
def build(path,fn):
    lines=list(HEADER)+['// HEAD_WAIT','Wait 8']; total=fn(lines)+8
    open(path,'w').write('\n'.join(lines)+'\n')
    print(path,'TOTAL',round(total,2),'frames@24',int(total*24))
    return total
os.makedirs(f'{BASE}/se_v9x',exist_ok=True)
# A earth: spline t8=global0 approach start; earth full + mars preroll/approach
build(f'{BASE}/se_v9x/probe_fix9_earth.se',lambda L:
  seg(L,'earth',12,52.4352,['太阳','地球','火星'])+seg(L,'mars',0,28,['太阳','火星','木星']))
# B solar: pluto full, solar from t8 (continuous, no 4s jump), split at film438
# solar spline t at global438 = 438-399.7729+8 = 46.227; then only 太阳系 label
def probe_b(L):
    t=seg(L,'pluto',8,41.467,['太阳','冥王星'])
    L+=['Set ShowOrbitsPlanets true','Show Orbits']
    t+=seg(L,'solar_lookback',8,46.227,['太阳','地球','火星','木星','土星','天王星','海王星','冥王星'],name=f'{TAG}_solar_a')
    t+=seg(L,'solar_lookback',46.227,90.0,['太阳系'],name=f'{TAG}_solar_b')
    return t
build(f'{BASE}/se_v9x/probe_fix9_solar.se',probe_b)
# C nebula + MW full view
build(f'{BASE}/se_v9x/probe_fix9_nebula_mw.se',lambda L:
  seg(L,'orion',8,57.7204,['太阳系','猎户座大星云','马头星云'])
 +seg(L,'mw_recede',8,55.0,['银河系','仙女座星系','大麦哲伦云','小麦哲伦云']))
# D universe edge: uni_a full + uni_b to global~900 (t25.3) + 12s hold lookback
build(f'{BASE}/se_v9x/probe_fix9_universe.se',lambda L:
  seg(L,'uni_a',0,45.0,['银河系','仙女座星系','大麦哲伦云','小麦哲伦云'])
 +seg(L,'uni_b',0,25.3,['银河系'],hold=12.0))
