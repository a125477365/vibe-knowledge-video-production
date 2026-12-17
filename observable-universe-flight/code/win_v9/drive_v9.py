import subprocess, sys, time, json, math, base64
# Local orchestration: router jump -> Windows PowerShell EncodedCommand.
# Usage: drive_v9.py key1,key2,...   (records, moves frames, encodes, QC)
def win(ps, timeout=900):
    enc = base64.b64encode(("$ProgressPreference='SilentlyContinue'; " + ps).encode('utf-16le')).decode()
    cmd = ["ssh", "-o", "ProxyCommand=none", "-o", "StrictHostKeyChecking=no",
           "-o", "ConnectTimeout=15", "-i", "<SSH_KEY>", "-p", "2222",
           "root@<HOST>",
           f"ssh -o StrictHostKeyChecking=no <USER>@<HOST> "
           f"powershell -NoProfile -EncodedCommand {enc}"]
    out = ''
    for attempt in range(6):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=timeout)
            out = (r.stdout + r.stderr)
        except subprocess.TimeoutExpired:
            out = 'timeout'
        if 'timed out' not in out and 'Connection to' not in out:
            break
        time.sleep(10)
    # strip CLIXML progress noise
    out = '\n'.join(l for l in out.splitlines() if 'CLIXML' not in l and '<Objs' not in l
                    and 'Ignoring unknown' not in l and 'skipping hostkey' not in l)
    return out.strip()

def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

MF = {m['key']: m for m in json.load(open(
    'manifest_v9.json'))['units']}

for key in sys.argv[1].split(','):
    m = MF[key]; T = m['duration']; durF = round(T * 24)
    recF = math.ceil(m['record_dur'] * 24); need = 192 + recF + 48
    window = int((m['record_dur'] + 16) * 7 + 180)
    log('SEG_START', key, 'T', round(T, 2), 'need', need)
    out = win(r"New-Item -ItemType Directory -Force <WORKDIR>\se_frames_flyby | Out-Null; "
              r"Get-ChildItem <WORKDIR>\se_frames_flyby\f*.jpg -ErrorAction SilentlyContinue | Remove-Item -Force; "
              rf"[IO.File]::WriteAllText('<WORKDIR>\ell_v9_mode.txt','record:v9e_{key}.se:{need}:{window}'); "
              r"Start-ScheduledTask MuseEllV9; Write-Output ELL_STARTED")
    log(out[-200:])
    t0 = time.time(); last = -1; stall_since = time.time(); fc = -1; ok = False
    while time.time() - t0 < 1500:
        time.sleep(30)
        out = win(r"(Get-ChildItem <WORKDIR>\se_frames_flyby\f*.jpg -ErrorAction SilentlyContinue).Count")
        try: fc = int(out.split()[-1])
        except Exception: fc = -1
        log(key, 'frames', fc, 'elapsed', int(time.time() - t0))
        if fc >= need:
            ok = True; break
        if fc != last and fc >= 0:
            last = fc; stall_since = time.time()
        elif time.time() - stall_since > 240:
            log(key, 'STALL', fc); break
    if not ok:
        log('SEG_FAIL', key, 'frames', fc, 'need', need)
        continue
    time.sleep(12)
    out = win(rf"New-Item -ItemType Directory -Force <WORKDIR>\fullv9\{key} | Out-Null; "
              rf"Get-ChildItem <WORKDIR>\fullv9\{key}\f*.jpg -ErrorAction SilentlyContinue | Remove-Item -Force; "
              rf"Move-Item <WORKDIR>\se_frames_flyby\f*.jpg <WORKDIR>\fullv9\{key} -Force; "
              rf"(Get-ChildItem <WORKDIR>\fullv9\{key}\f*.jpg).Count")
    log(key, 'moved', out[-200:])
    # encode [-0.5, T+0.5]: frame 180 = design t=-0.5 (192 = t=0)
    out = win(rf"ffmpeg -y -v error -framerate 24 -start_number 180 -i <WORKDIR>\fullv9\{key}\f%07d.jpg "
              rf"-frames:v {durF + 24} -vf scale=3840:2160 -c:v h264_nvenc -preset medium -b:v 35M -maxrate 45M "
              rf"-bufsize 90M -pix_fmt yuv420p -r 24 <WORKDIR>\fullv9\{key}.mp4; "
              rf"ffprobe -v error -show_entries format=duration -of csv=p=0 <WORKDIR>\fullv9\{key}.mp4; "
              rf"E:\miniconda3\python.exe <WORKDIR>\qc_v9.py {key} <WORKDIR>\fullv9\{key} 192 {durF}; "
              rf"(Get-Item <WORKDIR>\fullv9\{key}.mp4).Length")
    log(key, 'encode', out[-600:]); log('SEG_DONE', key)
log('DRIVE_DONE')
