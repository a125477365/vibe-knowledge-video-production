import ctypes, time, subprocess, os, glob
# Desktop-session driver: trigger .se script in running SpaceEngine, toggle
# in-engine frame capture Ctrl+F9, wait for frames. ctypes only: pyautogui
# hangs in this desktop session (2026-12-15 jupiter stall, CPU 0).
u = ctypes.windll.user32
# DPI awareness MUST be set (pyautogui did this implicitly): without it,
# SetWindowPos(3840,2160) is logical units at 300% scaling -> SE renders
# 11520x6480, capture 3x too big and 3x slower (2026-12-15 earth stall).
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor aware
except Exception:
    u.SetProcessDPIAware()
log = open(r'<WORKDIR>\ell_v9_log.txt', 'a', encoding='utf-8')
def L(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); log.write(s + '\n'); log.flush()
def wins():
    out = []
    def cb(h, l):
        if u.IsWindowVisible(h):
            n = u.GetWindowTextLengthW(h); b = ctypes.create_unicode_buffer(n+1)
            u.GetWindowTextW(h, b, n+1)
            if b.value.strip(): out.append((h, b.value))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0)
    return out
def se_win():
    tg = [h for h, t in wins() if t.startswith('SpaceEngine')]
    return tg[0] if tg else None
def borderless(tg):
    style = u.GetWindowLongW(tg, -16)
    u.SetWindowLongW(tg, -16, style & ~(0x00C00000|0x00040000|0x00080000|0x00020000|0x00010000))
    u.ShowWindow(tg, 9); u.SetWindowPos(tg, 0, 0, 0, 3800, 2100, 0x0020|0x0040); time.sleep(1)
    u.SetWindowPos(tg, 0, 0, 0, 3840, 2160, 0x0020|0x0040); u.SetForegroundWindow(tg); time.sleep(2)
    L('winrect done')
def click(x, y):
    u.SetCursorPos(x, y); time.sleep(0.3)
    u.mouse_event(0x0002, 0, 0, 0, 0); time.sleep(0.15)  # LEFTDOWN
    u.mouse_event(0x0004, 0, 0, 0, 0); time.sleep(0.3)   # LEFTUP
def hotkey(*vks):
    for vk in vks:
        u.keybd_event(vk, 0, 0, 0); time.sleep(0.2)
    for vk in reversed(vks):
        u.keybd_event(vk, 0, 0x0002, 0); time.sleep(0.2)
VK_CTRL, VK_F9, VK_GRAVE = 0x11, 0x78, 0xC0
EXE = r'<STEAM_LIBRARY>\steamapps\common\SpaceEngine\system\SpaceEngine.exe'
SDIR = r'<STEAM_LIBRARY>\steamapps\common\SpaceEngine\addons\museflight\scripts'
FRAMES = r'<WORKDIR>\se_frames_flyby'
mode = open(r'<WORKDIR>\ell_v9_mode.txt').read().strip()
L('MODE', mode, time.strftime('%H:%M:%S'))
for h, t in wins():
    if 'cmd.exe' in t or 'python.exe' in t: u.ShowWindow(h, 0)
time.sleep(1)
# record:<script>:<need_frames>:<timeout_s>
parts = mode.split(':'); _, script, need, timeout_s = parts[:4]; need = int(need); timeout_s = float(timeout_s); warm = float(parts[4]) if len(parts)>4 else 75
def minimize_others():
    for h, t in wins():
        if not t.startswith('SpaceEngine') and t not in ('Program Manager',) and 'Overlay' not in t and 'Cua.' not in t:
            u.ShowWindow(h, 6)
    time.sleep(1)
tg = se_win(); L('se', tg)
minimize_others()
if tg: borderless(tg)
L('foreground', u.GetForegroundWindow(), 'se', tg)
click(1920, 1000); time.sleep(1)
subprocess.Popen([EXE, os.path.join(SDIR, script)])
L('warmup trigger', script)
time.sleep(warm)
tg = se_win(); minimize_others()
if tg:
    u.ShowWindow(tg, 9); u.SetWindowPos(tg, -1, 0, 0, 3840, 2160, 0x0040)
    u.SetForegroundWindow(tg); u.BringWindowToTop(tg); time.sleep(1)
L('foreground2', u.GetForegroundWindow(), 'se', tg)
click(1920, 1000); time.sleep(1)
L('foreground3', u.GetForegroundWindow(), 'se', tg)
subprocess.Popen([EXE, os.path.join(SDIR, script)])
L('script triggered', script)
time.sleep(0.4)
hotkey(VK_CTRL, VK_F9); L('rec started need', need)
t0 = time.time(); last = -1; stall = 0; reached = False
while time.time() - t0 < timeout_s:
    time.sleep(3)
    n = len(glob.glob(os.path.join(FRAMES, 'f*.jpg')))
    if n >= need:
        L('frames reached', n, 'elapsed', round(time.time()-t0)); reached = True; break
    if n == last:
        stall += 1
        if stall >= 20:
            L('STALL frames', n); break
    else:
        stall = 0; last = n
else:
    L('TIMEOUT frames', last)
hotkey(VK_CTRL, VK_F9); time.sleep(3); L('rec stopped reached', reached)
# verify frames stopped growing; if not, toggle once more
n1 = len(glob.glob(os.path.join(FRAMES, 'f*.jpg'))); time.sleep(4)
n2 = len(glob.glob(os.path.join(FRAMES, 'f*.jpg')))
if n2 > n1:
    L('still recording', n1, n2, 'toggle again')
    tg = se_win()
    if tg: u.SetForegroundWindow(tg); time.sleep(1)
    hotkey(VK_CTRL, VK_F9); time.sleep(3)
    n3 = len(glob.glob(os.path.join(FRAMES, 'f*.jpg')))
    L('after second toggle', n3)
L('RECORDDONE')
log.close()

