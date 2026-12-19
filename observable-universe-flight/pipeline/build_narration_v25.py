#!/usr/bin/env python3
"""Assemble narration_v25.wav from narr25_parts/segNN.mp3 (speed 88;
segs 06,11,18,39,47 re-synthesized at 95/94/94/97/97 to fit windows)
and generate subtitles_v25.ass/.srt from narration_v25.json."""
import json, subprocess, re, os
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TOTAL = 1172.0
data = json.load(open(f"{BASE}/narration_v25.json", encoding="utf-8"))
assert len(data) == 67 and data[0]["start_s"] == 0 and data[-1]["end_s"] == 1172

# ---- assemble raw track -------------------------------------------------
buf = np.zeros(int(TOTAL * SR), dtype=np.float32)
report = []
for i, s in enumerate(data):
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", f"{BASE}/narr25_parts/seg{i:02d}.mp3",
         "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    x = np.frombuffer(raw, dtype=np.float32).copy()
    start = int(round(s["start_s"] * SR))
    end = start + len(x)
    win_end = int(round(s["end_s"] * SR))
    assert end <= win_end, f"seg{i} overruns window by {(end-win_end)/SR:.2f}s"
    assert np.all(buf[start:end] == 0), f"seg{i} overlaps previous"
    buf[start:end] = x
    report.append((i, s["start_s"], s["end_s"], len(x) / SR,
                   (win_end - end) / SR, float(np.max(np.abs(x))) if len(x) else 0))
    print(f"seg{i:02d} {s['start_s']:4}-{s['end_s']:4} dur={len(x)/SR:6.2f} "
          f"slack={(win_end-end)/SR:+.2f} peak={report[-1][5]:.3f}")
print(f"raw peak={np.max(np.abs(buf)):.4f} "
      f"({20*np.log10(np.max(np.abs(buf))):.2f} dBFS)  "
      f"min slack={min(r[4] for r in report):.2f}s")
stereo = np.repeat(buf[:, None], 2, axis=1)
with open(f"{BASE}/narration_v25_raw.wav", "wb") as f:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le",
                          "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-c:a", "pcm_f32le", f"{BASE}/narration_v25_raw.wav"],
                         stdin=subprocess.PIPE)
    p.communicate(stereo.astype(np.float32).tobytes())
assert p.returncode == 0
json.dump([{"seg": r[0], "start_s": r[1], "end_s": r[2],
            "dur_s": round(r[3], 3), "slack_s": round(r[4], 3)}
           for r in report],
          open(f"{BASE}/narr25_parts/durations.json", "w"), indent=1)

# ---- subtitle cue splitting ---------------------------------------------
PUNCT_END = "。；！？"
def split_sentences(t):
    return [x for x in re.findall(r"[^。；！？]+[。；！？]?", t) if x]

def hard_split(t, limit=34):
    """Split an over-long clause near limit, not inside a number."""
    out = []
    while len(t) > limit:
        cut = limit
        while cut > limit - 8 and (t[cut-1].isdigit() or t[cut].isdigit()
                                   or t[cut] in ".,%*"):
            cut -= 1
        out.append(t[:cut]); t = t[cut:]
    if t: out.append(t)
    return out

def vlen(t):
    """Visual width in CJK-char units (digits/ASCII are ~half width)."""
    return sum(0.55 if ord(c) < 128 else 1.0 for c in t)

def cues_for(text, max_chars=35):
    cues = []
    for sent in split_sentences(text):
        if vlen(sent) <= max_chars:
            cues.append(sent); continue
        clauses = re.findall(r"[^，、：]+[，、：]?", sent)
        cur = ""
        for cl in clauses:
            for piece in hard_split(cl, max_chars):
                if cur and vlen(cur) + vlen(piece) > max_chars:
                    cues.append(cur); cur = piece
                else:
                    cur += piece
        if cur: cues.append(cur)
    # merge a tiny trailing cue into previous if it still fits in 2x18
    merged = []
    for c in cues:
        if merged and len(c) <= 6 and vlen(merged[-1]) + vlen(c) <= 36:
            merged[-1] += c
        else:
            merged.append(c)
    return merged

def wrap2(text, limit=18):
    if vlen(text) <= limit:
        return [text]
    best, best_score = None, 1e9
    for cut in range(4, len(text) - 3):
        if text[cut] in "，。；：、！？%）":
            continue  # never start a line with punctuation
        w1, w2 = vlen(text[:cut]), vlen(text[cut:])
        if w1 > limit or w2 > limit:
            continue
        score = abs(w1 - w2)
        if text[cut-1] in "，。；：、":
            score -= 8  # strongly prefer breaking after punctuation
        if text[cut-1].isdigit() and text[cut].isdigit():
            score += 50
        if text[cut-1] in "约第每":
            score += 6
        if text[cut:cut+2] in ("公里", "光年", "天文", "单位") or text[cut] in "年一度倍颗个":
            score += 6  # don't strand a unit at line start
        for w in ("熟悉", "伽利略", "猎户座", "极亮", "星风", "后面", "尺度",
                  "文字", "恒星", "星系", "银河", "太阳", "距离", "地球",
                  "火星", "木星", "土星", "海王", "天王", "冥王", "旅行者",
                  "星云", "星团", "宇宙", "光年", "公里", "大气", "海洋"):
            i = text.find(w)
            while i != -1:
                if i < cut < i + len(w):
                    score += 5  # don't split a common word
                i = text.find(w, i + 1)
        if score < best_score:
            best, best_score = cut, score
    assert best is not None, text
    lines = [text[:best], text[best:]]
    assert all(vlen(l) <= limit for l in lines), (text, lines)
    return lines

all_cues = []  # (start, end, [lines])
for i, s in enumerate(data):
    speech_dur = report[i][3]
    cues = cues_for(s["text_sub"])
    weights = [len(c) + (2 if c[-1] in PUNCT_END else 0) for c in cues]
    t = float(s["start_s"])
    for j, c in enumerate(cues):
        dur = speech_dur * weights[j] / sum(weights)
        end = t + dur
        if j == len(cues) - 1:  # small hold into the silence gap
            end = min(float(s["end_s"]) - 0.05, s["start_s"] + speech_dur + 0.3)
        all_cues.append((t, end, wrap2(c)))
        t = end
print(f"subtitle cues: {len(all_cues)}  "
      f"max line chars={max(len(l) for _,_,ls in all_cues for l in ls)}  "
      f"max line visual={max(vlen(l) for _,_,ls in all_cues for l in ls):.1f}  "
      f"max lines={max(len(ls) for _,_,ls in all_cues)}")

def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); sec = t % 60
    return f"{h}:{m:02d}:{sec:05.2f}"
def srt_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); sec = t % 60
    return f"{h:02d}:{m:02d}:{int(sec):02d},{int(round((sec-int(sec))*1000)):03d}"

ass = """[Script Info]
Title: 从地球飞向可观测宇宙边缘 - narration v25 subtitles
ScriptType: v4.00+
; Authored at PlayRes 1280x720. Renderers (libass/ffmpeg) scale font,
; outline, shadow and margins proportionally to the video size:
; at 3840x2160 everything is exactly 3x (font 38->114, MarginV 150->450),
; so the same file is correct for both 720p and 4K, no edit needed.
; HUD centre block (T+/status/distances) top edge is at y=588/720;
; MarginV=150 puts the subtitle bottom at y=570/720, clear above it.
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK SC,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,2,90,90,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for st, en, lines in all_cues:
    ass += (f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Default,,0,0,0,,"
            + r"\N".join(lines) + "\n")
open(f"{BASE}/subtitles_v25.ass", "w", encoding="utf-8").write(ass)

srt = ""
for n, (st, en, lines) in enumerate(all_cues, 1):
    srt += f"{n}\n{srt_time(st)} --> {srt_time(en)}\n" + "\n".join(lines) + "\n\n"
open(f"{BASE}/subtitles_v25.srt", "w", encoding="utf-8").write(srt)
print("wrote narration_v25_raw.wav, subtitles_v25.ass/.srt")
