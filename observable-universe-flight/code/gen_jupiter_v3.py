import math
# Sun direction from Jupiter 2026-12-14: ecliptic lon ~317deg -> SE coords (cosL,0,-sinL)
lam=math.radians(317); s=(math.cos(lam),0,-math.sin(lam))
u=(-s[2],0,s[0])  # perp in ecliptic
beta=math.radians(55)
v=tuple(math.cos(beta)*s[i]+(math.sin(beta) if i==1 else 0) for i in range(3))
Rj=69911.0; a=6.05; e=0.289
def pos(theta_deg,r_rj):
    t=math.radians(theta_deg)
    return tuple(round(r_rj*Rj*(math.cos(t)*u[i]+math.sin(t)*v[i])) for i in range(3))
def ellipse_r(nu_deg):
    nu=math.radians(nu_deg); return a*(1-e*e)/(1+e*math.cos(nu))
def mean_anom(nu_deg):
    nu=math.radians(nu_deg)
    E=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
    if E<0: E+=2*math.pi
    return E-e*math.sin(E)
Trev=9.0
lines=[]
head='''StartTime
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
Set ShowLabelsMoons false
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
Set ShowOrbitsPlanets true
Set ShowOrbitsMoons false
Set ShowOrbitsDwarfPlanets false
Set ShowOrbitsAsteroids false
Set ShowOrbitsComets false
Set ShowOrbitsSuns false
Set ShowOrbitsBarycenters false'''
lines.append(head)
wps=[]
# approach: theta, dist Rj
app=[(20,34),(45,17),(70,8.5)]
for i,(th,d) in enumerate(app): wps.append((f'app{i}',pos(th,d)))
# orbit 2 rev, nu 0..720 step15, theta=90+nu
orb=[]
for k in range(0,49):
    nu=k*15; orb.append((f'orb{k*15}',pos(90+nu,ellipse_r(nu%360))))
wps+=orb
# departure waypoints along Jupiter->Saturn dir (ecliptic lon -6deg)
lam2=math.radians(-6); dhat=(math.cos(lam2),0,-math.sin(lam2))
dep=[10,18,32,56,96]
for i,d in enumerate(dep):
    wps.append((f'dep{i}',tuple(round(d*Rj*dhat[j]) for j in range(3))))
for name,p in wps:
    lines.append(f'Waypoint "{name}" {{ Parent "Jupiter" Visible false Label false StaticPosXYZKm ({p[0]}, {p[1]}, {p[2]}) }}')
def goto(name,T,wait=None,center='false'):
    if wait is None: wait=T*0.98
    lines.append(f'Select "{name}"')
    lines.append(f'Goto {{ Time {T:.2f} AccelTime 0.01 DriftTime {max(T-0.02,0.01):.2f} DecelTime 0.01 DistKm 500 Center {center} }}')
    lines.append('Select Jupiter')
    lines.append('Track')
    lines.append(f'Wait {wait:.2f}')
    return wait
total=0
lines.append('Select Jupiter'); lines.append('Goto { Time 0 DistRad 45 }')
lines.append('HideAllDialogs'); lines.append('HideAllToolbars'); lines.append('Hide SelPointer')
lines.append('Select "app0"'); lines.append('Goto { Time 0 DistKm 1000 Center false }')
lines.append('Select Jupiter'); lines.append('Track'); lines.append('Wait 0.5'); total+=0.5
total+=goto('app1',2.6); total+=goto('app2',2.2); total+=goto('orb0',1.8)
# orbit steps nu15..720
prevM=0
for k in range(1,49):
    nu=k*15; M=mean_anom(nu%360)+2*math.pi*(nu//360)
    dt=Trev*(M-prevM)/(2*math.pi); prevM=M
    total+=goto(f'orb{nu}',max(dt,0.18))
# departure回眸 (Track Jupiter already re-set each step)
for i,T in enumerate([1.2,1.2,1.3,1.4,1.5]):
    total+=goto(f'dep{i}',T)
# turn to Saturn, run Goto nearly full so Saturn grows to占屏
lines.append('Untrack'); lines.append('Select Saturn')
lines.append('Goto { Time 11 AccelTime 2.5 DriftTime 6 DecelTime 2.5 DistRad 6 Center true }')
lines.append('Wait 10.6'); total+=10.6
open('se_jupiter_ellipse_v3.se','w').write('\n'.join(lines)+'\n')
print('sun',s,'u',u,'v',v,'total wait',round(total,2))
