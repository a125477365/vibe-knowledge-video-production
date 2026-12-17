import subprocess, sys, time, json
SSH=["ssh","-o","ProxyCommand=none","-o","StrictHostKeyChecking=no","-o","ConnectTimeout=15",
     "-i","<SSH_KEY>","-p","2222","root@<HOST>"]
def win(ps):
    cmd=SSH+[f'ssh <USER>@<HOST> "powershell -NoProfile -Command \\"{ps}\\""']
    r=subprocess.run(cmd,capture_output=True,text=True,errors='replace',timeout=300)
    return (r.stdout+r.stderr).strip()
def log(*a): print(time.strftime('%H:%M:%S'),*a,flush=True)
MF={m['key']:m for m in json.load(open('manifest_v7.json'))}
for key in sys.argv[1].split(','):
    m=MF[key]; dur=int(m['record_dur']); durF=dur*24; need=192+durF+48
    window=int((dur+16)*7+180)
    log('SEG_START',key,'dur',dur,'need',need)
    out=win(f"New-Item -ItemType Directory -Force D:\\\\workdir\\\\se_frames_flyby | Out-Null; "
            f"Get-ChildItem D:\\\\workdir\\\\se_frames_flyby\\\\f*.jpg -ErrorAction SilentlyContinue | Remove-Item -Force; "
            f"[IO.File]::WriteAllText('D:\\\\workdir\\\\ell_v7_mode.txt','record:v7_{key}.se:{need}:{window}'); "
            f"Start-ScheduledTask MuseEllV7; Write-Output ELL_STARTED")
    log(out[-200:])
    t0=time.time(); last=-1; stall_since=time.time()
    while time.time()-t0<900:
        time.sleep(30)
        out=win("(Get-ChildItem D:\\\\workdir\\\\se_frames_flyby\\\\f*.jpg -ErrorAction SilentlyContinue).Count")
        try: fc=int(out.split()[-1])
        except Exception: fc=-1
        log(key,'frames',fc,'elapsed',int(time.time()-t0))
        if fc>=need: break
        if fc!=last and fc>=0: last=fc; stall_since=time.time()
        elif time.time()-stall_since>180 and fc>=0:
            log(key,'STALL',fc); break
    else:
        log(key,'TIMEOUT'); continue
    time.sleep(12)
    out=win(f"New-Item -ItemType Directory -Force D:\\\\workdir\\\\fullv7\\\\{key} | Out-Null; "
            f"Get-ChildItem D:\\\\workdir\\\\fullv7\\\\{key}\\\\f*.jpg -ErrorAction SilentlyContinue | Remove-Item -Force; "
            f"Move-Item D:\\\\workdir\\\\se_frames_flyby\\\\f*.jpg D:\\\\workdir\\\\fullv7\\\\{key} -Force; "
            f"(Get-ChildItem D:\\\\workdir\\\\fullv7\\\\{key}\\\\f*.jpg).Count")
    log(key,'moved',out[-200:])
    out=win(f"ffmpeg -y -v error -framerate 24 -start_number 192 -i D:\\\\workdir\\\\fullv7\\\\{key}\\\\f%07d.jpg "
            f"-frames:v {durF} -vf scale=3840:2160 -c:v h264_nvenc -preset medium -b:v 35M -maxrate 45M "
            f"-bufsize 90M -pix_fmt yuv420p -r 24 D:\\\\workdir\\\\fullv7\\\\{key}.mp4; "
            f"ffprobe -v error -show_entries format=duration -of csv=p=0 D:\\\\workdir\\\\fullv7\\\\{key}.mp4; "
            f"E:\\\\miniconda3\\\\python.exe D:\\\\workdir\\\\qc_v7.py {key} D:\\\\workdir\\\\fullv7\\\\{key} 192 {durF}; "
            f"(Get-Item D:\\\\workdir\\\\fullv7\\\\{key}.mp4).Length")
    log(key,'encode',out[-400:]); log('SEG_DONE',key)
log('DRIVE_DONE')
