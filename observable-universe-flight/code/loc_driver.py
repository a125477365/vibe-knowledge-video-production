import ctypes, time
u = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    u.SetProcessDPIAware()
wins = []
def cb(h, l):
    if u.IsWindowVisible(h):
        n = u.GetWindowTextLengthW(h); b = ctypes.create_unicode_buffer(n+1)
        u.GetWindowTextW(h, b, n+1)
        if b.value.startswith('SpaceEngine'): wins.append(h)
    return True
u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0)
if wins:
    u.SetForegroundWindow(wins[0]); time.sleep(1)
mode = open(r'<WORKDIR>\loc_mode.txt').read().strip()
for tok in mode.split(','):
    if tok.startswith('click:') or tok.startswith('rclick:') or tok.startswith('move:'):
        kind, xy = tok.split(':', 1); x, y = map(int, xy.split('x'))
        u.SetCursorPos(x, y); time.sleep(0.4)
        if kind != 'move':
            dn, up = (2, 4) if kind == 'click' else (8, 16)
            u.mouse_event(dn, 0, 0, 0, 0); time.sleep(0.15); u.mouse_event(up, 0, 0, 0, 0)
    elif tok.startswith('key:'):
        vk = int(tok[4:], 16); u.keybd_event(vk, 0, 0, 0); time.sleep(0.2); u.keybd_event(vk, 0, 2, 0)
    elif tok.startswith('ctrl:'):
        vk = int(tok[5:], 16)
        u.keybd_event(0x11, 0, 0, 0); time.sleep(0.15)
        u.keybd_event(vk, 0, 0, 0); time.sleep(0.15); u.keybd_event(vk, 0, 2, 0); time.sleep(0.15)
        u.keybd_event(0x11, 0, 2, 0)
    elif tok.startswith('type:'):
        for ch in tok[5:]:
            vk = u.VkKeyScanW(ord(ch)) & 0xff
            u.keybd_event(vk, 0, 0, 0); time.sleep(0.05); u.keybd_event(vk, 0, 2, 0); time.sleep(0.05)
    elif tok.startswith('wait:'):
        time.sleep(float(tok[5:]))
    time.sleep(0.5)
time.sleep(1)
from PIL import ImageGrab
im = ImageGrab.grab(); im.thumbnail((1280, 1280)); im.save(r'<WORKDIR>\desk_shot.jpg', quality=82)
open(r'<WORKDIR>\desk_shot_done.txt', 'w').write(time.strftime('%H:%M:%S') + ' ' + mode)
