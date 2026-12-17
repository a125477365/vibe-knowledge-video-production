#!/usr/bin/env python3
"""Generate trajectory_v5.json — one predetermined trajectory, fixed epoch.

Epoch: 1982-03-31 00:00 UTC, simulation time frozen (bodies do not move).
Camera lookback/forward never changes the ship heading; heading always
points at the current target. Speed = total velocity magnitude; dist_earth
is straight-line distance from Earth, so tangential orbit phases barely
change it. Audited 2026-12-15 (script/design_audit_v5.md): every heading
phase satisfies integral(speed dt) ~= dist_target decrease (ratio 0.95-1.05,
asserted below); orbit speed = sweep_rate x orbit_radius; target-switch
phases carry an explicit dist-to-NEW-target start (8th tuple element);
aim turns are scheduled in AIM_TRANSITIONS (peak rate <= 30 deg/s).
Phase tuple: (dur, state, camera, target, speed_end_c, dist_earth_end_ly,
dist_target_end_ly[, dist_target_start_ly]).
"""
import json, math, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LY_KM = 9.4607e12
AU_LY = 1.496e8 / LY_KM
C_KMH = 1.07925e9
EPOCH = "1982-03-31T00:00:00Z"

def km(x): return x / LY_KM
def au(x): return x * AU_LY

# segment: id, name, point, t0, t1, nav_mode, ship_xy_start, ship_xy_end,
# phases: (dur, state, camera, target, speed_end_c, dist_earth_end_ly, dist_target_end_ly)
# start values inherit from previous phase end (initial values below).
SEG = [
 ("earth","地球出发","a",0,30,"solar",(0.24,0.52),(0.27,0.505),[
   (10,"加速离开","回望地球","月球",0.0443,7.473945123e-09,3.315729781e-08), 
   (14,"巡航","回望地球","月球",0.0531,2.904062513e-08,1.15906178e-08), 
   (6,"减速接近","回望地球","月球",0.0266,3.643014929e-08,4.201093642e-09)]),
 ("moon","月球环绕","b",30,70,"solar",(0.27,0.505),(0.315,0.49),[
   (8,"减速接近","转向月球","月球",0.004192,3.978563954e-08,8.456033909e-10),
   (20,"环绕","环绕月球·地月同框","月球",0.003144,4.063124293e-08,6.342025432e-10),
   (12,"加速离开","回眸地月","火星",7.08,7.038143509e-07,7.55617095e-06,8.222647373e-06)]),
 ("mars","火星","c",70,130,"solar",(0.315,0.49),(0.425,0.455),[
   (20,"加速巡航","转向前方·火星","火星",15.9,7.710631905e-06,5.165398139e-07),
   (4,"减速入轨","面向火星","火星",0.007485,8.222647373e-06,2.114008477e-09),
   (28,"环绕","环绕火星·背阳面太阳入镜","火星",0.005988,8.222647373e-06,1.691206782e-09),
   (8,"加速离开","回眸火星","木星",45.2,1.089246922e-05,5.55212211e-05,5.819104295e-05)]),
 ("jupiter","木星","d",130,195,"solar",(0.425,0.455),(0.56,0.43),[
   (22,"加速巡航","转向前方·木星","木星",107,6.199730038e-05,4.45546127e-06),
   (5,"减速入轨","面向木星","木星",0.139723,6.641369032e-05,4.228016954e-08),
   (30,"环绕","环绕木星·背阳面太阳入镜","木星",0.122258,6.641369032e-05,3.699514835e-08),
   (8,"加速离开","回眸木星","土星",57,7.036246687e-05,6.404619211e-05,6.799496866e-05)]),
 ("saturn","土星","e",195,255,"solar",(0.56,0.43),(0.675,0.41),[
   (20,"加速巡航","转向前方·土星","土星",134,0.0001286931607,5.754224514e-06),
   (5,"减速入轨","面向土星","土星",0.155248,0.000134408659,4.228016954e-08),
   (27,"环绕","环绕土星·光环+背阳面太阳入镜","土星",0.139723,0.000134408659,3.805215259e-08),
   (8,"加速离开","回眸土星","天王星",155,0.0001445433276,0.0001432493305,0.0001533839991)]),
 ("uranus","天王星","f",255,300,"solar",(0.675,0.41),(0.78,0.40),[
   (18,"加速巡航","转向前方·天王星","天王星",326,0.000277849775,9.962652715e-06),
   (4,"减速入轨","面向天王星","天王星",0.123285,0.000287792658,2.114008477e-08),
   (17,"环绕","环绕天王星·背阳面太阳入镜","天王星",0.110957,0.000287792658,1.902607629e-08),
   (6,"加速离开","回眸天王星","海王星",200,0.000297323509,0.0001628284882,0.0001723593392)]),
 ("neptune","海王星","g",300,340,"solar",(0.78,0.40),(0.875,0.39),[
   (16,"加速巡航","转向前方·海王星","海王星",408,0.0004474368609,1.273471686e-05),
   (4,"减速入轨","面向海王星","海王星",0.149704,0.0004601519972,2.114008477e-08),
   (14,"环绕","环绕海王星·背阳面太阳入镜","海王星",0.134733,0.0004601519972,1.902607629e-08),
   (6,"加速离开","回眸海王星","冥王星",236,0.0004714167034,0.0001373754579,0.000148640164)]),
 ("pluto","冥王星","h",340,370,"solar",(0.875,0.39),(0.93,0.385),[
   (12,"加速巡航","转向前方·冥王星","冥王星",431,0.0005958349832,1.296296724e-05),
   (4,"减速入轨","面向冥王星","冥王星",0.069862,0.0006087921613,6.342025432e-09),
   (9,"环绕","环绕冥王星·太阳成光点同框","冥王星",0.058218,0.0006087921613,5.285021193e-09),
   (5,"加速离开","回眸冥王星","比邻星",600,0.0006306332391,4.239978159,4.24)]),
 ("solar_lookback","太阳系回眸（航向比邻星）","i",370,435,"galaxy",(0.632,0.40),(0.638,0.402),[
   (20,"加速","回眸太阳系轨道全貌","比邻星",296300,0.05173505187,4.18887374), 
   (25,"加速巡航","回眸太阳系缩小","比邻星",1185000,0.5871656493,3.653443143), 
   (20,"加速巡航","回眸太阳系成普通恒星","比邻星",2963000,1.846413788,2.394195004)]),
 ("proxima","比邻星",None,435,480,"galaxy",(0.638,0.402),(0.645,0.408),[
   (20,"加速巡航","转向前方·比邻星","比邻星",3950000,4.027291714,0.2133170783),
   (5,"减速入轨","面向比邻星","比邻星",61009.92266,4.24,0.008),
   (13,"环绕","环绕比邻星·太阳光点同框","比邻星",45757.442,4.24,0.006),
   (7,"加速离开","回眸比邻星","猎户座大星云",2440000000,120.2645726,1227.608239,1344)]),
 ("orion","猎户座大星云",None,480,530,"galaxy",(0.645,0.408),(0.602,0.438),[
   (20,"减速巡航","转向前方·猎户座大星云","猎户座大星云",1220000000,1258.893983,96.61307549),
   (6,"减速入轨","面向猎户座大星云","猎户座大星云",46654646.74,1344,12),
   (17,"环绕","环绕猎户座大星云慢看","猎户座大星云",38878872.28,1344,10),
   (7,"加速离开","回眸猎户座大星云","马头星云",121067000,1351.82,58.3596,75)]),
 ("horsehead","马头星云",None,530,575,"galaxy",(0.602,0.438),(0.597,0.447),[
   (15,"减速巡航","转向前方·马头星云","马头星云",60533600,1371.58,16.2716),
   (5,"减速入轨","面向马头星云","马头星云",33047041.44,1375,9),
   (18,"环绕","环绕马头星云慢看","马头星云",29375147.95,1375,8),
   (7,"加速离开","回眸马头星云","礁湖星云",11084000000,1720.37,4717.5,5400)]),
 ("lagoon","礁湖星云",None,575,620,"galaxy",(0.597,0.447),(0.562,0.458),[
   (17,"减速巡航","转向前方·礁湖星云","礁湖星云",5541990000,3930.24,350.479),
   (6,"减速入轨","面向礁湖星云","礁湖星云",66094082.88,4100,15),
   (15,"环绕","环绕礁湖星云慢看","礁湖星云",52875266.31,4100,12),
   (7,"加速离开","回眸礁湖星云","鹰状星云",6040000000,4499.09554,2587.142545,3000)]),
 ("eagle","鹰状星云",None,620,665,"galaxy",(0.562,0.458),(0.557,0.452),[
   (17,"减速巡航","转向前方·鹰状星云","鹰状星云",3020000000,6812.153156,207.4174748),
   (6,"减速入轨","面向鹰状星云","鹰状星云",61687810.69,7000,14),
   (15,"环绕","环绕鹰状星云慢看","鹰状星云",48468994.11,7000,11),
   (7,"加速离开","回眸鹰状星云","欧米伽星团",16346500000,6785.15,6084.75,7100)]),
 ("omega","欧米伽星团",None,665,705,"galaxy",(0.557,0.452),(0.547,0.448),[
   (15,"减速巡航","转向前方·欧米伽星团","欧米伽星团",8173250000,5582.54,402.017),
   (5,"减速入轨","面向欧米伽星团","欧米伽星团",56652071.04,5500,12),
   (14,"环绕","环绕欧米伽星团慢看","欧米伽星团",47210059.2,5500,10),
   (6,"加速离开","回眸欧米伽星团","银河系中心",4.55e+10,7597.416027,19749.11451,22000)]),
 ("galcenter","银河系中心",None,705,740,"galaxy",(0.547,0.448),(0.505,0.495),[
   (17,"减速巡航","转向前方·银河系中心","银河系中心",2.32e+10,24538.68967,1679.681459),
   (6,"减速入轨","面向银河系中心","银河系中心",660940828.8,26000,120),
   (9,"环绕","环绕银心慢看","银河系中心",550784024,26000,100),
   (3,"加速离开","回眸银河系中心","三星系视点",2.8e+10,26100,62306,63205)]),
 ("mw_lookback","银河回眸（航向盘外）",None,740,790,"galaxy",(0.505,0.495),(0.50,0.16),[
   (25,"加速巡航","回眸银河系·太阳系光点","三星系视点",4e+10,51100,35554),
   (25,"巡航","回眸银河全貌居中","三星系视点",5e+10,85100,0)]),
 ("three_galaxies","三星系同框",None,790,830,"off",None,None,[
   (20,"加速","回眸银河+仙女座+麦哲伦云同框","本星系群视点",4e+11,200000,2290856,2410000),
   (20,"加速巡航","回眸三星系缩小","本星系群视点",8e+11,560000,1920038)]),
 ("local_group","本星系群",None,830,860,"off",None,None,[
   (15,"加速巡航","回眸本星系群成员星系","M87",7.36e+12,2120000,50702000,52262000),
   (15,"加速","转向前方·M87光点长大","M87",1.84e+13,7985000,44837000)]),
 ("m87","M87",None,860,900,"off",None,None,[
   (22,"加速巡航","面向M87","M87",1.1e+14,46845000,5977000),
   (6,"减速入轨","面向M87","M87",3.717792162e+11,52762000,60000),
   (8,"环绕","环绕M87慢看","M87",3.098160135e+11,52762000,50000),
   (4,"加速离开","回眸M87","可观测宇宙边界",8.09e+13,55693000,4.6444307e+10,4.6447238e+10)]),
 ("crossing","宇宙穿越（拉尼亚凯亚→宇宙网）",None,900,945,"off",None,None,[
   (15,"加速","转向前方·星系流","可观测宇宙边界",2.43e+15,475693000,4.6024307e+10),
   (15,"加速巡航","面向前方宇宙网结构","可观测宇宙边界",3.23e+16,6918693000,3.9581307e+10),
   (15,"加速巡航","面向前方·开始回眸转向","可观测宇宙边界",1.29e+17,4.1908693e+10,4591307000)]),
 ("boundary","边界回眸",None,945,960,"off",None,None,[
   (6,"减速回眸","回眸整个可观测宇宙","可观测宇宙边界",1e+10,4.65e+10,0),
   (6,"静观漂移","回眸宇宙网结构居中","可观测宇宙边界",100000,4.65e+10,0),
   (3,"停驻","回眸全貌·结尾","可观测宇宙边界",0,4.65e+10,0)]),
]

INIT = dict(speed_c=0.002, dist_earth_ly=km(2e4), dist_target_ly=km(364400))
# orbit sweep design: segment -> (sweep_deg, aim_rate_deg_s); speed = rate x radius
ORBIT_SWEEP = {"moon":180,"mars":180,"jupiter":180,"saturn":180,"uranus":180,
 "neptune":180,"pluto":180,"proxima":180,"orion":120,"horsehead":120,"lagoon":120,
 "eagle":120,"omega":120,"galcenter":90,"m87":90}
# aim turns: (t_start, t_end, from_aim, to_aim, angle_deg). Smootherstep slerp,
# peak rate = 1.875*angle/duration <= 30 deg/s. Lookback co-frame shots finish
# before the turn starts; the next target centres at t_end (name it only then).
AIM_TRANSITIONS = [
 (28,40,"地球","月球",170),(66,78,"地月","火星",170),(126,138,"火星+太阳","木星",170),
 (191,203,"木星+太阳","土星",170),(251,263,"土星+太阳","天王星",170),
 (296,308,"天王星+太阳","海王星",170),(336,348,"海王星+太阳","冥王星",170),
 (366,378,"冥王星","太阳系",170),(435,447,"太阳系","比邻星",170),
 (476,488,"比邻星","猎户座大星云",170),(526,538,"猎户座大星云","马头星云",170),
 (571,583,"马头星云","礁湖星云",170),(616,628,"礁湖星云","鹰状星云",170),
 (661,673,"鹰状星云","欧米伽星团",170),(701,713,"欧米伽星团","银河系中心",170),
 (737,749,"银心","银河系",170),(790,798,"银河系","三星系同框",40),
 (845,860,"本星系群","M87",170),(897,909,"M87","前方星系流",170),
 (938,953,"前方宇宙网","整个可观测宇宙",170)]
SOLAR_NAV_SUN = (0.16, 0.52)
GALAXY_NAV_SOLAR = (0.63, 0.40)

def smootherstep(x): return x*x*x*(x*(x*6-15)+10)

def build():
    # flatten phases with absolute times and start/end values
    phases = []
    cur = dict(INIT)
    for sid, name, point, t0, t1, nav, xy0, xy1, phs in SEG:
        assert sum(p[0] for p in phs) == t1 - t0, sid
        t = t0
        for ph_tuple in phs:
            dur, state, camera, target, spd_end, de_end, dt_end = ph_tuple[:7]
            dt_start = ph_tuple[7] if len(ph_tuple) > 7 else None  # target switch: dist to NEW target
            phases.append(dict(segment=sid, segment_name=name, point=point,
                nav_mode=nav, t0=t, t1=t+dur, state=state, camera=camera,
                target=target, speed0=cur["speed_c"], speed1=spd_end,
                de0=cur["dist_earth_ly"], de1=de_end,
                dt0=dt_start if dt_start is not None else cur["dist_target_ly"], dt1=dt_end,
                xy0=xy0, xy1=xy1, seg_t0=t0, seg_t1=t1))
            cur = dict(speed_c=spd_end, dist_earth_ly=de_end, dist_target_ly=dt_end)
            t += dur
    return phases

def sample(phases, t):
    ph = next(p for p in phases if p["t0"] <= t < p["t1"]) if t < 960 else phases[-1]
    x = (t - ph["t0"]) / (ph["t1"] - ph["t0"]) if ph["t1"] > ph["t0"] else 1.0
    # speed: log-interp (linear when an endpoint is 0, final stop only)
    if ph["speed0"] > 0 and ph["speed1"] > 0:
        speed = math.exp(math.log(ph["speed0"]) + (math.log(ph["speed1"])-math.log(ph["speed0"]))*smootherstep(x))
    else:
        speed = ph["speed0"] + (ph["speed1"]-ph["speed0"])*smootherstep(x)
    de = ph["de0"] + (ph["de1"]-ph["de0"])*smootherstep(x)
    if ph["dt0"] > 0 and ph["dt1"] > 0:
        dt = math.exp(math.log(ph["dt0"]) + (math.log(ph["dt1"])-math.log(ph["dt0"]))*smootherstep(x))
    else:
        dt = ph["dt0"] + (ph["dt1"]-ph["dt0"])*smootherstep(x)
    # nav xy: interpolate across whole segment; orbit phases loop around anchor
    ship = solar = None
    if ph["nav_mode"] != "off" and ph["xy0"] and ph["xy1"]:
        sx = (t - ph["seg_t0"]) / (ph["seg_t1"] - ph["seg_t0"])
        ship = [ph["xy0"][0] + (ph["xy1"][0]-ph["xy0"][0])*smootherstep(sx),
                ph["xy0"][1] + (ph["xy1"][1]-ph["xy0"][1])*smootherstep(sx)]
        if ph["state"] == "环绕":
            ang = 2*math.pi*x
            ship[0] += 0.016*math.sin(ang); ship[1] += 0.014*(1-math.cos(ang))  # zero at orbit entry/exit: no nav jump
        ship = [round(v, 4) for v in ship]
        solar = list(SOLAR_NAV_SUN if ph["nav_mode"] == "solar" else GALAXY_NAV_SOLAR)
    aim, aim_rate = ph["camera"], 0.0
    if ph["state"] == "环绕" and ph["segment"] in ORBIT_SWEEP:
        aim_rate = ORBIT_SWEEP[ph["segment"]] / (ph["t1"] - ph["t0"])
    for ts, te, a_from, a_to, ang in AIM_TRANSITIONS:
        if ts <= t < te:
            x = (t - ts) / (te - ts)
            aim = f"转向{a_to}"
            aim_rate = ang * 30 * x * x * (1 - x) * (1 - x) / (te - ts)  # smootherstep deriv
    return dict(t=t, segment=ph["segment"], segment_name=ph["segment_name"],
        aim=aim, aim_rate_deg_s=round(aim_rate, 2),
        point=ph["point"], state=ph["state"], camera=ph["camera"],
        target=ph["target"], speed_c=speed, speed_kmh=speed*C_KMH,
        dist_earth_ly=de, dist_earth_km=de*LY_KM,
        dist_target_ly=dt, dist_target_km=dt*LY_KM,
        nav_mode=ph["nav_mode"], ship_nav_xy=ship, solar_nav_xy=solar)

def main():
    phases = build()
    rows = [sample(phases, t) for t in range(0, 961)]
    # validation (design_audit_v5.md gates; fail loudly, do not ship bad data)
    assert rows[-1]["t"] == 960 and len(rows) == 961
    assert [r["t"] for r in rows if r["speed_c"] <= 0] == [960]
    assert sum(s[4] - s[3] for s in SEG) == 960
    for a, b in zip(SEG, SEG[1:]):
        assert a[4] == b[3], (a[0], b[0])  # segment contiguity, no gaps/overlaps
    def path_ly(p, n=600):  # integral of speed over the phase, in ly
        tot = 0.0
        for i in range(n):
            f = smootherstep((i + 0.5) / n)
            tot += (math.exp(math.log(p["speed0"]) + (math.log(p["speed1"]) - math.log(p["speed0"])) * f)
                    if p["speed0"] > 0 and p["speed1"] > 0
                    else p["speed0"] + (p["speed1"] - p["speed0"]) * f)
        return tot / n * (p["t1"] - p["t0"]) / 3.15576e7
    worst = []
    for p in phases:
        path = path_ly(p)
        if p["state"] == "环绕":
            sweep = ORBIT_SWEEP[p["segment"]]
            r_avg = (p["dt0"] + p["dt1"]) / 2
            implied = math.degrees(path / r_avg)
            assert abs(implied - sweep) / sweep < 0.06, (p["segment"], implied, sweep)
            assert sweep / (p["t1"] - p["t0"]) <= 20.0, p["segment"]  # orbit aim cap
        elif p["state"] in ("静观漂移", "停驻"):
            pass  # terminal drift <= 400 ly, negligible vs 4.65e10 ly
        else:  # heading phase: path ~= dist-to-target decrease
            ratio = path / (p["dt0"] - p["dt1"])
            worst.append((abs(ratio - 1), p["segment"], p["t0"], round(ratio, 3)))
            assert 0.95 <= ratio <= 1.05, (p["segment"], p["t0"], ratio)
            assert abs(p["de1"] - p["de0"]) <= path * 1.05, (p["segment"], p["t0"], "de>path")
        # state label must match speed derivative sign
        if p["state"].startswith("加速"):
            assert p["speed1"] > p["speed0"], (p["segment"], p["t0"])
        if p["state"].startswith("减速"):
            assert p["speed1"] < p["speed0"], (p["segment"], p["t0"])
        if p["state"] == "巡航":
            assert 0.8 <= p["speed1"] / p["speed0"] <= 1.25, (p["segment"], p["t0"])
    for ts, te, a_from, a_to, ang in AIM_TRANSITIONS:
        assert 1.875 * ang / (te - ts) <= 30.0, (ts, a_to)  # aim peak-rate cap
    nav_jumps = [rows[i]["t"] for i in range(960)
                 if rows[i]["ship_nav_xy"] and rows[i + 1]["ship_nav_xy"]
                 and rows[i]["nav_mode"] == rows[i + 1]["nav_mode"]
                 and math.dist(rows[i]["ship_nav_xy"], rows[i + 1]["ship_nav_xy"]) > 0.02]
    assert not nav_jumps, nav_jumps
    # nebula spacings = real-approx 3D separations (2026-12-15 execution fix):
    # depart-phase dist-to-NEW-target start must equal these; narration/HUD
    # distance callouts must use these, never the old design approximations.
    NEBULA_SPACING_LY = {("orion","马头星云"):75, ("horsehead","礁湖星云"):5400,
        ("lagoon","鹰状星云"):3000, ("eagle","欧米伽星团"):7100,
        ("omega","银河系中心"):22000, ("proxima","猎户座大星云"):1344}
    for p in phases:
        key = (p["segment"], p["target"])
        if p["state"] == "加速离开" and key in NEBULA_SPACING_LY:
            assert abs(p["dt0"] - NEBULA_SPACING_LY[key]) < 1e-9, (key, p["dt0"])
    dt_up = [rows[i]["t"] for i in range(960)
             if rows[i + 1]["target"] == rows[i]["target"]
             and rows[i + 1]["dist_target_ly"] > rows[i]["dist_target_ly"] * 1.000001]
    assert not dt_up, dt_up  # same-target dist never increases (switch = new target)
    de_down = sorted({rows[i]["segment"] for i in range(960)
                      if rows[i + 1]["dist_earth_ly"] < rows[i]["dist_earth_ly"] - 1e-12})
    print(f"rows={len(rows)} phases={len(phases)} worst_path_ratio_dev={max(worst)}")
    print("dist_earth decreasing segments (documented geometry):", de_down)
    doc = dict(
        title="宇宙飞行 v5 全轨迹逐秒数据",
        epoch=EPOCH, epoch_note="固定模拟历元 1982-03-31 00:00 UTC，时间冻结不推进；"
            "行星/恒星/星系位置按该历元固定，目标移动不在轨迹范围。HUD/导航按固定历元位置。",
        total_duration_s=960,
        notes=["一条预定轨迹：航向永远指向当前 target；camera 回眸/向前只是镜头朝向，不改变航向与目标。",
               "speed_c 为总速度大小；dist_earth 为距地球直线距离，环绕段切向运动不增加该距离。",
               "除结尾 t=960 停驻外速度恒 >0，无停止、无瞬移；段间位置/速度连续。",
               "nav_mode: solar=太阳系导航（飞船位置），galaxy=银河系导航（飞船+太阳系），off=离银河撤下。",
               "ship_nav_xy/solar_nav_xy 为导航面板内归一化坐标（0-1，y 向下）；off 时为 null。",
               "距离为设计近似值（固定历元下取整），与 trajectory_v5.md 设计表一致；星云间距为真实近似三维间距（猎户-马头75、马头-礁湖5400、礁湖-鹰状3000、鹰状-欧米伽7100、欧米伽-银心22000光年），解说报距须用此数。",
               "aim/aim_rate_deg_s: 镜头朝向与角速度；转向见 aim_transitions（峰值<=30度/秒），环绕段 aim_rate=扫角/时长（<=20度/秒）。",
               "距目标全程单调不增；距地球仅鹰状->欧米伽段回落（目标离地球更近，方位所致）。"],
        aim_transitions=[dict(t_start=a, t_end=b, from_aim=c, to_aim=d, angle_deg=e,
                              peak_rate_deg_s=round(1.875 * e / (b - a), 1))
                         for a, b, c, d, e in AIM_TRANSITIONS],
        orbit_sweeps_deg=ORBIT_SWEEP,
        segments=[dict(segment=s[0], name=s[1], point=s[2], t_start=s[3], t_end=s[4],
                       nav_mode=s[5]) for s in SEG],
        samples=rows)
    out = os.path.join(BASE, "script", "trajectory_v5.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print("wrote", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
