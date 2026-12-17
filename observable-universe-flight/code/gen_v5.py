#!/usr/bin/env python3
"""宇宙飞行 v5 SE录制脚本生成器。

一条轨迹设计表 trajectory_v5.md (960s/22段, 固定历元1982-03-31冻结) ->
录制单元: 每段一条样条 (mw+three合并, crossing+boundary合并), 禁止Center停转/
Goto到达停/Orbit, 样条RotSpline Slerp, 段界硬切不用xfade。
2026-12-15 执行修正 (design_audit_v5 条件1):
- 转向窗口 8s -> 12s smootherstep slerp, 与 trajectory_v5.json aim_transitions
  对齐 (多数段 [T-4,T+8]; earth[T-2,T+10], pluto[T-4,T+8](实际转角~147deg), solar[T,T+12],
  galcenter[T-3,T+9](实际转角~164deg), m87[T-3,T+9], local段内15s, crossing段内938-953)。
- Shot拍位 Tc/Tapp/Torb/Tdep 与设计表拍位对齐 (差<=0.5s, 生成器断言)。
- 环绕扫角: 行星/比邻星180, 星云120, 银心/M87 90 (ShotV5.sweep)。
- aim峰值<=30deg/s 数值门 (0.1s采样, 显示区间), 不过不生成录制清单。
编辑模型: 单元i用到 T+tail_out, 单元i+1从 ss_in 切入, ss_in=上一单元tail_out,
转向在上一单元尾部完成, 下一目标在切入帧居中。sum(T-ss_in+tail_out)=960。
几何沿用 gen_full_v2 Shot (椭圆绕飞: 近地点正阳面/远地点背阳面太阳入镜/
行星居中/phi单调), 太阳方向用 se_full_v1/sun_dirs.json 历元校准值, 不猜向量。
标签只留目标/回眸对象 waypoint (中文), 原生标签全关, 卫星保留(物体不关, 标签关)。
每单元: preroll 8s (帧192起为内容t0) + 内容T + 重叠尾14s (录制取 T+tail_out+2)。
"""
import math, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_full_v2 as g

BASE = '.'
OUT = f'{BASE}/se_full_v5'
os.makedirs(OUT, exist_ok=True)
PC, AU, LY, S = g.PC, g.AU, g.LY, g.S
norm, smooth = g.norm, g.smooth
PREROLL, OVERLAP = 8.0, 14.0  # tail: max turn tail 12s + 2s hold

def smootherstep(x):
    x = min(max(x, 0.0), 1.0)
    return x*x*x*(x*(x*6-15)+10)

def slerp_dir(a0, a1, f):
    """Great-circle rotation a0->a1 by fraction f (Rodrigues)."""
    ang = math.acos(min(1, max(-1, float(np.dot(a0, a1)))))
    if ang < 1e-6:
        return a0
    axis = np.cross(a0, a1)
    if np.linalg.norm(axis) < 0.05:  # near-antipodal
        axis = np.cross(a0, [0.0, 0.0, 1.0])
        if np.linalg.norm(axis) < 0.05:
            axis = np.cross(a0, [0.0, 1.0, 0.0])
    axis = norm(axis)
    th = f * ang
    return norm(a0*math.cos(th) + np.cross(axis, a0)*math.sin(th)
                + axis*np.dot(axis, a0)*(1-math.cos(th)))

# ---- header: 固定历元 + 时间冻结 (TimeScale 0), 标签只留waypoint ----
def header(waypoints, extras=None, orbits=False):
    L = ['Date "1982.03.31 00:00:00"', 'StartTime', 'TimeScale 0', 'PauseMusic', 'FOV 45',
         'HideAllDialogs', 'HideAllToolbars', 'Hide SelPointer', 'Hide Vectors',
         'Show Markers', 'Show Labels', 'Set LabelsSize 1.3', 'Set MarkersSize 1.2']
    for k in ['Planets','Moons','Suns','Stars','Nebulae','Galaxies','Clusters',
              'DwarfPlanets','Asteroids','Comets','Barycenters','DwarfMoons']:
        L.append(f'Set ShowLabels{k} false')
    L += ['Set ShowConstelLabels false',
          f'Set ShowOrbitsPlanets {"true" if orbits else "false"}',
          'Set ShowOrbitsMoons false']
    for k in ['DwarfPlanets','Asteroids','Comets','Suns','Barycenters']:
        L.append(f'Set ShowOrbits{k} false')
    if orbits: L.append('Set ShowOrbitsDwarfPlanets true')
    L += ['Set LensFlareBright 1.2', 'Set PseudoFlareBright 1.2', 'Set PointFlareBright 1.5',
          'Set BloomBright 0.4', 'Set ExposureComp 0.0', 'Set DSOBrightness 1.0',
          'Set GalaxyMagnLimit 7', 'Set PointOverbright 1.0', 'Set NebulaMagnLimit 7',
          'Set ClusterMagnLimit 7', 'Set StarMagnLimit 7', 'ClearWaypoints',
          'Set ShowLabelsWaypoints true', 'Show Orbits' if orbits else 'Hide Orbits']
    if extras: L += extras
    for name, parent, color in waypoints:
        L.append(f'Waypoint "{name}" {{ Parent "{parent}" Pos (0, 0, 0) Label true '
                 f'Visible true LabelColor {color} }}')
    return L

def quat_from_aim(aim, up_hint):
    f = norm(aim); up = norm(up_hint)
    if abs(np.dot(f, up)) > 0.95:
        up = norm(np.cross(f, [1.0, 0, 0]))
    r = norm(np.cross(f, up)); up2 = np.cross(r, f)
    m = np.column_stack([r, up2, -f]); tr = np.trace(m)
    if tr > 0:
        Sq = math.sqrt(tr + 1) * 2
        q = np.array([0.25*Sq, (m[2,1]-m[1,2])/Sq, (m[0,2]-m[2,0])/Sq, (m[1,0]-m[0,1])/Sq])
    else:
        i = int(np.argmax(np.diag(m)))
        if i == 0:
            Sq = math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2
            q = np.array([(m[2,1]-m[1,2])/Sq, 0.25*Sq, (m[0,1]+m[1,0])/Sq, (m[0,2]+m[2,0])/Sq])
        elif i == 1:
            Sq = math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2
            q = np.array([(m[0,2]-m[2,0])/Sq, (m[0,1]+m[1,0])/Sq, 0.25*Sq, (m[1,2]+m[2,1])/Sq])
        else:
            Sq = math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2
            q = np.array([(m[1,0]-m[0,1])/Sq, (m[0,2]+m[2,0])/Sq, (m[1,2]+m[2,1])/Sq, 0.25*Sq])
    return q / np.linalg.norm(q)

class ShotV5(g.Shot):
    """Shot with design orbit sweep (deg) + depart phi increment cap.
    Orbit phi 0->sweep via Kepler mean anomaly (near fast, far slow);
    sweep<180 for nebulae/galcenter/M87 per trajectory_v5."""
    def __init__(self, *a, sweep=180.0, depart_phi=38.0, **kw):
        super().__init__(*a, **kw)
        self.sweep = sweep; self.depart_phi = depart_phi
    def pos(self, t):
        if t < 0:
            p0 = self.pos(0.0); return p0 * math.exp(-0.004 * t)
        if t < self.Tc:
            x = t / self.Tc if self.Tc else 1
            dlog = math.log(self.rapp) - math.log(self.r0)
            m1 = ((self.er(0)-self.rapp)*0.5/self.Tapp)*self.Tc/(self.rapp*dlog) if self.Tc and dlog else 0
            logr = math.log(self.r0) + dlog * g.hermite(x, 0.7, m1)
            dphi = (-24.0) - self.phi_cruise0
            phi = self.phi_cruise0 + dphi * g.hermite(x, 0.2, (7.2/self.Tapp)*self.Tc/dphi)
            ph = math.radians(phi)
            return math.exp(logr)*(math.cos(ph)*self.s + math.sin(ph)*self.u)*self.R
        t2 = t - self.Tc
        if t2 < self.Tapp:
            x = t2 / self.Tapp
            r = self.rapp + (self.er(0)-self.rapp)*(-1.5*x**3 + 2*x**2 + 0.5*x)
            phi = -24.0 + 24.0*(1.4*x**3 - 0.7*x**2 + 0.3*x)
            ph = math.radians(phi)
            return r*(math.cos(ph)*self.s + math.sin(ph)*self.u)*self.R
        t3 = t2 - self.Tapp
        if t3 <= self.Torb:
            ma0, ma1 = self.ma(0), self.ma(self.sweep)
            M = ma0 + (ma1-ma0)*t3/self.Torb
            lo, hi = 0.0, self.sweep
            for _ in range(60):
                mid = (lo+hi)/2
                if self.ma(mid) < M: lo = mid
                else: hi = mid
            phi = (lo+hi)/2; ph = math.radians(phi)
            return self.er(phi)*(math.cos(ph)*self.s + math.sin(ph)*self.u)*self.R
        t4 = t3 - self.Torb; x = min(t4/self.Tdep, 1)
        r0d = self.er(self.sweep)
        r = r0d * math.exp(math.log(self.Rend/r0d) * x**2)
        phi = self.sweep + self.depart_phi*(1-math.exp(-2.2*x))/(1-math.exp(-2.2))
        ph = math.radians(phi)
        return (r*(math.cos(ph)*self.s + math.sin(ph)*self.u) + 3.0*x*x*self.w)*self.R

class Unit:
    """pos(t)/aim(t) for t in [0,T]; extended to [-PREROLL, T+OVERLAP].
    Edit: shown [ss_in, T+tail_out]. Turn: smootherstep slerp from lookback
    aim at T+turn_rel to forward velocity, duration turn_dur (12s standard)."""
    def __init__(self, key, body, parent, T, t_start, pos_fn, aim_fn, up, waypoints,
                 extras=None, orbits=False, end_static=False, turn=True,
                 ss_in=8.0, tail_out=8.0, turn_rel=-4.0, turn_dur=12.0, phases=None):
        self.__dict__.update(locals()); del self.self
    def vel(self, t):
        dt = 0.02
        return (self.pos_fn(min(t+dt, self.T)) - self.pos_fn(max(t-dt, 0.0))) / \
               (min(t+dt, self.T) - max(t-dt, 0.0))
    def pos(self, t):
        if t < 0:  # preroll: radial exponential back-extrapolation, smooth entry
            p0 = self.pos_fn(0.0); v0 = self.vel(0.0)
            k = float(np.dot(v0, p0) / max(np.dot(p0, p0), 1e-30))
            k = min(max(k, -0.15), 0.15)
            return p0 * math.exp(k * t) + (v0 - k * p0) * t * math.exp(k * t)
        if t > self.T:  # overlap tail: continue with end velocity (decelerate if static end)
            pT, vT = self.pos_fn(self.T), self.vel(self.T)
            if self.end_static:
                return pT + vT * (1 - math.exp(-(t - self.T)))
            return pT + vT * (t - self.T)
        return self.pos_fn(t)
    def aim(self, t, p):
        if t < 0:
            return self.aim_fn(0.0, self.pos_fn(0.0))
        t_turn = self.T + self.turn_rel
        if not self.turn or t < t_turn:
            return self.aim_fn(min(t, self.T), self.pos_fn(min(t, self.T)))
        v = self.vel(self.T); v = v / np.linalg.norm(v)
        a0 = self.aim_fn(min(t_turn, self.T), self.pos_fn(min(t_turn, self.T)))
        f = smootherstep((t - t_turn) / self.turn_dur)
        return slerp_dir(a0, v, f)

def write_unit(u):
    Ttot = PREROLL + u.T + OVERLAP
    name = f'v5_{u.key}'
    L = header(u.waypoints, u.extras, u.orbits) + ['', 'ClearSplinePaths',
        f'SplinePath "{name}" {{', f'Body "{u.body}"', f'Parent "{u.parent}"',
        'SyncRot false', f'Duration {Ttot:.2f}', 'PosSpline "Catmull-Rom"',
        'RotSpline "Slerp"', 'StereoSpline "Catmull-Rom"']
    p0 = u.pos(-PREROLL); q0 = quat_from_aim(u.aim(-PREROLL, p0), u.up)
    L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
    L.append('SplineData {'); pq = None
    n = int(round(Ttot / 0.2))
    for i in range(n + 1):
        tt = min(i * 0.2, Ttot); t = tt - PREROLL
        p = u.pos(t); q = quat_from_aim(u.aim(t, p), u.up)
        if pq is not None and np.dot(q, pq) < 0: q = -q
        pq = q; pp = p / PC
        L.append(f'({tt:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, '
                 f'{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
    L += ['}', '}', f'Select "{name}"', 'Goto { Time 0 }',
          f'PlaySplinePath "{name}"', f'Wait {Ttot:.2f}']
    fn = f'{u.key}.se'
    open(f'{OUT}/{fn}', 'w').write('\n'.join(L) + '\n')
    assert not any('DeleteSplinePath' in x or x.startswith('Center') or
                   x.startswith('Orbit') for x in L)
    assert sum(1 for x in L if x.startswith('Goto')) == 1  # only Goto Time 0 spline start
    return fn

# ---- shot-based unit (planet/star/nebula ellipse) with v5 aim rules ----
def shot_unit(key, t_start, shot, waypoints, extras=None, sun_blend=0.5,
              ss_in=8.0, tail_out=8.0, turn_rel=-4.0, turn_dur=12.0):
    T = shot.T
    def aim_fn(t, p):
        jd = -p / np.linalg.norm(p)
        t_apo = shot.Tc + shot.Tapp + shot.Torb
        f = smooth((t - (t_apo - 3.0)) / max(shot.Tdep * 0.6, 3.0))
        return norm(jd * (1 - sun_blend * f) + shot.s * (sun_blend * f))
    phases = [shot.Tc, shot.Tapp, shot.Torb, shot.Tdep]
    return Unit(key, shot.body, shot.parent, T, t_start, shot.pos, aim_fn,
                shot.n, waypoints, extras, ss_in=ss_in, tail_out=tail_out,
                turn_rel=turn_rel, turn_dur=turn_dur, phases=phases)

def pullback_unit(key, t_start, body, parent, R, T, r0, r1, dir0, dir1=None,
                  aim0=None, aim1=None, waypoints=(), extras=None, orbits=False,
                  pow_=1.15, fwd_secs=0.0, end_static=False, up_hint=None, turn=True,
                  ss_in=8.0, tail_out=8.0, turn_rel=-4.0, turn_dur=12.0):
    d0 = norm(dir0); d1 = norm(dir1) if dir1 is not None else d0
    def pos_fn(t):
        x = min(max(t / T, 0), 1)
        prof = x ** pow_
        if end_static:
            prof = smootherstep(x)
        r = r0 * (r1 / r0) ** prof
        d = norm(d0 * (1 - smooth(x)) + d1 * smooth(x))
        return r * d * R
    def vel(t):
        dt = 0.02
        return (pos_fn(min(t+dt, T)) - pos_fn(max(t-dt, 0))) / (min(t+dt, T)-max(t-dt, 0))
    def aim_fn(t, p):
        x = min(max(t / T, 0), 1)
        if aim0 is not None:
            a0 = norm(aim0); a1 = norm(aim1) if aim1 is not None else -norm(p)
            aim = norm(a0 * (1 - smooth(x)) + a1 * smooth(x))
        else:
            aim = -norm(p)
        if fwd_secs:  # internal turn to forward velocity, smootherstep slerp
            t0 = T - fwd_secs
            if t > t0:
                v = vel(min(t, T)); v = v / np.linalg.norm(v)
                base = -norm(pos_fn(t0)) if aim0 is None else aim
                aim = slerp_dir(base, v, smootherstep((t - t0) / fwd_secs))
        return aim
    up = up_hint if up_hint is not None else norm(np.cross(d0, [0, 1.0, 0]))
    return Unit(key, body, parent, T, t_start, pos_fn, aim_fn, up,
                list(waypoints), extras, orbits, end_static, turn,
                ss_in=ss_in, tail_out=tail_out, turn_rel=turn_rel, turn_dur=turn_dur)

WP = lambda name, parent, color='(0.6, 1.0, 0.6, 1.0)': (name, parent, color)
DSO = ['Set NebulaMagnLimit 0', 'Set ClusterMagnLimit 0', 'Set GalaxyMagnLimit -5']
FLARE_HI = ['Set LensFlareBright 1.6', 'Set PseudoFlareBright 0.4',
            'Set PointFlareBright 2.5', 'Set BloomBright 0.6',
            'Set ExposureComp 0.2', 'Set StarMagnLimit 0']

# design拍位 (trajectory_v5 SEG phases; moon减速8 split Tc4+Tapp4)
DESIGN_PHASES = {
 'moon':[4,4,20,12],'mars':[20,4,28,8],'jupiter':[22,5,30,8],'saturn':[20,5,27,8],
 'uranus':[18,4,17,6],'neptune':[16,4,14,6],'pluto':[12,4,9,5],'proxima':[20,5,13,7],
 'orion':[20,6,17,7],'horsehead':[15,5,18,7],'lagoon':[17,6,15,7],'eagle':[17,6,15,7],
 'omega':[15,5,14,6],'galcenter':[17,6,9,3],'m87':[22,6,8,4]}

def build():
    units = []
    se = S['earth']
    # a 地球出发 0-30: pullback回望地球, 转向28-40 (T-2起12s), tail10
    u_earth = norm(np.cross(norm(se), [0, 0, 1.0]))
    dep_dir = norm(-norm(se) + 0.55 * u_earth)
    units.append(pullback_unit('earth', 0, 'Earth', 'Sol', 6371, 30, 3.0, 90,
        dep_dir, waypoints=[WP('地球','Earth','(0.6,0.9,1.0,1.0)'),
                            WP('月球','Moon','(0.9,0.9,0.9,1.0)'),
                            WP('太阳','Sol','(1.0,0.9,0.4,1.0)')],
        up_hint=norm(np.cross(norm(se), u_earth)),
        ss_in=0.0, tail_out=10.0, turn_rel=-2.0, turn_dur=12.0))
    # b 月球 30-70 (ss10: 地球尾转向完成切入, 环绕已开始2s)
    units.append(shot_unit('moon', 30,
        ShotV5('moon','Moon','Earth',1737,S.get('moon',se),Tc=4,r0=800,Tapp=4,Torb=20,Tdep=12,Rend=40),
        [WP('月球','Moon','(0.9,0.9,0.9,1.0)'), WP('地球','Earth','(0.6,0.9,1.0,1.0)'),
         WP('火星','Mars','(1.0,0.6,0.4,1.0)')], ss_in=10.0))
    # c 火星 70-130
    units.append(shot_unit('mars', 70,
        ShotV5('mars','Mars','Sol',3390,S['mars'],Tc=20,r0=23000,Tapp=4,Torb=28,Tdep=8,Rend=55),
        [WP('火星','Mars','(1.0,0.6,0.4,1.0)'), WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
         WP('木星','Jupiter')]))
    # d 木星 130-195 (v43几何, 卫星标签)
    units.append(shot_unit('jupiter', 130,
        ShotV5('jupiter','Jupiter','Sol',69911,S['jupiter'],Tc=22,r0=7880,Tapp=5,Torb=30,Tdep=8,Rend=77),
        [WP('木星','Jupiter'), WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
         WP('木卫一','Io'), WP('木卫二','Europa'), WP('木卫三','Ganymede'),
         WP('木卫四','Callisto'), WP('土星','Saturn')]))
    # e 土星 195-255
    units.append(shot_unit('saturn', 195,
        ShotV5('saturn','Saturn','Sol',58232,S['saturn'],Tc=20,r0=11250,Tapp=5,Torb=27,Tdep=8,Rend=55),
        [WP('土星','Saturn'), WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
         WP('土卫六','Titan'), WP('天王星','Uranus')]))
    # f 天王星 255-300
    units.append(shot_unit('uranus', 255,
        ShotV5('uranus','Uranus','Sol',25362,S['uranus'],Tc=18,r0=56800,Tapp=4,Torb=17,Tdep=6,Rend=50),
        [WP('天王星','Uranus'), WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
         WP('海王星','Neptune')]))
    # g 海王星 300-340
    units.append(shot_unit('neptune', 300,
        ShotV5('neptune','Neptune','Sol',24622,S['neptune'],Tc=16,r0=66200,Tapp=4,Torb=14,Tdep=6,Rend=50),
        [WP('海王星','Neptune'), WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
         WP('冥王星','Pluto')]))
    # h 冥王星 340-370 (e降至0.15控近地点aim峰值; 转向366-378 12s, tail8)
    units.append(shot_unit('pluto', 340,
        ShotV5('pluto','Pluto','Sol',1188,S.get('pluto',g.ARB),Tc=12,r0=1180000,Tapp=4,Torb=9,Tdep=5,Rend=60,e=0.15),
        [WP('冥王星','Pluto'), WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
         WP('比邻星','Proxima')], tail_out=8.0, turn_rel=-4.0, turn_dur=12.0))
    # i 太阳系回眸 370-435: ss8, 转向435-447 (T起12s), tail12
    d1 = norm(np.cross(norm(se), [0, 0, 1.0]))
    units.append(pullback_unit('solar_lookback', 370, 'Earth', 'Sol', AU, 65, 8, 3000,
        -norm(se), dir1=d1, aim0=norm(se), aim1=-d1,
        waypoints=[WP('太阳系','Sol','(0.6,0.9,1.0,1.0)'),
                    WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
                    WP('地球','Earth','(0.6,0.9,1.0,1.0)'),
                    WP('比邻星','Proxima')],
        extras=['Set LensFlareBright 0.3','Set PseudoFlareBright 0.3',
                'Set PointFlareBright 0.5','Set BloomBright 0.2'],
        orbits=True, pow_=1.15,
        up_hint=norm(np.cross(norm(se), d1)),
        ss_in=8.0, tail_out=12.0, turn_rel=0.0, turn_dur=12.0))
    # 比邻星 435-480 (ss12; e降至0.2控aim峰值)
    units.append(shot_unit('proxima', 435,
        ShotV5('proxima','Proxima','Milky Way',107280,g.ARB,Tc=20,r0=3.74e8,Tapp=5,
               Torb=13,Tdep=7,Rend=200,a=72.7,e=0.2,rapp=110),
        [WP('比邻星','Proxima'), WP('太阳','Sol','(1.0,0.9,0.4,1.0)'),
         WP('猎户座大星云','M 42')], extras=FLARE_HI, sun_blend=0.0, ss_in=12.0))
    # 星云逐个环绕 480-740 (扫角120, 银心90)
    neb = [('orion',480,'M 42',12*LY,20,112,6,17,7,'猎户座大星云',2.0,'马头星云','Horsehead Nebula',120,38),
           ('horsehead',530,'Horsehead Nebula',3.5*LY,15,60,5,18,7,'马头星云',3.0,'礁湖星云','M 8',120,38),
           ('lagoon',575,'M 8',55*LY,17,80,6,15,7,'礁湖星云',1.4,'鹰状星云','M 16',120,38),
           ('eagle',620,'M 16',35*LY,17,80,6,15,7,'鹰状星云',1.4,'欧米伽星团','NGC 5139',120,38),
           ('omega',665,'NGC 5139',86*LY,15,100,5,14,6,'欧米伽星团',1.4,'银河系中心','Milky Way Central Black Hole',120,38),
           ('galcenter',705,'Milky Way Central Black Hole',50*LY,17,120,6,9,3,'银河系中心',1.0,'银河系','Milky Way',90,15)]
    for key,t0,body,R,Tc,r0,Tapp,Torb,Tdep,name,peri,nname,nbody,sweep,dphi in neb:
        kw = dict(ss_in=8.0, tail_out=8.0, turn_rel=-4.0, turn_dur=12.0)
        if key == 'galcenter':  # 转向737-745 60deg/8s, tail5
            kw = dict(ss_in=8.0, tail_out=9.0, turn_rel=-3.0, turn_dur=12.0)  # 转向737-749 12s
        units.append(shot_unit(key, t0,
            ShotV5(key,body,'Milky Way',R,g.ARB,Tc=Tc,r0=r0,Tapp=Tapp,Torb=Torb,Tdep=Tdep,
                   Rend=30,a=peri/0.75,e=0.25,rapp=peri*2.6,sweep=sweep,depart_phi=dphi),
            [WP(name,body), WP(nname,nbody)], extras=DSO, sun_blend=0.0, **kw))
    # 银河回眸+三星系 740-830 (ss9, tail0: 830直接切本星系群, 无转向)
    mwdir = norm(S.get('mw_dir',[0.25,0.15,0.957]))
    perp = norm(np.cross(mwdir,[0,0,1.0]))
    MWR = 50000*LY
    units.append(pullback_unit('mw_three', 740, 'Milky Way', 'Milky Way', MWR, 90,
        1.1, 20, mwdir, dir1=perp,
        waypoints=[WP('银河系','Milky Way','(0.6,0.9,1.0,1.0)'),
                    WP('太阳系','Sol','(0.6,0.9,1.0,1.0)'),
                    WP('仙女座星系','M 31','(1.0,0.8,0.5,1.0)'),
                    WP('大麦哲伦云','LMC'), WP('小麦哲伦云','SMC')],
        extras=['Set GalaxyMagnLimit 7','Set DSOBrightness 1.0','Set PointOverbright 0.8','Set ExposureComp -1.0','Set BloomBright 0.2'],
        pow_=1.1, turn=False, up_hint=norm(np.cross(perp,[0,1.0,0])),
        ss_in=9.0, tail_out=0.0))
    # 本星系群 830-860 (段内845-860转向M87 15s, tail0)
    m31dir = norm(S.get('m31_dir',g.ARB))
    units.append(pullback_unit('local_group', 830, 'M 31', 'Milky Way', 110000*LY, 30,
        1.6, 5, m31dir,
        waypoints=[WP('仙女座星系','M 31','(1.0,0.8,0.5,1.0)'),
                    WP('银河系','Milky Way','(0.6,0.9,1.0,1.0)'),
                    WP('M87星系','M 87')],
        extras=['Set GalaxyMagnLimit 7','Set DSOBrightness 1.0','Set PointOverbright 0.8','Set ExposureComp -1.0','Set BloomBright 0.2'],
        pow_=1.1, fwd_secs=15.0, turn=False,
        up_hint=norm(np.cross(m31dir,[0,1.0,0])),
        ss_in=0.0, tail_out=0.0))
    # M87 860-900 (扫角90; 转向897-909, tail9)
    units.append(shot_unit('m87', 860,
        ShotV5('m87','M 87','Milky Way',60000*LY,g.ARB,Tc=22,r0=883,Tapp=6,Torb=8,
               Tdep=4,Rend=20,a=2.67,e=0.25,rapp=4.0,sweep=90),
        [WP('M87星系','M 87'), WP('银河系','Milky Way','(0.6,0.9,1.0,1.0)')],
        extras=DSO, sun_blend=0.0, ss_in=0.0, tail_out=9.0,
        turn_rel=-3.0, turn_dur=12.0))
    # 宇宙穿越+边界回眸 900-960 (ss9; 段内938-953回眸转向15s smootherstep)
    def cross_pos2(t):
        x = min(max(t/60,0),1)
        prof = 1-(1-x)**2.5  # derivative ->0 at boundary停驻
        return 20.0*(60000.0/20.0)**prof * mwdir * MWR
    def cross_aim(t,p):
        if t < 38: f = 0.0
        elif t < 53: f = smootherstep((t-38)/15)
        else: f = 1.0
        th = math.pi * (1 - f)
        return norm(-mwdir*math.cos(th) + perp*math.sin(th))
    units.append(Unit('crossing_boundary','Milky Way','Milky Way',60,900,
                      cross_pos2, cross_aim, norm(np.cross(mwdir,[0,1.0,0])),
                      [WP('银河系','Milky Way','(0.6,0.9,1.0,1.0)')],
                      ['Set GalaxyMagnLimit 9','Set DSOBrightness 0.9','Set PointOverbright 1.0'],
                      end_static=True, turn=False, ss_in=9.0, tail_out=0.0))
    return units

if __name__ == '__main__':
    units = build()
    manifest = []
    for u in units:
        fn = write_unit(u)
        # numeric gate: shown range [ss_in, T+tail_out], 0.1s sampling
        ts = np.arange(u.ss_in, u.T + u.tail_out + 0.001, 0.1)
        speeds = [np.linalg.norm(u.vel(min(t, u.T))) for t in ts]
        aims = [u.aim(t, u.pos(t)) for t in ts]
        ang = [math.degrees(math.acos(min(1,max(-1,float(np.dot(aims[i],aims[i+1]))))))/0.1
               for i in range(len(ts)-1)]
        max_aim = float(max(ang)); t_max = float(ts[int(np.argmax(ang))])
        # 拍位 gate
        if u.key in DESIGN_PHASES:
            assert u.phases is not None
            for got, want in zip(u.phases, DESIGN_PHASES[u.key]):
                assert abs(got-want) <= 0.5, (u.key, u.phases, DESIGN_PHASES[u.key])
        assert max_aim <= 30.0, (u.key, max_aim, t_max)
        if u.key != 'crossing_boundary':
            assert min(speeds) > 0, (u.key, min(speeds))
        manifest.append(dict(key=u.key, file=fn, t_start=u.t_start, duration=u.T,
                             body=u.body, ss_in=u.ss_in, tail_out=u.tail_out,
                             record_dur=u.T + u.tail_out + 2.0,
                             compose_dur=u.T - u.ss_in + u.tail_out,
                             turn_rel=u.turn_rel if u.turn else None,
                             turn_dur=u.turn_dur if u.turn else None,
                             phases=u.phases,
                             min_speed_km_s=float(min(speeds)),
                             max_aim_deg_s=round(max_aim,2),
                             max_aim_at_rel_s=round(t_max,1)))
        print(u.key, fn, 't', u.t_start, 'T', u.T, 'ss', u.ss_in, 'tail', u.tail_out,
              'phases', u.phases, 'minspd', f'{min(speeds):.3g}',
              'maxaim', f'{max_aim:.1f}deg/s@{t_max:.1f}')
    total = sum(u.T - u.ss_in + u.tail_out for u in units)
    print('units', len(units), 'compose_total', total)
    assert total == 960
    # ss_in chain = previous tail_out
    for a, b in zip(units, units[1:]):
        assert b.ss_in == a.tail_out, (a.key, b.key, a.tail_out, b.ss_in)
    json.dump(manifest, open(f'{OUT}/record_list_v5.json','w'), ensure_ascii=False, indent=1)
    print('ALL_NUMERIC_GATES_PASS')
