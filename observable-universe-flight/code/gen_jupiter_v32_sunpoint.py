import math, numpy as np, json, os
# v32 sun-point validation (user correction 2026-12-14 20:08):
# Do NOT hide moons. Calculate the Sun direction from the actual in-game
# Jupiter->Sol geometry calibrated by sunscan19, point the camera exactly
# along that azimuth/elevation, and distinguish the Sun from Jupiter's moons
# by (a) exact centre direction and (b) glare. A second phase then uses the
# game's own Select Sol + Center as an independent same-centre check.
s_raw=np.array([0.4092421052210333,-0.834986355363796,-0.3678568820486321])  # ephemeris 2026-03-04 Jupiter->Sol, equatorial/spline frame
s=s_raw/np.linalg.norm(s_raw)                 # Jupiter -> Sol unit vector
az=math.degrees(math.atan2(s[1],s[0]))        # spline-frame azimuth from +X toward +Y
el=math.degrees(math.asin(s[2]))              # spline-frame elevation above XY plane
u=np.cross(s,np.array([0,0,1.0])); u/=np.linalg.norm(u)
w=np.cross(u,s)
n=np.cross(s,u); n/=np.linalg.norm(n)
Rj=69911.0; PC=3.085677581e13
# Camera on anti-Sun side of Jupiter, laterally offset so Jupiter/moons sit
# left of frame while the Sun is exact centre. Distances in Jupiter radii.
cam=-42.0*s-22.0*u+3.0*w
dist=float(np.linalg.norm(cam))
dir_jup=-cam/dist
sep=math.degrees(math.acos(float(np.clip(dir_jup@s,-1,1))))
def quat_from_forward(f, up_hint):
    f=f/np.linalg.norm(f); r=np.cross(f,up_hint); r/=np.linalg.norm(r); up=np.cross(r,f)
    m=np.column_stack([r,up,-f]); tr=np.trace(m)
    if tr>0:
        S=math.sqrt(tr+1)*2; q=np.array([0.25*S,(m[2,1]-m[1,2])/S,(m[0,2]-m[2,0])/S,(m[1,0]-m[0,1])/S])
    else:
        i=np.argmax(np.diag(m))
        if i==0:
            S=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q=np.array([(m[2,1]-m[1,2])/S,0.25*S,(m[0,1]+m[1,0])/S,(m[0,2]+m[2,0])/S])
        elif i==1:
            S=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q=np.array([(m[0,2]-m[2,0])/S,(m[0,1]+m[1,0])/S,0.25*S,(m[1,2]+m[2,1])/S])
        else:
            S=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q=np.array([(m[1,0]-m[0,1])/S,(m[0,2]+m[2,0])/S,(m[1,2]+m[2,1])/S,0.25*S])
    return q/np.linalg.norm(q)
q=quat_from_forward(s,n)
# Project Jupiter for the QC note (FOV 45 vertical, 16:9).
r=np.cross(s,n); r/=np.linalg.norm(r); up=np.cross(r,s)
x=float(dir_jup@r/(dir_jup@s)); y=float(dir_jup@up/(dir_jup@s))
jup_sx=50+50*x/(math.tan(math.radians(22.5))*16/9)
jup_sy=50-50*y/math.tan(math.radians(22.5))
header='''StartTime
TimeScale 1
PauseMusic
FOV 45
HideAllDialogs
HideAllToolbars
Hide SelPointer
Hide Vectors
Show Markers
Show Labels
Set LabelsSize 1.3
Set MarkersSize 1.2
Set ShowLabelsPlanets true
Set ShowLabelsMoons true
Set ShowLabelsSuns true
Set ShowLabelsStars false
Set ShowLabelsDwarfPlanets false
Set ShowLabelsDwarfMoons false
Set ShowLabelsAsteroids false
Set ShowLabelsComets false
Set ShowLabelsBarycenters false
Set ShowLabelsClusters false
Set ShowLabelsNebulae false
Set ShowLabelsGalaxies false
Set ShowConstelLabels false
Set ShowOrbitsPlanets false
Set ShowOrbitsMoons true
Set ShowOrbitsDwarfPlanets false
Set ShowOrbitsAsteroids false
Set ShowOrbitsComets false
Set ShowOrbitsSuns false
Set ShowOrbitsBarycenters false
Set LensFlareBright 1.0
Set PseudoFlareBright 1.0
Set PointFlareBright 1.0
Set BloomBright 0.3
Set ExposureComp 0.0
ClearWaypoints
Set ShowLabelsWaypoints true
Waypoint "太阳" { Parent "Sol" Pos (0, 0, 0) Label true Visible true LabelColor (1.0, 0.9, 0.4, 1.0) }
'''
DUR=6.0
L=[header+'DeleteSplinePath "sunpoint29"\nDeleteSplinePath "sunpoint30"\nDeleteSplinePath "sunpoint31"\nClearSplinePaths','SplinePath "sunpoint32" {','Body "Jupiter"','Parent "Sol"','SyncRot false',f'Duration {DUR:.2f}','PosSpline "Linear"','RotSpline "Slerp"','StereoSpline "Linear"']
L.append(f'FollowQuat ({q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f})')
L.append('SplineData {')
pp=cam*Rj/PC
for t in [0.0,3.0,6.0]:
    L.append(f'({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
L+=['}','}','Select "sunpoint32"','Goto { Time 0 }','PlaySplinePath "sunpoint32"',f'Wait {DUR:.2f}',
    'Untrack','Hide SelPointer','Select Sol','Center { Time 2 }','Wait 5','Hide SelPointer']
base=os.path.dirname(os.path.abspath(__file__))
open(os.path.join(base,'se_sunpoint_v32.se'),'w',encoding='utf-8').write('\n'.join(L)+'\n')
meta={
 'sun_vector_jupiter_to_sol':[round(float(v),6) for v in s],
 'azimuth_deg_from_plus_x_toward_plus_y':round(az,3),
 'elevation_deg_above_xy':round(el,3),
 'camera_offset_Rj':[round(float(v),4) for v in cam],
 'camera_distance_Rj':round(dist,3),
 'jupiter_sun_angular_separation_deg':round(sep,3),
 'predicted_sun_screen_pct':[50.0,50.0],
 'predicted_jupiter_screen_pct':[round(jup_sx,2),round(jup_sy,2)],
 'jupiter_frame_height_pct':round(math.degrees(2*math.atan(1/dist))/45*100,2),
 'moons':'labels+markers+orbits retained',
 'phase_a':'0-6s spline camera forward exactly along calculated Sun azimuth/elevation',
 'phase_b':'after spline: Select Sol + Center 2s, hold 5s, same-centre check'
}
json.dump(meta,open(os.path.join(base,'sunpoint_v32_calc.json'),'w'),indent=1,ensure_ascii=False)
print(json.dumps(meta,indent=1,ensure_ascii=False))
