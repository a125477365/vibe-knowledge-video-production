#!/usr/bin/env python3
"""Full one-take by probe fix8 method (user-approved 2026-12-16):
- ONE header at top only (dark deep-space exposure, orbits off);
  no Date/exposure/label resets between segments.
- 18 v9 splines back-to-back in manifest order. Non-last segment plays
  spline t=[0, T_manifest] (cut 8s before its unit end, while next
  target still far); next segment plays from its preroll t=0, which is
  the same global instant (start_next-8). Last segment plays full
  [0, T+12] incl. preroll+tail. Recorded total = 976.7346+12 = 988.7346s;
  encode trims 8s head + 4s tail -> manifest 976.7346s, HUD offset +8s.
- Waypoints per segment, fix8-minimal (home ref + current + next);
  solar_lookback keeps all planet labels (orbit identification);
  mw_recede/uni_a keep 3-galaxy set; uni_b Milky Way only.
  Waypoint switching at seams only; exposure never re-set.
- Orbits: off everywhere except solar_lookback (planets only, moons off),
  switched at its seams.
- Preload script: flyby-middle slice of each body segment played once
  (not recorded) so planet/moon/DSO textures are resident before record.
"""
import json, re, os
TAG=os.environ.get('RUN_TAG','fix9')
BASE = '.'
MF=json.load(open(f'{BASE}/manifest_v9.json'))['units']
WPS={
 'earth':['太阳','地球','火星'],'mars':['太阳','火星','木星'],
 'jupiter':['太阳','木星','土星'],'saturn':['太阳','土星','天王星'],
 'uranus':['太阳','天王星','海王星'],'neptune':['太阳','海王星','冥王星'],
 'pluto':['太阳','冥王星'],
 'solar_lookback':['太阳','地球','火星','木星','土星','天王星','海王星','冥王星'],
 'proxima':['太阳系','比邻星','猎户座大星云'],'orion':['太阳系','猎户座大星云','马头星云'],
 'horsehead':['太阳系','马头星云','礁湖星云'],'lagoon':['太阳系','礁湖星云','鹰状星云'],
 'eagle':['太阳系','鹰状星云','欧米伽星团'],'omega':['太阳系','欧米伽星团','银河系中心'],
 'galcenter':['太阳系','银河系中心','银河系'],
 'mw_recede':['银河系','仙女座星系','大麦哲伦云','小麦哲伦云'],
 'uni_a':['银河系','仙女座星系','大麦哲伦云','小麦哲伦云'],
 'uni_b':['银河系']}
# waypoint definition lines harvested from source segment headers
WP_LINE={}
for m in MF:
    for l in open(f"{BASE}/se_v9/{m['key']}.se"):
        mm=re.match(r'Waypoint "([^"]+)"',l)
        if mm and mm.group(1) not in WP_LINE: WP_LINE[mm.group(1)]=l.strip()
HEADER=['// onetake fix8 full: single header, seams 8s early, dark unified exposure, orbits off except solar_lookback',
'Date "1982.03.31 00:00:00"','StartTime','TimeScale 0','PauseMusic','FOV 45',
'HideAllDialogs','HideAllToolbars','Hide SelPointer','Hide Vectors','Show Markers','Show Labels',
'Set LabelsSize 1.2','Set MarkersSize 1.2']
for k in ['Planets','Moons','Suns','Stars','Nebulae','Galaxies','Clusters','DwarfPlanets','Asteroids','Comets','Barycenters','DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets','Moons','DwarfPlanets','Asteroids','Comets','Suns','Barycenters','DwarfMoons','Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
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
    knots=list(knots)
    if hold>0 and knots: knots.append(re.sub(r'^\(\d+\.\d+',f'({dur:.3f}',knots[-1]))
    out=['ClearSplinePaths',f'SplinePath "{name}" {{']
    for l in meta:
        if l.startswith('Duration '): out.append(f'Duration {dur:.4f}')
        elif l.startswith('SplinePath '): continue
        else: out.append(l)
    out.append('SplineData {'); out+=knots; out+=['}','}',
        f'Select "{name}"','Goto { Time 0 }',f'PlaySplinePath "{name}"',f'Wait {dur:.4f}']
    return out
def wp_block(key):
    return ['ClearWaypoints']+[WP_LINE[n] for n in WPS[key]]
# spline-time window [lo,hi] per segment. Seam global = start-8+hi.
# Planets: [0,T] seam=end-8 in cruise (fix8). Pluto/galaxy units end in
# flyby, so seam=end+4 (prev plays full incl tail, next starts t=12,
# 4s into cruise lookback, both targets far) -- same fix8 principle:
# switch only when targets are far, never mid-flyby/approach.
WIN={'earth':(12,52.4352),'mars':(0,60.7669),'jupiter':(0,61.4405),
 'saturn':(0,65.4688),'uranus':(0,60.0042),'neptune':(0,70.1904),
 'pluto':(0,41.467),'solar_lookback':(12,90.0),'proxima':(0,60.0),
 'orion':(12,57.7204),'horsehead':(12,51.4257),'lagoon':(12,50.2398),
 'eagle':(12,51.7189),'omega':(12,52.8902),'galcenter':(12,52.9665),
 'mw_recede':(12,55.0),'uni_a':(0,45.0),'uni_b':(0,25.3)}
def build_full(path):
    lines=list(HEADER)+['// HEAD_WAIT trim 8s in encode','Wait 8']; total=0.0; rows=[]
    for n,m in enumerate(MF):
        key,T=m['key'],m['duration']; last=(n==len(MF)-1)
        meta,knots=parse(key)
        lo,hiw=WIN[key]; hi=hiw-lo
        ks=[re.sub(r'^\(\d+\.\d+',f'({kt(l)-lo:.3f}',l) for l in knots if lo-1e-9<=kt(l)<=hiw+1e-9]
        if key=='solar_lookback':
            # labels: planet names until film 7:18 (global438, spline t46.227), then only 太阳系
            lines+=wp_block(key)
            lines+=['Set ShowOrbitsPlanets true','Show Orbits']
            ka=[re.sub(r'^\(\d+\.\d+',f'({kt(l)-lo:.3f}',l) for l in knots if lo-1e-9<=kt(l)<=46.227]
            lines+=spline_block(f'{TAG}_solar_a',meta,ka,46.227-lo)
            lines+=['ClearWaypoints',WP_LINE['太阳系']]
            kb=[re.sub(r'^\(\d+\.\d+',f'({kt(l)-46.227:.3f}',l) for l in knots if 46.227<=kt(l)<=hiw+1e-9]
            lines+=spline_block(f'{TAG}_solar_b',meta,kb,hiw-46.227)
        else:
            lines+=wp_block(key)
            if key=='proxima':
                lines+=['Set ShowOrbitsPlanets false','Hide Orbits']
            hold=12.0 if key=='uni_b' else 0.0
            lines+=spline_block(f'{TAG}_{key}',meta,ks,hi+hold,hold=hold)
            hi=hi+hold
        rows.append((key,T,hi,len(ks),lo,hiw))
        total+=hi; print(key,'play',round(hi,4),'knots',len(ks),'cum',round(total,4))
    open(path,'w').write('\n'.join(lines)+'\n')
    print('TOTAL',round(total,4),'->',path)
    return rows,total
def build_preload(path):
    lines=list(HEADER); total=0.0
    for m in MF:
        key,T=m['key'],m['duration']
        if key in ('solar_lookback','uni_a'): continue
        meta,knots=parse(key)
        if key=='uni_b': lo,hi=8+T-24,8+T+4
        else: lo,hi=8+T*0.32,8+T*0.32+18
        ks=[]
        for l in knots:
            if lo<=kt(l)<=hi:
                ks.append(re.sub(r'^\(\d+\.\d+',f'({kt(l)-lo:.3f}',l))
        dur=hi-lo
        lines+=wp_block(key)
        lines+=spline_block(f'{TAG}pre_{key}',meta,ks,dur)
        total+=dur; print('preload',key,round(dur,1),'knots',len(ks))
    open(path,'w').write('\n'.join(lines)+'\n')
    print('PRELOAD TOTAL',round(total,1),'->',path)
    return total
if __name__=='__main__':
    os.makedirs(f'{BASE}/se_v9x',exist_ok=True)
    build_full(f'{BASE}/se_v9x/onetake_fix9.se')
    build_preload(f'{BASE}/se_v9x/preload_fix9.se')
