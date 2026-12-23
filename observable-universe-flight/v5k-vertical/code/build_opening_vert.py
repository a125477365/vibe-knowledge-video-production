#!/usr/bin/env python3
"""v5k opening: Webb full frame -> arrow -> 3x box-zoom to MoM-z14.

MoM-z14 verified coordinate (original 24568x10240 px): (14767, 6375).
Evidence: annotated pull-out wedge tip at (2310,994)/3840x1600 ->
original ~(14777,6362); template-matching the official inset
(700x700 inner) against the clean original peaks at source crop
100x100 px, top-left (14714,6324), NCC 0.953-0.959, blob centroid
(14767,6375), stable for template sizes 80-120 px.  The blob is
~20 px wide in the original, so the final crop is 1440 px wide
(blob ~53 px on a 3840 screen, 2.67x upscale) instead of >=3840 px
(which would leave the blob ~20 px, not clearly discernible).

Stage0: full original letterboxed (3840 wide, 1600 tall, y offset 280).
Each zoom: white 16:9 box = next crop rect in current view, fades in,
then view rect eases (cubic in-out) to that crop; box expands with the
zoom and fades out.  After each zoom stabilises the arrow re-appears
at the MoM-z14 screen position recomputed from that stage's crop.
No text, no HUD in the animation itself (subtitles are muxed ASS).

Timeline is parameterised: --duration (opening segment), --arrow-time
(first arrow, aligned to narration mentioning MoM-z14), stage spacings
below.  Default = zh sample (voice 30.606s + 1.0s tail, arrow 8.6s =
end of pause before "编号MoM-z14", silencedetect -40dB).
Use --duration 25 --arrow-time 6 for the plain 25s animation sample,
--no-audio --no-flight for animation only (same for en, retime only).
"""
import argparse, json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
_cands=[os.environ.get("MOM_ORIG",""),os.path.join(HERE,"photos_v4","18d_mom_z14_weic2603c_clean_original.jpg"),os.path.expanduser("photos_v4/18d_mom_z14_weic2603c_clean_original.jpg"),r"G:\muse\universe-vertical\photos_v4\18d_mom_z14_weic2603c_clean_original.jpg"]
SRC=next((c for c in _cands if c and os.path.exists(c)),_cands[1])
ANN=os.path.join(os.path.dirname(SRC),"18b_mom_z14_cosmos_pullout.jpg")
W, H, FPS = 2160, 3840, 60
MOM = (14767.0, 6375.0)          # verified, original px
ORIG_W, ORIG_H = 24568, 10240

# view rects in original coords (x, y, w, h), all 16:9.
# Stage0 extends beyond the image vertically -> letterbox bars.
# vertical 9:16 views; stage0 full original width, large top/bottom bars;
# L1 half width, L2 full-height crop (5760x10240), L3 900x1600 blob ~48px
VIEWS = [
    (0.0, (ORIG_H - ORIG_W * 16 / 9) / 2, float(ORIG_W), ORIG_W * 16 / 9),
    (7642.0, -4981.0, 12284.0, 12284.0 * 16 / 9),
    (12117.0, 0.0, 5760.0, 10240.0),
    (14317.0, 5575.0, 900.0, 1600.0),
]

def mom_screen(view):
    x, y, w, h = view
    return ((MOM[0] - x) / w * W, (MOM[1] - y) / h * H)

def ease(u):
    u = min(1.0, max(0.0, u))
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2

def lerp_view(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(4))

class Renderer:
    def __init__(self):
        self.full = Image.open(SRC).convert("RGB")
        assert self.full.size == (ORIG_W, ORIG_H), self.full.size
        self.half = self.full.resize((ORIG_W // 2, ORIG_H // 2),
                                      Image.LANCZOS)
        self.cache = {}

    def base(self, view):
        """Render view rect to 3840x2160 (black outside the image)."""
        key = tuple(round(v / 4) for v in view)
        if key in self.cache:
            return self.cache[key].copy()
        x, y, w, h = view
        # source pyramid: half-res when crop is wide (still >=1.6x output)
        src, s = (self.half, 0.5) if w >= 7000 else (self.full, 1.0)
        ix0, iy0 = max(0.0, x), max(0.0, y)
        ix1, iy1 = min(float(ORIG_W), x + w), min(float(ORIG_H), y + h)
        crop = src.crop((round(ix0 * s), round(iy0 * s),
                         round(ix1 * s), round(iy1 * s)))
        dw = round((ix1 - ix0) / w * W); dh = round((iy1 - iy0) / h * H)
        crop = crop.resize((dw, dh), Image.LANCZOS)
        canvas = Image.new("RGB", (W, H), (0, 0, 0))
        canvas.paste(crop, (round((ix0 - x) / w * W),
                            round((iy0 - y) / h * H)))
        if len(self.cache) > 8:
            self.cache.clear()
        self.cache[key] = canvas
        return canvas.copy()

    def frame(self, view, arrow_alpha=0.0, arrow_slide=0.0,
              box=None, box_alpha=0.0, black=0.0):
        img = self.base(view)
        if box is not None and box_alpha > 0:
            x, y, w, h = view
            bx0 = (box[0] - x) / w * W; by0 = (box[1] - y) / h * H
            bx1 = (box[0] + box[2] - x) / w * W
            by1 = (box[1] + box[3] - y) / h * H
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            a = int(255 * box_alpha)
            d.rectangle([bx0, by0, bx1, by1], outline=(255, 255, 255, a),
                        width=4)
            # corner ticks, cinematic
            L = 54
            for cx, cy, sx, sy in [(bx0, by0, 1, 1), (bx1, by0, -1, 1),
                                   (bx0, by1, 1, -1), (bx1, by1, -1, -1)]:
                d.line([cx, cy, cx + sx * L, cy], fill=(255, 255, 255, a),
                       width=7)
                d.line([cx, cy, cx, cy + sy * L], fill=(255, 255, 255, a),
                       width=7)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        if arrow_alpha > 0:
            mx, my = mom_screen(view)
            # arrow from NW, tip stops short of the blob; slide-in along dir
            dx, dy = -0.80, -0.60           # unit-ish direction to tail
            slide = (1.0 - arrow_slide) * 90
            tip = (mx + dx * (54 + slide), my + dy * (54 + slide))
            tail = (mx + dx * (324 + slide), my + dy * (324 + slide))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            a = int(255 * arrow_alpha)
            # soft dark halo for legibility on bright fields
            d.line([tail, tip], fill=(0, 0, 0, int(a * 0.55)), width=17)
            d.line([tail, tip], fill=(255, 255, 255, a), width=9)
            # arrowhead: two barbs back from tip
            ang = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
            for da in (2.75, -2.75):
                hx = tip[0] + 54 * math.cos(ang + da)
                hy = tip[1] + 54 * math.sin(ang + da)
                d.line([tip, (hx, hy)], fill=(0, 0, 0, int(a * 0.55)),
                       width=17)
                d.line([tip, (hx, hy)], fill=(255, 255, 255, a), width=9)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        if black > 0:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)),
                              min(1.0, black))
        return img

def build_timeline(duration, arrow_time):
    """Return list of (t_start, t_end, kind, stage)."""
    t = arrow_time
    ev = [(0.0, t, "hold", 0)]
    # stage: arrow_hold, box_in, zoom
    plan = [(1.8, 0.6, 2.2), (1.7, 0.6, 2.2), (1.7, 0.6, 2.2)]
    for i, (ah, bi, zm) in enumerate(plan):
        ev.append((t, t + ah, "arrow", i)); t += ah
        ev.append((t, t + bi, "box", i)); t += bi
        ev.append((t, t + zm, "zoom", i)); t += zm
    ev.append((t, t + 2.0, "arrow", 3)); t += 2.0
    ev.append((t, duration, "final", 3))
    return ev

def frame_at(rnd, ev, t, duration):
    black = 0.0
    fade_start = duration - 0.7
    if t > fade_start:
        black = (t - fade_start) / 0.7
    for t0, t1, kind, st in ev:
        if t0 <= t < t1 or (t >= duration and kind == "final"):
            u = (t - t0) / max(1e-6, t1 - t0)
            if kind == "hold":
                return rnd.frame(VIEWS[0], black=black)
            if kind == "arrow":
                a = min(1.0, (t - t0) / 0.35, (t1 - t) / 0.30 + 0.001)
                return rnd.frame(VIEWS[st], arrow_alpha=max(0.0, a),
                                 arrow_slide=ease(min(1.0, (t - t0) / 0.45)),
                                 black=black)
            if kind == "box":
                a = min(1.0, (t - t0) / 0.40)
                return rnd.frame(VIEWS[st], box=VIEWS[st + 1],
                                 box_alpha=a, black=black)
            if kind == "zoom":
                view = lerp_view(VIEWS[st], VIEWS[st + 1], ease(u))
                ba = 1.0 if u < 0.65 else max(0.0, 1 - (u - 0.65) / 0.35)
                return rnd.frame(view, box=VIEWS[st + 1], box_alpha=ba,
                                 black=black)
            if kind == "final":
                # gentle push-in: shrink view 6% about MoM
                f = 1.0 - 0.06 * ease(u)
                x, y, w, h = VIEWS[3]
                view = (MOM[0] - (MOM[0] - x) * f, MOM[1] - (MOM[1] - y) * f,
                        w * f, h * f)
                return rnd.frame(view, black=black)
    return rnd.frame(VIEWS[3], black=1.0)

def audit_sheet(rnd, ev, flight_frame, out):
    """Evidence sheet: first / arrow+box per stage / final / flight /
    coordinate verification (inset vs original 100px crop)."""
    times = {"first": 0.5}
    for t0, t1, kind, st in ev:
        if kind == "arrow":
            times[f"arrow{st}"] = (t0 + t1) / 2
        if kind == "box":
            times[f"box{st}"] = t1 - 0.05
    dur = ev[-1][1]
    times["final"] = dur - 1.2
    order = ["first", "arrow0", "box0", "arrow1", "box1", "arrow2",
             "box2", "arrow3", "final"]
    labels = {"first": "1 first frame full (letterbox)",
              "arrow0": "2 arrow stage0", "box0": "3 box -> L1",
              "arrow1": "4 arrow L1 (relocated)", "box1": "5 box -> L2",
              "arrow2": "6 arrow L2 (relocated)", "box2": "7 box -> L3",
              "arrow3": "8 arrow L3 (relocated)",
              "final": "9 final hold MoM-z14"}
    tw, th, lab = 405, 720, 34
    cols, rows = 3, 4
    sheet = Image.new("RGB", (cols * tw, rows * (th + lab)), (16, 16, 16))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 24)
    except Exception:
        font = ImageFont.load_default()
    for i, k in enumerate(order):
        img = frame_at(rnd, ev, times[k], dur).resize((tw, th),
                                                       Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + lab)
        sheet.paste(img, (x, y + lab))
        d.text((x + 8, y + 4), f"{labels[k]}  t={times[k]:.1f}s",
               fill=(255, 255, 120), font=font)
    # row 4: flight cut-in + verification pair
    y = 3 * (th + lab)
    if flight_frame and os.path.exists(flight_frame):
        sheet.paste(Image.open(flight_frame).convert("RGB")
                    .resize((tw, th), Image.LANCZOS), (0, y + lab))
    d.text((8, y + 4), "10 flight cut-in (v5j zh 17.5s, Moon+Earth)",
           fill=(255, 255, 120), font=font)
    ann = Image.open(ANN).convert("RGB").crop((2929, 751, 3629, 1451))
    crop = rnd.full.crop((14714, 6324, 14814, 6424))
    for j, (im, labtxt) in enumerate([
            (ann, "11 official inset (MoM-z14)"),
            (crop.resize((700, 700), Image.LANCZOS),
             "12 orig 100x100 @14714,6324 centre=14767,6375")]):
        x = (j + 1) * tw
        im2 = im.resize((th, th), Image.LANCZOS)
        sheet.paste(im2, (x + (tw - th) // 2, y + lab))
        dd = ImageDraw.Draw(sheet)
        cx, cy = x + tw // 2, y + lab + th // 2
        dd.ellipse([cx - 46, cy - 46, cx + 46, cy + 46],
                   outline=(255, 60, 60), width=3)
        d.text((x + 8, y + 4), labtxt, fill=(255, 255, 120), font=font)
    sheet.save(out, quality=90)
    return times

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=31.606)
    ap.add_argument("--arrow-time", type=float, default=8.6)
    ap.add_argument("--out", default=os.path.expanduser(
        "sample_v5k_opening_zh.mp4"))
    ap.add_argument("--audit", default=os.path.expanduser(
        "v5k_opening_audit.jpg"))
    ap.add_argument("--audio", default=os.path.join(HERE, "opening_v5k_zh.wav"))
    ap.add_argument("--ass", default=os.path.join(
        HERE, "subtitles_opening_v5k_zh.ass"))
    ap.add_argument("--flight", default="/tmp/v5k/flight_copy.mp4",
                    help="v5j zh copy segment starting at orig 16.0s")
    ap.add_argument("--flight-start", type=float, default=1.5,
                    help="offset in --flight file (1.5 = orig 17.5s)")
    ap.add_argument("--flight-dur", type=float, default=5.0)
    ap.add_argument("--flight-frame", default="/tmp/v5k/flight_cut.jpg")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--no-flight", action="store_true")
    ap.add_argument("--audit-only", action="store_true")
    args = ap.parse_args()

    ev = build_timeline(args.duration, args.arrow_time)
    print("timeline:", [(round(a, 2), round(b, 2), k, s)
                         for a, b, k, s in ev])
    for i, v in enumerate(VIEWS):
        print(f"stage{i} view x={v[0]:.0f} y={v[1]:.0f} w={v[2]:.0f} "
              f"h={v[3]:.0f} MoM screen={mom_screen(v)}")
    rnd = Renderer()
    if args.audit:
        times = audit_sheet(rnd, ev, args.flight_frame, args.audit)
        print("audit:", args.audit, times)
    if args.audit_only:
        return

    n = round(args.duration * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"]
    filt, maps = [], []
    if not args.no_flight:
        cmd += ["-ss", str(args.flight_start), "-t", str(args.flight_dur),
                "-i", args.flight]
    if not args.no_audio:
        cmd += ["-i", args.audio,
                "-f", "lavfi", "-t", str(args.flight_dur if not args.no_flight else 0.1),
                "-i", "anullsrc=r=48000:cl=stereo"]
    # opening video (+ASS burn), flight fade-in, concat
    ass = ""
    if not args.no_audio and args.ass and os.path.exists(args.ass):
        # VM has no Microsoft YaHei; substitute metric-similar CJK sans.
        # On Windows encode, drop force_style to use YaHei as authored.
        ass = (f",subtitles='{args.ass}':force_style="
               f"'FontName=Noto Sans CJK SC'")
    if not args.no_flight:
        filt.append(f"[0:v]format=yuv420p{ass}[op]")
        filt.append("[1:v]format=yuv420p,fade=t=in:st=0:d=0.5[fl]")
        filt.append("[op][fl]concat=n=2:v=1:a=0[v]")
    else:
        filt.append(f"[0:v]format=yuv420p{ass}[v]")
    maps += ["-map", "[v]"]
    if not args.no_audio:
        ai = 2 if not args.no_flight else 1
        if not args.no_flight:
            filt.append(f"[{ai}:a][{ai+1}:a]concat=n=2:v=0:a=1[a]")
            maps += ["-map", "[a]"]
        else:
            maps += ["-map", f"{ai}:a"]
    cmd += ["-filter_complex", ";".join(filt)] + maps + [
        "-c:v", "libx264", "-preset", "fast", "-crf", "17",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", args.out]
    print(" ".join(cmd))
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(n):
            img = frame_at(rnd, ev, i / FPS, args.duration)
            p.stdin.write(img.tobytes())
            if i % 300 == 0:
                print(f"frame {i}/{n}", flush=True)
    finally:
        p.stdin.close()
    rc = p.wait()
    print("ffmpeg rc", rc, "out", args.out)
    if rc:
        sys.exit(rc)

if __name__ == "__main__":
    main()
