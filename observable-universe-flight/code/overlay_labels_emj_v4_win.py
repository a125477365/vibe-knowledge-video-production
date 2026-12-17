import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
# usage: overlay.py in.mp4 out.mp4 timeline.json start_frame_offset_s
inp, outp, tlj = sys.argv[1], sys.argv[2], sys.argv[3]
offset = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
d = json.load(open(tlj)); rows = d['rows']; centres = {k: np.array(v) for k, v in d['centres_km'].items()}
CN = dict(earth='地球', moon='月球', sun='太阳', mars='火星', jupiter='木星')
RAD = dict(earth=6371, moon=1737, sun=696000, mars=3390, jupiter=69911)
W, H, FPS = 1280, 720, 24
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 34)
font_s = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 28)
def interp(t):
    if t <= 0: return rows[0]
    if t >= rows[-1]['t']: return rows[-1]
    i = int(t / 0.1); u = t / 0.1 - i
    a, b = rows[i], rows[min(i + 1, len(rows) - 1)]
    r = {}
    for k in ('pos_km', 'aim', 'up'):
        r[k] = (np.array(a[k]) * (1 - u) + np.array(b[k]) * u).tolist()
    r['target'] = a['target']; return r
def project(r, pt):
    p = np.array(r['pos_km']); aim = np.array(r['aim']); aim /= np.linalg.norm(aim)
    up = np.array(r['up']); up = up - aim * np.dot(up, aim); up /= np.linalg.norm(up)
    right = np.cross(aim, up)
    v = pt - p; dist = np.linalg.norm(v); v /= dist
    z = np.dot(v, aim)
    if z < 0.2: return None
    tanh = math.tan(math.radians(22.5)); tanv = tanh * H / W
    x = (np.dot(v, right) / z) / tanh; y = (np.dot(v, up) / z) / tanv
    if abs(x) > 1.05 or abs(y) > 1.05: return None
    return (W / 2 + x * W / 2, H / 2 - y * H / 2, dist)
def visible_keys(t, r):
    ks = []
    if t < 36: ks += ['earth', 'moon', 'sun']
    if 30 < t < 82: ks += ['mars']
    if t > 76: ks += ['jupiter', 'sun']
    return ks
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', inp, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', outp],
                       stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = Image.frombytes('RGB', (W, H), buf); dr = ImageDraw.Draw(img)
    t = n / FPS - offset
    if t >= 0:
        r = interp(t)
        for k in visible_keys(t, r):
            pr = project(r, centres[k])
            if not pr: continue
            x, y, dist = pr
            # label offset above-right of disk, larger font
            lx, ly = x + 18, y - 52
            lx = min(max(lx, 8), W - 110); ly = min(max(ly, 8), H - 48)
            txt = CN[k]
            dr.text((lx + 2, ly + 2), txt, font=font, fill=(0, 0, 0))
            dr.text((lx, ly), txt, font=font, fill=(255, 255, 255))
            dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 220, 80))
    enc.stdin.write(img.tobytes()); n += 1
dec.wait(); enc.stdin.close(); enc.wait()
print('frames', n)
