import subprocess, time, sys
SSH = ['ssh','-o','ProxyCommand=none','-o','IdentitiesOnly=yes','-i','<SSH_KEY>','-o','StrictHostKeyChecking=accept-new','-p','2222','root@<HOST>']
def win(cmd, timeout=120):
    r = subprocess.run(SSH + [f'ssh <USER>@<HOST> "{cmd}"'],
                       capture_output=True, text=True, errors='replace', timeout=timeout)
    return r.stdout.strip()
script = sys.argv[1]; need = sys.argv[2]
warm = sys.argv[3] if len(sys.argv) > 3 else '75'
task = 'MuseCalibFast' if warm != '75' else 'MuseEllV9'
print(win(r'del /q <WORKDIR>\se_frames_flyby\f*.jpg 2>nul & echo cleared'), flush=True)
print(win(rf'echo record:{script}:{need}:600:{warm}> <WORKDIR>\ell_v9_mode.txt & type <WORKDIR>\ell_v9_mode.txt'), flush=True)
print(win(rf'schtasks /run /tn {task}'), flush=True)
base = win(r'powershell -NoProfile -Command \"(Get-Content <WORKDIR>\ell_v9_log.txt).Count\"')
try:
    base = int(base.split()[-1])
except Exception:
    base = 0
t0 = time.time()
while time.time() - t0 < 700:
    time.sleep(15)
    out = win(rf'powershell -NoProfile -Command \"Get-Content <WORKDIR>\ell_v9_log.txt | Select-Object -Skip {base} | Select-Object -Last 3\"')
    print(round(time.time()-t0), out.replace('\n',' | '), flush=True)
    if 'RECORDDONE' in out:
        break
print('DONE', script)
