#!/usr/bin/env python3
"""HUD overlay v5 (layout+MoM fix, see v5_scheme.md) for 《从地球飞向可观测宇宙边缘》 full_single25_endorbit (338亿光年 MoM-z14 终点绕行版).

Sync contract (user requirement): every HUD value is derived from the SAME
timeline that generated the recording, at the SAME second as the frame:
    frame t = (frame_index - 192) / 24
Position is interpolated from timeline rows (0.1 s spacing), velocity is a
central finite difference of interpolated positions, distances are computed
from centres_km, status/target come from the phase at t.  No separate HUD
clock, no lag: when the ship arrives in picture, nav ship + 距目标 reach the
target in the same frame.

Layout (user reference image):
  bottom-left : 速度 SPEED label, white speed arc, big number below arc
  bottom-centre: T+ HH:MM:SS / status · target / 距地球 X  距<target> Y
  bottom-right : circular nav map
      t < 520.83        solar-system orbit map (ecliptic top-down, log radius,
                     outer log zone to 200 AU with Voyager 1/2 markers)
      463 <= t < 1106.16 real Milky Way reconstruction image, circular crop,
                     ship icon (flame) oriented along velocity projected on
                     the galactic plane, 太阳系 marker
      t >= 982       no nav map (universe segment)
      982-1132 巡航中·宇宙深处; 1132-1144 减速中·MoM-z14;
      1144-1162 绕行中·MoM-z14; 1162-1176 转身回望, >=1176 停泊回望
      (·MoM-z14与银河系); 距目标 = 距MoM-z14 (derived centre, see Timeline)

CLI:
  overlay_hud.py INPUT_FRAMES_DIR OUTPUT_DIR START_FRAME N_FRAMES SCALE
                 [--timeline TIMELINE_JSON] [--mw-img MW_IMG]
      SCALE = output height, 720 or 2160.  Optional WORKERS (default cpu_count).
      Input frames f%07d.jpg.
      Output frames f%07d.jpg (same indices) in OUTPUT_DIR.
  overlay_hud.py --test   render hud_test_*.jpg from samples/shot_*.jpg
                          and print sync values at t=134/500/875.

Env: HUD_FONT_BOLD / HUD_FONT_REG font paths (Windows msyh default),
     HUD_TIMELINE, HUD_MW_IMG asset paths.
Deps: PIL + numpy only.
"""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TIMELINE_PATH = os.environ.get(
    "HUD_TIMELINE", os.path.join(HERE, "timeline_v4.json"))
MW_IMG_PATH = os.environ.get(
    "HUD_MW_IMG",
    os.path.join(HERE, "..", "..", "assets", "milkyway_reconstruction.jpg"))

C_KM_S = 299792.458
LY_KM = 9.4607e12
AU_KM = 1.495978707e8
FPS = 60
WARMUP_FRAMES = 480

CN = dict(earth="Earth", moon="Moon", sol="Sun", mars="Mars", jupiter="Jupiter",
          saturn="Saturn", uranus="Uranus", neptune="Neptune", pluto="Pluto",
          proxima="Proxima Centauri", orion="Orion Nebula",
          horsehead="Horsehead Nebula", lagoon="Lagoon Nebula",
          eagle="Eagle Nebula", omega="Omega Centauri",
          galcenter="Galactic Center", milkyway="Milky Way",
          voyager1="Voyager 1", voyager2="Voyager 2", mom="MoM-z14")

# phase prefix -> destination body (cruise phases are named for the NEXT body,
# while rows[].target during cruise is the body being left behind)
DEST = dict(opening="earth", earth="earth", mars="mars", jupiter="jupiter",
            saturn="saturn", uranus="uranus", neptune="neptune",
            pluto="pluto", voyager1="voyager1", solar="proxima",
            proxima="proxima",
            orion="orion", horsehead="horsehead", lagoon="lagoon",
            eagle="eagle", omega="omega", galcenter="galcenter",
            mw="mom", universe="mom")
# cruise phases named for body being LEFT: destination is next body
CRUISE_DEST = dict(voyager1_leave="proxima", earth_cruise="mars", mars_cruise="jupiter",
                   jupiter_cruise="saturn", saturn_cruise="uranus",
                   uranus_cruise="neptune", neptune_cruise="pluto")


def status_of(phase, t=0.0):
    if phase.startswith("opening"):
        return "Approaching"
    if phase == "universe_hold":
        return "Turning back" if t < 1314.16 else "Holding, looking back"  # camera turn 1158-1176
    if phase == "universe_recede" and t >= 1282.16:
        return "Orbiting"      # lateral bypass around MoM-z14 from 1144 s
    if phase == "universe_recede" and t >= 1256.16:
        return "Decelerating"      # radial deceleration to stop, 1132-1144 s
    if phase in ("voyager1_departure", "voyager1_approach"):
        return "Approaching"
    if phase == "voyager1_flyby":
        return "Orbiting"
    if phase == "voyager1_leave":
        return "Cruising"      # camera looks back at V1, ship cruises to Proxima
    if "approach" in phase:
        return "Decelerating"
    if "flyby" in phase:
        return "Orbiting"
    if "lookback" in phase or phase == "mw_recede":
        return "Cruising"      # lookback is camera only; status/dest = flight destination
    if "cruise" in phase and phase.split("_")[0] in (
            "earth", "mars", "jupiter", "saturn", "uranus", "neptune"):
        return "Accelerating"          # planet departure cruise = accelerating away
    return "Cruising"


# ---------------------------------------------------------------- timeline
class Timeline:
    def __init__(self, path=None):
        path = path or TIMELINE_PATH
        d = json.load(open(path, encoding="utf-8"))
        self.total_s = d["total_s"]
        self.rows = d["rows"]
        self.centres = {k: np.array(v, dtype=float)
                        for k, v in d["centres_km"].items()}
        # MoM-z14 centre: not in timeline centres_km; derived exactly as in
        # build_full_single_v25_endorbit.py: MW + 10364 Mpc * MOM_DIR.
        # Verified: final pos is 1500 ly from it (real-size MoM-z14, user 2026-12-20).
        _mom_dir = np.array([0.49819628046465847, 0.03966281753264998, -0.8661566411663373])
        self.centres["mom"] = (10364.0e6 * 3.08567758149137e13
                               * _mom_dir / np.linalg.norm(_mom_dir)
                               + np.array([834.0640904223533, 44.28630401901958,
                                           -1422.624724354342]) * 9.4607e12)
        self._t = np.array([r["t"] for r in self.rows])
        self._pos = np.array([r["pos_km"] for r in self.rows], dtype=float)
        self._build_bases()

    def _build_bases(self):
        # ecliptic plane from planet centres (solar nav, top-down)
        pts = np.array([self.centres[k] for k in
                        ("earth", "mars", "jupiter", "saturn", "uranus",
                         "neptune", "pluto")])
        _, _, vt = np.linalg.svd(pts - pts.mean(0))
        self.ecl_e1, self.ecl_e2 = vt[0], vt[1]
        # galactic plane from galactic target centres rel. to MW centre
        mw = self.centres["milkyway"]
        gpts = np.array([self.centres[k] - mw for k in
                         ("proxima", "orion", "horsehead", "lagoon", "eagle",
                          "omega", "galcenter")])
        _, _, gvt = np.linalg.svd(gpts)
        normal = gvt[2]
        sun_dir = self.centres["sol"] - mw
        sun_dir = sun_dir - normal * np.dot(sun_dir, normal)
        self.gal_e1 = sun_dir / np.linalg.norm(sun_dir)   # MW centre -> Sun
        self.gal_e2 = np.cross(normal, self.gal_e1)
        self.gal_normal = normal

    def pos_at(self, t):
        t = min(max(t, 0.0), self.total_s)
        i = int(np.searchsorted(self._t, t)) - 1
        i = min(max(i, 0), len(self.rows) - 2)
        t0, t1 = self._t[i], self._t[i + 1]
        u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
        return self._pos[i] * (1 - u) + self._pos[i + 1] * u

    def aim_up_at(self, t):
        """Camera aim/up at t (linear interp of timeline rows, normalised)."""
        t = min(max(t, 0.0), self.total_s)
        i = int(np.searchsorted(self._t, t)) - 1
        i = min(max(i, 0), len(self.rows) - 2)
        t0, t1 = self._t[i], self._t[i + 1]
        u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
        aim = np.array(self.rows[i]["aim"], float) * (1 - u) + np.array(self.rows[i + 1]["aim"], float) * u
        up = np.array(self.rows[i]["up"], float) * (1 - u) + np.array(self.rows[i + 1]["up"], float) * u
        aim = aim / np.linalg.norm(aim)
        up = up - aim * float(np.dot(up, aim))
        return aim, up / np.linalg.norm(up)

    def row_at(self, t):
        i = int(np.searchsorted(self._t, min(max(t, 0.0), self.total_s),
                                  side="right")) - 1
        return self.rows[min(max(i, 0), len(self.rows) - 1)]

    def state_at(self, t):
        """All HUD values at exact film time t (seconds)."""
        t = min(max(t, 0.0), self.total_s)
        pos = self.pos_at(t)
        row = self.row_at(t)
        dt = 0.1
        if row["phase"] == "universe_hold":
            vel = (self.pos_at(t + dt) - pos) / dt   # stopped: exactly 0
        else:
            vel = (self.pos_at(t + dt) - self.pos_at(t - dt)) / (
                min(t + dt, self.total_s) - max(t - dt, 0.0))
        speed = float(np.linalg.norm(vel))
        phase = row["phase"]
        dest = CRUISE_DEST.get(phase, DEST[phase.split("_")[0]])
        return dict(
            t=t, phase=phase, status=status_of(phase, t), dest=dest,
            dest_cn=CN[dest], dest_label=("MoM-z14 & Milky Way" if phase=="universe_hold" else "Pillars of Creation" if phase=="eagle_flyby" and 838.81 <= t < 856.81 else CN[dest]), pos=pos, vel=vel, speed_km_s=speed,
            dist_earth_km=float(np.linalg.norm(pos - self.centres["earth"])),
            dist_dest_km=float(np.linalg.norm(pos - self.centres[dest])),
        )


# ---------------------------------------------------------------- formatting
def fmt_speed(v_km_s):
    if v_km_s < 10:
        return f"{v_km_s:.1f}", "km/s"
    if v_km_s < 0.1 * C_KM_S:
        return f"{v_km_s:,.0f}", "km/s"
    x = v_km_s / C_KM_S
    if x < 10:
        s = f"{x:.2f}"
    elif x < 100:
        s = f"{x:.1f}"
    elif x < 1e6:
        s = f"{x:,.0f}"
    elif x < 1e9:
        s = f"{x / 1e6:,.2f} million"
    elif x < 1e10:
        s = f"{x / 1e6:,.0f} million"
    elif x < 1e13:
        s = f"{x / 1e9:,.1f} billion"
    elif x < 1e16:
        s = f"{x / 1e12:,.1f} trillion"
    else:
        s = f"{x / 1e15:,.1f} quadrillion"
    return f"{s} x light speed", ""


def fmt_dist(km):
    if km < 1e6:
        return f"{km:,.0f} km"
    if km < 1e9:
        return f"{km / 1e6:,.1f} million km"
    if km < 0.5 * LY_KM:
        return f"{km / 1e9:,.2f} billion km"
    ly = km / LY_KM
    if ly < 1e6:
        return f"{ly:,.1f} light-years" if ly < 100 else f"{ly:,.0f} light-years"
    if ly < 1e9:
        return f"{ly / 1e6:,.1f} million light-years"
    return f"{ly / 1e9:,.2f} billion light-years"


def fmt_tplus(t):
    t = int(t)
    return f"T+ {t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"


# ---------------------------------------------------------------- fonts
def _font(size, bold=False):
    env = os.environ.get("HUD_FONT_BOLD" if bold else "HUD_FONT_REG")
    cands = [env] if env else []
    cands += [r"C:\Windows\Fonts\msyhbd.ttc" if bold
              else r"C:\Windows\Fonts\msyh.ttc",
              r"C:\Windows\Fonts\simhei.ttf",
              "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc" if bold
              else "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold
              else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]
    for p in cands:
        if p and os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


class Hud:
    """Draws HUD at any output height; layout authored at 1280x720."""

    def __init__(self, tl, height):
        # vertical 9:16, authored 720x1280, s=3 at 2160x3840
        self.tl = tl
        self.H = height
        self.W = height * 9 // 16
        self.s = height / 1280.0
        s = self.s
        self.f_label = _font(int(15 * s))
        self.f_speed = _font(int(30 * s), bold=True)
        self.f_unit = _font(int(15 * s))
        self.f_tplus = _font(int(30 * s), bold=True)
        self.f_status = _font(int(19 * s))
        self.f_dist = _font(int(17 * s))
        self.f_voy = _font(int(17 * s), bold=True)
        self.f_nav = _font(int(13 * s))
        self._mw_cache = {}
        self._overlay_cache = {}
        self._nav_solar_base = None

    # -- helpers ------------------------------------------------------
    def _center(self, d, x, y, text, font, fill=(255, 255, 255, 255)):
        d.text((x - d.textlength(text, font=font) / 2, y), text,
               font=font, fill=fill, stroke_width=max(1, int(2 * self.s)),
               stroke_fill=(0, 0, 0, 160))

    def _center_fit(self, d, x, y, text, font, max_w, fill=(255, 255, 255, 255)):
        f = font
        while d.textlength(text, font=f) > max_w and f.size > 10 * self.s:
            f = _font(int(f.size * 0.92), bold=("Bold" in str(getattr(f, "font", ""))))
        self._center(d, x, y, text, f, fill)

    def _ship(self, d, x, y, vx, vy):
        s = self.s
        n = math.hypot(vx, vy)
        if n < 1e-12:
            vx, vy, n = 1.0, 0.0, 1.0
        ux, uy = vx / n, vy / n
        px, py = -uy, ux
        def P(a, b):
            return (x + (a * ux + b * px) * s, y + (a * uy + b * py) * s)
        # orange flame
        d.polygon([P(-13, 0), P(-5, 2.6), P(-5, -2.6)], fill=(255, 150, 50, 255))
        d.polygon([P(-9, 0), P(-5, 1.4), P(-5, -1.4)], fill=(255, 210, 110, 255))
        # fins
        d.polygon([P(-2, 2.2), P(-6, 5.2), P(-5, 1.6)], fill=(255, 120, 70, 255))
        d.polygon([P(-2, -2.2), P(-6, -5.2), P(-5, -1.6)], fill=(255, 120, 70, 255))
        # white rocket body, pointed nose
        d.polygon([P(10, 0), P(3, 3.0), P(-5, 2.6), P(-5, -2.6), P(3, -3.0)],
                  fill=(255, 255, 255, 255), outline=(170, 180, 195, 255))
        wx, wy = P(3.5, 0)
        d.ellipse([wx - 1.6 * s, wy - 1.6 * s, wx + 1.6 * s, wy + 1.6 * s],
                  fill=(90, 160, 220, 255))
        d.text((x + 9 * s, y - 15 * s), "Ship", font=self.f_nav,
               fill=(255, 255, 255, 255),
               stroke_width=max(1, int(2 * s)), stroke_fill=(0, 0, 0, 160))

    # -- nav maps -----------------------------------------------------
    # 8 planets only (Pluto is a dwarf: no orbit ring).  Semi-major axes AU.
    PLANETS = (("mercury", 0.387), ("venus", 0.723), ("earth", 1.0),
               ("mars", 1.524), ("jupiter", 5.203), ("saturn", 9.537),
               ("uranus", 19.19), ("neptune", 30.07))

    def _orbit_rr(self, r_au):
        """Log radius: Mercury 0.13R ... Neptune 0.82R (unchanged), then
        outer log zone 30.07->200 AU maps 0.82R->0.95R so Voyager markers
        fit inside the disc: V1 (ecliptic-projected 141 AU) 0.926R,
        V2 (113 AU) 0.911R (R=nav disc radius)."""
        R = 75 * self.s  # vertical nav disc R72 (orbit scale)
        if r_au > 30.07:
            u = math.log10(r_au / 30.07) / math.log10(200.0 / 30.07)
            return R * (0.82 + 0.13 * min(max(u, 0.0), 1.0))
        u = math.log10(max(r_au, 0.387) / 0.387) / math.log10(30.07 / 0.387)
        return R * (0.13 + 0.69 * min(max(u, 0.0), 1.15))

    def _solar_base(self):
        if self._nav_solar_base is not None:
            return self._nav_solar_base
        s, tl = self.s, self.tl
        cx, cy, R = 602 * s, 1064 * s, 72 * s  # vertical nav R72
        base = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(base)
        d.ellipse([cx - R, cy - R, cx + R, cy + R],
                  fill=(5, 8, 18, 165), outline=(205, 215, 225, 210),
                  width=max(1, int(s)))
        # Earth ecliptic angle anchors Mercury/Venus (no centres in
        # timeline): mean longitudes at frozen epoch: Mercury 318, Venus 142,
        # Earth 190 deg, so offsets +128 / -48 deg from Earth.
        ea = math.atan2(float(np.dot(tl.centres["earth"], tl.ecl_e2)),
                        float(np.dot(tl.centres["earth"], tl.ecl_e1)))
        approx_ang = {"mercury": ea + math.radians(128),
                      "venus": ea - math.radians(48)}
        for k, a_au in self.PLANETS:
            rr = self._orbit_rr(a_au)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                      outline=(195, 180, 150, 150), width=max(1, int(s)))
            if k in tl.centres:
                ang = math.atan2(float(np.dot(tl.centres[k], tl.ecl_e2)),
                                 float(np.dot(tl.centres[k], tl.ecl_e1)))
            else:
                ang = approx_ang[k]
            px, py = cx + rr * math.cos(ang), cy - rr * math.sin(ang)
            d.ellipse([px - 3 * s, py - 3 * s, px + 3 * s, py + 3 * s],
                      fill=(225, 205, 175, 255))
        d.ellipse([cx - 4 * s, cy - 4 * s, cx + 4 * s, cy + 4 * s],
                  fill=(255, 210, 110, 255))
        # Voyager 1/2 markers (ecliptic-projected, outer log zone)
        for key, col, lab in (("voyager1", (255, 217, 102, 255), "Voyager 1"),
                              ("voyager2", (128, 217, 255, 255), "Voyager 2")):
            if key not in tl.centres:
                continue
            mx, my, _, _ = self._solar_proj(tl.centres[key])
            d.ellipse([mx - 3 * s, my - 3 * s, mx + 3 * s, my + 3 * s],
                      fill=col, outline=(20, 24, 34, 255))
            # label toward disc centre so it stays inside
            lx = mx + (cx - mx) * 0.48
            ly = my + (cy - my) * 0.48 - 7 * s
            self._center(d, lx, ly, lab, self.f_nav, col)
        self._nav_solar_base = base
        return base

    def _solar_proj(self, p_km):
        s, tl = self.s, self.tl
        cx, cy, R = 602 * s, 1064 * s, 72 * s  # vertical nav R72
        x = float(np.dot(p_km, tl.ecl_e1))
        y = float(np.dot(p_km, tl.ecl_e2))
        r_au = math.hypot(x, y) / AU_KM
        rr = self._orbit_rr(r_au)
        # Pluto leg: ship must read beyond Neptune's (8th) orbit near the
        # disc edge, not on Uranus.  Pluto's current heliocentric distance
        # (~30 AU) is Neptune-like, so ease ship radius outward past 20 AU
        # toward 0.93R (its orbit semi-major axis is 39.5 AU).
        if r_au > 20.0 and rr < 0.86 * R:
            u = min((r_au - 20.0) / 10.0, 1.0)
            rr += (0.86 * R - rr) * (u * u * (3 - 2 * u)) * 0.85
        rr = min(rr, R - 7 * s)
        a = math.atan2(y, x)
        return cx + rr * math.cos(a), cy - rr * math.sin(a), a, rr

    def _nav_solar(self, img, d, st):
        s, tl = self.s, self.tl
        img.alpha_composite(self._solar_base())
        sx, sy, _, _ = self._solar_proj(st["pos"])
        vx = float(np.dot(st["vel"], tl.ecl_e1))
        vy = -float(np.dot(st["vel"], tl.ecl_e2))
        self._ship(d, sx, sy, vx, vy)
        return sx / s, sy / s

    def _mw_disc(self, R):
        key = int(R)
        if key not in self._mw_cache:
            im = Image.open(MW_IMG_PATH).convert("RGBA").resize(
                (key * 2, key * 2), Image.LANCZOS)
            mask = Image.new("L", (key * 2, key * 2), 0)
            ImageDraw.Draw(mask).ellipse([0, 0, key * 2, key * 2], fill=255)
            im.putalpha(mask)
            self._mw_cache[key] = im
        return self._mw_cache[key]

    def _nav_mw(self, img, d, st):
        s, tl = self.s, self.tl
        cx, cy, R = 602 * s, 1064 * s, 72 * s  # vertical nav R72
        img.alpha_composite(self._mw_disc(R), (int(cx - R), int(cy - R)))
        d.ellipse([cx - R, cy - R, cx + R, cy + R],
                  outline=(205, 215, 225, 210), width=max(1, int(s)))
        # Image orientation: Sun sits down-right of centre on the Orion spur
        # in the reconstruction; rotate galactic-plane coords so the Sun
        # marker lands there.  Scale: disc radius ~55,000 ly.
        sun_ang = math.radians(52)          # screen angle of Sun from centre
        scale = 0.92 * R / (55000 * LY_KM)  # px per km, linear

        def proj(p_km):
            rel = p_km - tl.centres["milkyway"]
            u = float(np.dot(rel, tl.gal_e1))   # toward Sun direction
            v = float(np.dot(rel, tl.gal_e2))
            # rotate (u,v): u-axis -> sun_ang on screen
            x = u * math.cos(sun_ang) - v * math.sin(sun_ang)
            y = u * math.sin(sun_ang) + v * math.cos(sun_ang)
            px, py = cx + x * scale, cy + y * scale
            dx, dy = px - cx, py - cy
            dd = math.hypot(dx, dy)
            lim = R - 10 * s
            if dd > lim:                        # clamp, direction preserved
                px, py = cx + dx / dd * lim, cy + dy / dd * lim
            return px, py

        # 太阳系 marker (fixed: Sun position from centres)
        mx, my = proj(tl.centres["sol"])
        d.ellipse([mx - 3.5 * s, my - 3.5 * s, mx + 3.5 * s, my + 3.5 * s],
                  fill=(255, 210, 110, 255))
        self._center(d, mx, my + 6 * s, "Solar System", self.f_nav)
        sx, sy = proj(st["pos"])
        vu = float(np.dot(st["vel"], tl.gal_e1))
        vv = float(np.dot(st["vel"], tl.gal_e2))
        vx = vu * math.cos(sun_ang) - vv * math.sin(sun_ang)
        vy = vu * math.sin(sun_ang) + vv * math.cos(sun_ang)
        self._ship(d, sx, sy, vx, vy)
        return sx / s, sy / s

    # -- main draw ----------------------------------------------------
    def overlay(self, t):
        """Cached RGBA overlay for integer second floor(t).

        HUD text/nav are rendered once per second and reused for its 24
        frames; values are state_at(floor(t)), i.e. the same second the
        frame belongs to (no lag beyond <1 s, T+ unchanged)."""
        key = int(math.floor(t * 15))  # v5g: 15fps, no 4fps jump
        if key in self._overlay_cache:
            return self._overlay_cache[key]
        img = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        st = self._draw(img, key / 15.0)
        if len(self._overlay_cache) > 16:
            self._overlay_cache.clear()
        self._overlay_cache[key] = (img, st)
        return img, st

    def draw(self, img, t):
        """img: PIL RGBA at (W,H).  t: exact film time in seconds."""
        ov, st = self.overlay(t)
        img.alpha_composite(ov)
        return st


    # -- photo PiP overlay (v4) ---------------------------------------
    def _photo_pip(self, img, t):
        sched = getattr(self, "_photo_sched", None)
        if sched is None:
            import json as _json
            p = os.environ.get("PHOTO_SCHEDULE", "")
            sched = _json.load(open(p, encoding="utf-8")) if p and os.path.exists(p) else []
            self._photo_sched = sched
            self._photo_cache = {}
        s = self.s
        for ph in sched:
            _start = ph["start"]  # v5k vertical: Webb card aligns narration mention (zh 1217.035 / en 1217.334)
            if not (_start <= t < ph["end"]):
                continue
            fade = min(1.0, (t - _start) / 0.8, (ph["end"] - t) / 0.8)
            if fade <= 0:
                continue
            key = ph["key"]
            if key not in self._photo_cache:
                base = os.environ.get("PHOTO_DIR", "")
                im = Image.open(os.path.join(base, ph["file"])).convert("RGB")
                W = int(256 * s); Hmax = int(192 * s)  # v5g: PiP ~20% frame width (was 28%), all bodies
                # cover-crop to W x min(Hmax, proportional)
                scale = W / im.width
                h = int(im.height * scale)
                im = im.resize((W, h), Image.LANCZOS)
                if h > Hmax:
                    top = (h - Hmax) // 2
                    im = im.crop((0, top, W, top + Hmax)); h = Hmax
                cap_h = int(28 * s)
                card = Image.new("RGBA", (W + int(8*s), h + cap_h + int(8*s)), (10, 12, 18, 235))
                card.paste(im, (int(4*s), int(4*s)))
                d = ImageDraw.Draw(card)
                d.rectangle([0, 0, card.width - 1, card.height - 1], outline=(220, 228, 238, 255), width=max(1, int(2*s)))
                font = _font(int(15 * s))
                cap = ph["caption"]
                while d.textlength(cap, font=font) > W - int(8*s) and font.size > 10 * s:
                    font = _font(int(font.size * 0.92))
                d.text((int(8*s), h + int(8*s)), cap, font=font, fill=(255, 255, 255, 255))
                self._photo_cache[key] = card
            card = self._photo_cache[key].copy()
            if fade < 1.0:
                a = card.split()[3].point(lambda v: int(v * fade))
                card.putalpha(a)
            x = int(24 * s) if key == "mom_hold" else (self.W - card.width) // 2; y = int(36 * s)  # vertical: mom card top-left (narration), others top-centre
            img.alpha_composite(card, (x, y))


    # -- MoM-z14 AI simulation main body (user 2026-12-20) ----------------
    def _draw(self, img, t):
        s = self.s
        st = self.tl.state_at(t)
        d = ImageDraw.Draw(img)
        # speed gauge, bottom-left
        gx = 118 * s  # vertical bottom-left
        self._center(d, gx, 1000 * s, "SPEED", self.f_label,
                     (232, 238, 244, 255))
        box = [63 * s, 1026 * s, 173 * s, 1090 * s]
        d.arc(box, 180, 360, fill=(125, 125, 135, 255),
              width=max(2, int(7 * s)))
        v = st["speed_km_s"]
        frac = 0.0 if v <= 0 else min(max(
            (math.log10(v) - 2.0) / 20.0, 0.0), 1.0)
        d.arc(box, 180, 180 + 180 * frac, fill=(255, 255, 255, 255),
              width=max(2, int(7 * s)))
        num, unit = fmt_speed(st["speed_km_s"])
        f_sp = self.f_speed
        while d.textlength(num, font=f_sp) > 200 * s and f_sp.size > 12 * s:
            f_sp = _font(int(f_sp.size * 0.9), bold=True)
        self._center(d, gx, 1082 * s, num, f_sp)
        if unit:
            self._center(d, gx, 1128 * s, unit, self.f_unit,
                         (205, 215, 225, 255))
        # centre block
        cx = self.W / 2
        # Voyager own-speed line (v26): V1 389-439, V1+V2 in solar
        # v5: above T+ (y=508/720); HUD band bottom ~636/720, subtitle single line bottommost (ASS MarginV=14, top ~665/720).
        if 437.26 <= t < 520.83:
            _a = min(1.0, (t - 437.26) / 1.0, (520.83 - t) / 1.0)
            _txt = ("Voyager 1 speed \u224817 km/s" if t < 496.30 else
                    "Voyager 1 \u224817 km/s \u00b7 Voyager 2 \u224815 km/s")
            self._center_fit(d, cx, 962 * s, _txt, self.f_voy, 300 * s,
                             (255, 217, 102, int(255 * max(_a, 0.0))))
        self._center(d, cx, 1008 * s, fmt_tplus(t), self.f_tplus)
        self._center_fit(d, cx, 1046 * s,
                         f"{st['status']} · {st['dest_label']}", self.f_status,
                         300 * s, (238, 242, 246, 255))
        self._center_fit(d, cx, 1074 * s,
                     f"From Earth {fmt_dist(st['dist_earth_km'])}",
                     self.f_dist, 300 * s, (198, 208, 220, 255))
        self._center_fit(d, cx, 1100 * s,
                     f"From {st['dest_cn']} {fmt_dist(st['dist_dest_km'])}",
                     self.f_dist, 300 * s, (198, 208, 220, 255))
        # nav map
        ship_xy = None
        if t < 520.83:
            ship_xy = self._nav_solar(img, d, st)
        elif t < 1106.16:
            ship_xy = self._nav_mw(img, d, st)
        st["ship_nav_xy_720"] = ship_xy
        # v5j: MoM-z14 body+name and Milky Way name are in-game only;
        # overlay draws neither (user 2026-12-21).
        self._photo_pip(img, t)
        return st


# ---------------------------------------------------------------- CLI
_W = {}

def _worker_init(height):
    _W["hud"] = Hud(Timeline(), height)

def _worker_frame(args):
    inp, outp, idx = args
    hud = _W["hud"]
    t = (idx - WARMUP_FRAMES) / FPS
    img = Image.open(os.path.join(inp, f"f{idx:07d}.jpg"))
    img.draft("RGB", (hud.W, hud.H))   # JPEG DCT downscale on decode
    img = img.convert("RGBA")
    if img.size != (hud.W, hud.H):
        img = img.resize((hud.W, hud.H), Image.BILINEAR)
    hud.draw(img, t)
    img.convert("RGB").save(os.path.join(outp, f"f{idx:07d}.jpg"),
                            quality=92)
    return idx

def run_frames(inp, outp, start_frame, n_frames, height, workers=None):
    os.makedirs(outp, exist_ok=True)
    workers = workers or os.cpu_count() or 1
    jobs = [(inp, outp, start_frame + i) for i in range(n_frames)]
    if workers == 1:
        _worker_init(height)
        for i, job in enumerate(jobs):
            _worker_frame(job)
            if (i + 1) % 480 == 0:
                print(f"{i + 1}/{n_frames}", flush=True)
    else:
        with Pool(workers, initializer=_worker_init,
                   initargs=(height,)) as pool:
            for i, _ in enumerate(pool.imap_unordered(
                    _worker_frame, jobs, chunksize=24)):
                if (i + 1) % 480 == 0:
                    print(f"{i + 1}/{n_frames}", flush=True)
    print(f"done {n_frames} frames -> {outp} (workers={workers})")


def run_test():
    tl = Timeline()
    hud = Hud(tl, 720)
    samples = os.path.join(HERE, "..", "samples")
    cases = [(40, "shot_solar2.jpg", "hud_test_earth.jpg"),
             (134, "shot_solar2.jpg", "hud_test_solar.jpg"),
             (380, "shot_solar2.jpg", "hud_test_pluto.jpg"),
             (500, "shot_nebula.jpg", "hud_test_galactic.jpg"),
             (875, "shot_mw.jpg", "hud_test_mw.jpg"),
             (1000, "shot_last.jpg", "hud_test_universe.jpg")]
    for t, bg, out in cases:
        img = Image.open(os.path.join(samples, bg)).convert("RGBA")
        img = img.resize((1280, 720), Image.LANCZOS)
        st = hud.draw(img, float(t))
        path = os.path.join(samples, out)
        img.convert("RGB").save(path, quality=90)
        num, unit = fmt_speed(st["speed_km_s"])
        if t < 520.83:
            sx, sy = st["ship_nav_xy_720"]
            ship_r = math.hypot(sx - 1140, sy - 556) / 80
            orbits = {k: round(hud._orbit_rr(a) / 88, 3)
                      for k, a in hud.PLANETS}
            print(f"  nav ship_r={ship_r:.3f}R orbit_r={orbits}")
        print(f"t={t}s phase={st['phase']} status={st['status']} "
              f"dest={st['dest_cn']} speed={st['speed_km_s']:,.1f} km/s "
              f"({num} {unit}) dist_earth={fmt_dist(st['dist_earth_km'])} "
              f"dist_dest={fmt_dist(st['dist_dest_km'])} "
              f"ship_nav_xy(720p)={st['ship_nav_xy_720']} -> {path}")


def run_overlay_seq(outp, height, fps=4):
    """Transparent HUD PNG sequence: hud_%05d.png at `fps` (default 4,
    matching overlay() 0.25 s quantization; frame i = t=i/fps).
    Composite in ffmpeg: -framerate 4 -i hud_%05d.png ... overlay=0:0
    with shortest=0; or use run_frames on Windows instead."""
    os.makedirs(outp, exist_ok=True)
    n = int(round(Timeline().total_s * fps))
    jobs = [(outp, height, fps, i) for i in range(n)]
    with Pool(os.cpu_count() or 1) as pool:
        for i, _ in enumerate(pool.imap_unordered(_overlay_job, jobs,
                                                  chunksize=16)):
            if (i + 1) % 960 == 0:
                print(f"{i + 1}/{n}", flush=True)
    print(f"done {n} overlay PNGs ({height}p, {fps}fps) -> {outp}")


_OH = {}
def _overlay_job(args):
    outp, height, fps, i = args
    if "hud" not in _OH:
        _OH["hud"] = Hud(Timeline(), height)
    img, _ = _OH["hud"].overlay(i / fps)
    img.save(os.path.join(outp, f"hud_{i:05d}.png"))
    return i


def run_states():
    tl = Timeline()
    for t in (0, 40, 134, 380, 400, 425, 450, 463, 500, 740, 765, 790,
              900, 982, 1020, 1082, 1131, 1132, 1140, 1144, 1150, 1158,
              1161.3, 1162, 1170, 1176, 1192):
        st = tl.state_at(float(t))
        num, unit = fmt_speed(st["speed_km_s"])
        print(f"t={t:7} phase={st['phase']:18} {st['status']}·{st['dest_label']} "
              f"speed={num}{unit} dist_earth={fmt_dist(st['dist_earth_km'])} "
              f"dist_{st['dest_cn']}={fmt_dist(st['dist_dest_km'])}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--test":
        run_test()
    elif len(sys.argv) >= 2 and sys.argv[1] == "--states":
        run_states()
    elif len(sys.argv) >= 4 and sys.argv[1] == "--overlay-seq":
        run_overlay_seq(sys.argv[2], int(sys.argv[3]),
                        int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    elif len(sys.argv) >= 6:
        args = sys.argv[1:]
        for flag, var in (("--timeline", "TIMELINE_PATH"),
                          ("--mw-img", "MW_IMG_PATH")):
            if flag in args:
                i = args.index(flag)
                globals()[var] = args[i + 1]
                del args[i:i + 2]
        run_frames(args[0], args[1], int(args[2]), int(args[3]),
                   int(args[4]), int(args[5]) if len(args) > 5 else None)
    else:
        print(__doc__)
        sys.exit(2)
