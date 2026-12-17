import json, math, sys, os
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gen_full_v3 import quat_from_aim
loc=json.load(open('loc_measurements.json'))
sol=np.array(loc['loc_sol_center']['pos_km']); mars=np.array(loc['loc_mars_center']['pos_km'])
sunward=(sol-mars)/np.linalg.norm(sol-mars)
cam_km=mars+sunward*60000.0
pos_pc=(cam_km-sol)/3.08567758149137e13
aim=(mars-cam_km)/np.linalg.norm(mars-cam_km)
q=quat_from_aim(aim,[0,1,0])
print('mars km',mars,'sol',sol,'sunward',sunward,'cam rel sol pc',pos_pc,'quat',q)
lines=['Date "1982.03.31 00:00:00"','StopTime','PauseMusic','FOV 45','HideAllDialogs','HideAllToolbars','Hide SelPointer','Hide Vectors','Show Markers','Show Labels','Set LabelsSize 1.2','Set ExposureComp 0','Set DSOBrightness 1','Hide Orbits','Set ShowLabelsWaypoints true','ClearWaypoints',
'Waypoint "火星" { Parent "Mars" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Waypoint "太阳" { Parent "Sol" Pos (0, 0, 0) Label true Visible true LabelColor (1.0, 0.9, 0.4, 1.0) }','Wait 4','ClearSplinePaths','SplinePath "mars_short_loc" {','Body "Sol"','Parent "Milky Way"','SyncRot false','Duration 12.0','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"','FollowQuat (1, 0, 0, 0)','SplineData {']
for t in (0,4,8,12):
    lines.append(f"({t:.1f}, {pos_pc[0]:.12e}, {pos_pc[1]:.12e}, {pos_pc[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
lines+=['}','}','Select "mars_short_loc"','Goto { Time 0 }','PlaySplinePath "mars_short_loc"','Wait 12']
open('se_v9x/mars_short_loc.se','w').write('\n'.join(lines)+'\n')
