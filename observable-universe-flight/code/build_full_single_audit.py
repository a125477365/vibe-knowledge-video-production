#!/usr/bin/env python3
"""Full-film single-spline design audit. No recording.
Measured centres (location export) + gen_v9 solar geometry in location frame
+ measured galactic geometry. Outputs audit_full_single.json."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_v9
BASE = '.'
loc=json.load(open(f'{BASE}/loc_measurements_full.json'))
sol=np.array(loc['loc_sol_center']['pos_km'])
def C(k):
    key='loc_jup_center' if k=='jupiter' else f'loc_{k}_center'
    return np.array(loc[key]['pos_km'])-sol
LY=9.4607304725808e12; AU=1.495978707e8; PC=3.08567758149137e13
eps=math.radians(23.4392811); s,c=math.sin(eps),math.cos(eps)
R=np.array([[0,-s,-c],[0,c,-s],[1,0,0.0]])
planets=['earth','mars','jupiter','saturn','uranus','neptune','pluto']
design_err={}
for k in list(gen_v9._H_REAL):
    gen_v9._H_REAL[k]=R@gen_v9._H_REAL[k]
for k in planets:
    design_err[k]=round(float(np.linalg.norm(gen_v9._H_REAL[k]-C(k))))
    gen_v9._H_REAL[k]=C(k)
gen_v9.S={k:-gen_v9.norm(v) for k,v in gen_v9._H_REAL.items()}
gen_v9.S['mw_dir']=[0.25,0.15,0.957]; gen_v9.S['m31_dir']=[0.25,0.15,0.957]
phases,meta=gen_v9.build()
solar=[]
for i,k in enumerate(planets):
    g=meta['geom'][k]; fly=meta['flies'][k]
    arc=math.degrees(fly.phi) if hasattr(fly,'phi') else None
    solar.append(dict(planet=k,dist_sol_AU=round(float(np.linalg.norm(C(k))/AU),3),
        design_err_km=design_err[k],flyby_radius_km=round(float(gen_v9.RF_MULT*gen_v9.PRAD[k])),
        entry_illum_dot=round(float(np.dot(g['ne'],g['s'])),3),
        exit_sun_dot=round(float(np.dot(g['nx'],g['s'])),3),arc_deg=round(arc,1) if arc else None))
phase_table=[dict(t0=round(p['t0'],1),T=round(p['T'],1),name=p['name']) for p in phases]
gal_defs=[('proxima',107280.0),('orion',12*LY),('horsehead',3.5*LY),('lagoon',55*LY),
          ('eagle',35*LY),('omega',86*LY),('galcenter',50*LY)]
gal=[]; prev=np.zeros(3); prevdir=None
for k,Rvis in gal_defs:
    d=C(k)-prev; leg=float(np.linalg.norm(d)); u=d/leg
    turn=None if prevdir is None else round(math.degrees(math.acos(np.clip(np.dot(prevdir,u),-1,1))),1)
    b=min((40.0 if k=='proxima' else 1.8)*Rvis,0.08*leg)
    gal.append(dict(target=k,dist_sol_ly=round(float(np.linalg.norm(C(k))/LY),1),
        leg_ly=round(leg/LY,1),turn_deg=turn,flyby_offset_km=float(f'{b:.4g}'),
        offset_frac_leg=round(b/leg,5)))
    prev,prevdir=C(k),u
mw=C('milkyway')
galaxies={}
for k in ['m31','lmc','smc']:
    galaxies[k]=dict(dist_from_mw_ly=round(float(np.linalg.norm(C(k)-mw)/LY)),
                     dist_from_sol_ly=round(float(np.linalg.norm(C(k))/LY)))
d_m31=gen_v9.norm(C('m31')-mw)
# exit direction: away from MW, roughly perpendicular to MW->M31, biased away from Sol side
away=gen_v9.norm(mw)
e_out=gen_v9.norm(away-d_m31*np.dot(away,d_m31))
audit=dict(
 measured_centres={k:dict(rel_sol_pc=(C(k)/PC).tolist(),dist_sol_ly=float(np.linalg.norm(C(k))/LY))
                   for k in planets+[g[0] for g in gal_defs]+['milkyway','m31','lmc','smc']},
 solar=solar,galactic=gal,galaxies=galaxies,
 mw_centre_vs_galcenter_km=round(float(np.linalg.norm(C('milkyway')-C('galcenter')))),
 e_out_location_frame=e_out.tolist(),
 total_old_design_s=round(meta['total'],1),phase_table=phase_table,
 spline=dict(body='Sol',parent='Milky Way',follow_quat='identity',
   pos_unit='pc rel Sol centre, location frame',knot_dt_s=0.1,
   knots_full=round(meta['total']/0.1)+1,
   max_pos_pc_universe_end=float(f"{2.75*46.5e9*LY/PC:.4g}"),
   note='pos written 17 significant digits; Catmull-Rom across 15 orders of magnitude needs a short far-scale probe before full record'),
 risks=[
  'galactic legs/turns from measured centres differ completely from fake design chain: route timing/speeds must be recomputed, turns 36-114deg at flybys',
  'solar lookback aim to measured Proxima, not design P',
  'universe end: old design 2.75R_obs flies out; user wants stop at boundary look back - redesign to ~1.0-1.2R_obs with early decel',
  'labels/orbits cannot switch mid-spline: post overlays projected from same timeline',
  'waypoint label text unreadable in probe: post overlay labels',
  'flyby camera tracking up to ~21deg/s in EMJ probe; cruise turn limit 6deg/s',
 ])
json.dump(audit,open(f'{BASE}/audit_full_single.json','w'),indent=1)
print(json.dumps({k:audit[k] for k in ['solar','galactic','galaxies','mw_centre_vs_galcenter_km','total_old_design_s','spline']},indent=1))
