import os, glob, subprocess, json, sys
import numpy as np
from PIL import Image, ImageDraw
# args: out_mp4 duration_s sheet_jpg times_csv
out, dur, sheet = sys.argv[1], float(sys.argv[2]), sys.argv[3]
times = [float(x) for x in sys.argv[4].split(',')]
FR = r'<WORKDIR>\se_frames_flyby'
files = sorted(glob.glob(os.path.join(FR, 'f*.jpg')))
print('frames', len(files), files[0], files[-1], Image.open(files[0]).size, flush=True)
means, diffs, prev = [], [], None
for i in range(0, len(files), 24):
    im = np.asarray(Image.open(files[i]).resize((320, 180)).convert('L'), dtype=float)
    means.append(round(float(im.mean()), 2))
    diffs.append(0 if prev is None else round(float(np.abs(im - prev).mean()), 2))
    prev = im
print('sec means', means)
print('sec diffs', diffs)
print('dark secs mean<2', [i for i, m in enumerate(means) if m < 2])
print('static secs diff<0.05', [i for i, d in enumerate(diffs) if 5 < i and d < 0.05])
json.dump(dict(means=means, diffs=diffs), open(out + '.framediff.json', 'w'))
# start: largest diff in first 15 s = jump to spline start (Goto Time 0)
cand = [(diffs[i], i) for i in range(1, min(16, len(diffs)))]
jump_sec = max(cand)[1]
print('jump_sec', jump_sec, 'diff', max(cand)[0])
# refine frame within that second
prev = None; best = (0, jump_sec * 24)
for i in range(max(0, (jump_sec - 1) * 24), min(len(files), (jump_sec + 1) * 24)):
    im = np.asarray(Image.open(files[i]).resize((320, 180)).convert('L'), dtype=float)
    if prev is not None:
        dd = float(np.abs(im - prev).mean())
        if dd > best[0]:
            best = (dd, i)
    prev = im
start = best[1]
print('start_frame_idx', start, 'diff', round(best[0], 2))
first = int(os.path.basename(files[0])[1:8])
pat = os.path.join(FR, 'f%07d.jpg')
cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', '24', '-start_number', str(first + start),
       '-i', pat, '-frames:v', str(int(dur * 24)), '-vf', 'scale=1280:720',
       '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'veryfast',
       '-movflags', '+faststart', out]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stderr[-500:]); print('encoded', out, os.path.getsize(out))
thumbs = []
for t in times:
    p = r'<WORKDIR>\qc_tmp_%d.jpg' % int(t)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i', out,
                    '-frames:v', '1', '-vf', 'scale=420:236', p])
    im = Image.open(p); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 90, 22], fill=(0, 0, 0))
    d.text((4, 4), f'{int(t)//60}:{int(t)%60:02d}', fill=(255, 255, 0))
    thumbs.append(im)
cols = 4; rowsn = (len(thumbs) + cols - 1) // cols
sh = Image.new('RGB', (420 * cols, 236 * rowsn))
for i, im in enumerate(thumbs):
    sh.paste(im, ((i % cols) * 420, (i // cols) * 236))
sh.save(sheet, quality=85)
print('sheet', sheet, os.path.getsize(sheet))
