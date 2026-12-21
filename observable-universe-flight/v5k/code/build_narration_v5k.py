#!/usr/bin/env python3
"""Assemble v5k narration (zh/en) + opening + subtitles + photo overlays.

v3 checklist (2026-12-21 planet-turn audit): seg16/20/24 rewritten as
transition sentences (new synthesis, original start kept where the
chain allows); planet photos moved earlier to full-disk subject
anchors (earth 20.2, mars 91.2, jupiter 156.7, saturn 220.3, uranus
280.1, neptune 349.2, pluto 414.7, both languages, original photo
durations kept, narration decoupled); Zhurong photo + narration added
(photo zh 101.2-108.7 / en 101.4-108.9, user sentence verbatim, chain
shifts and is absorbed by later gaps, no speedup); duplicate
sentences deleted (seg33 light-4.24yr, seg43 solar-system gas cloud,
seg31 north/south clause; audio cut at sentence silences, gap left
in place). Opening picture: photos_v4/18d_mom_z14_weic2603c_clean_
original.jpg (ESA/Webb weic2603c clean, same image both languages,
encoder slow push-in over the opening segment).

v2 (2026-12-21, user-approved revision of v5k v1):
- Opening narration (new text, replaces title_voice; old title offsets
  zh 17.25 / en 11.4167 retired) is produced separately:
  opening_v5k_{lang}.wav/.m4a, segment duration = voice duration + 1.0s
  fade-out tail, subtitles_opening_v5k_{lang}.ass (from 0), and
  opening_v5k_{lang}.json metadata. Flight timeline unchanged
  (flight start = 0, total flight 1316.160s); new film total =
  opening segment duration + 1316.160 (differs per language; the
  opening picture push-in adapts to each duration).
- segA is the short version (discovery story now in the opening);
  no MoM-z14 photo during segA.
- Tail A/B/64/C all at natural pace: v1 pause-cap trimming and
  uniform atempo are cancelled, original mp3 / seg65-clip durations
  are used as-is (atempo 1.0 everywhere in the tail).
- Placement: segA starts 0.4s after the Virgo photo overlay ends
  (zh 1110.300, en 1106.415). The B->64->C chain is placed as late
  as possible ending C_back at 1285.226 (0.4s before seg66, which
  stays in place); the spare released by short segA is split evenly
  into the A->B and B->64 gaps. Even so seg64 cannot return to its
  v5 position (zh 1187.209 / en 1193.001) nor C fit the 1226-1285
  window at natural pace: C alone is 69.687s (zh) / 69.630s (en)
  incl. the 0.4s front/back gap, so seg64 in place would end C at
  zh 1294.498 / en 1299.884, i.e. 9.272s / 14.658s past the seg66
  boundary. No segment was sped up to force it.
- Photo: mom_hold starts exactly when the narration mentions the
  photo ("左上角这张" / "The photo at upper left"): segC_front start
  + first-sentence silence end in segC_front.mp3 (silencedetect
  -40dB; zh +1.196s, en +1.439s), and holds to end of flight.
  final_film_start/end for every overlay = opening segment duration
  + timeline start/end (per language).
- seg4_new (Mars distance, moved later) and seg66 unchanged from v1/v5.
- loudnorm: flight track two-pass I=-16 TP=-1.5 LRA=11 linear (as v5);
  opening two-pass same targets, linear=false (short speech clip),
  padded to voice+1.0s. 48kHz stereo, aac 192k.
- Subtitles: Microsoft YaHei 34, MarginV 14, single line,
  zh <=24 full-width units, en <=42 chars (as v5).
"""
import json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_subtitles_v5 import split_text as split_zh, width as zh_width, fmt_t
from synth_v5k import ZH, EN, C_BACK, SPEEDS, ZH_VOICE, EN_VOICE

SR = 48000
TOTAL = 1316.16
GAP = 0.25
OPENING_FADE = 1.0
MARS_START = {"zh": 55.0, "en": 58.8}
# Virgo photo overlay end + 0.4 (zh overlay end 1109.9, en 1106.015)
A_START = {"zh": 1110.300, "en": 1106.415}
C_BACK_CUT = {"zh": 22.003, "en": 17.577}   # in narr_{lang}/seg65.mp3
SEG64_V5_START = {"zh": 1187.209, "en": 1193.001}
SEG66_START = 1285.626
C_END = SEG66_START - GAP                   # 1285.226
# Full-disk subject anchors (timeline s, both languages; frame audit
# goals/goal/files/v5k_photo_anchor_audit.jpg + planet turn audit)
PHOTO_ANCHORS = {"earth": 20.2, "mars": 91.2, "jupiter": 156.7,
                 "saturn": 220.3, "uranus": 280.1, "neptune": 349.2,
                 "pluto": 414.7}
ZHURONG_PHOTO = {"zh": (101.2, 108.7), "en": (101.4, 108.9)}
ZHURONG_FILE = "03c_mars_zhurong_lander_cnsa_2021.jpg"
ZHURONG_CAPTION = {
    "zh": "祝融号与着陆平台合影 · 天问一号 · CNSA · 2021",
    "en": "Zhurong with its landing platform · Tianwen-1 · CNSA · 2021"}
REPLACEMENTS = {16: "seg16_new", 20: "seg20_new", 24: "seg24_new"}
# Duplicate-sentence deletions: seg -> (new_text, clip_end or splice ranges)
DELETIONS = {
    "zh": {
        31: ("回头看，八大行星的轨道只占中间一小圈，因为两艘旅行者已经飞得太远了。旅行者2号距太阳约145个天文单位。",
             [(0.0, 8.67), (11.01, None)]),
        33: ("同样的距离，我们坐时速900公里的客机要飞约500万年。", 6.9),
        43: ("猎户座许多星云同属一片巨型分子云。", 4.8),
    },
    "en": {
        31: ("Looking back, the eight planets' orbits fill only a small circle in the middle, because the Voyagers have flown so far. Voyager 2 is about 145 astronomical units from the Sun.",
             [(0.0, 8.11), (10.16, None)]),
        33: ("A jet at 900 kilometers an hour would need about five million years for that distance.", 6.1),
        43: ("Many Orion nebulae belong to one giant molecular cloud.", 4.85),
    },
}


def probe_dur(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path]).strip())


def silences(path):
    p = subprocess.run(["ffmpeg", "-i", path, "-af",
                        "silencedetect=noise=-40dB:d=0.15",
                        "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
    return list(zip(starts, ends))


def mention_offset(lang):
    """Offset of '左上角这张' / 'The photo at upper left' in segC_front:
    end of the first sentence silence (after 我们到了。/ We are here.)."""
    src = os.path.join(HERE, f"narr_{lang}_v5k", "segC_front.mp3")
    s, e = silences(src)[0]
    assert 0.3 < s < 2.0 and e - s > 0.15, (lang, s, e)
    return round(e, 3)


def render_splice(lang, seg, src, ranges):
    """Cut a clause out of an mp3 at sentence silences; write wav."""
    parts, labels = [], []
    for i, (s, e) in enumerate(ranges):
        end = f":end={e}" if e is not None else ""
        parts.append(f"[0:a]atrim=start={s}{end},asetpts=PTS-STARTPTS[a{i}]")
        labels.append(f"[a{i}]")
    fc = ";".join(parts) + ";" + "".join(labels) + \
        f"concat=n={len(ranges)}:v=0:a=1[out]"
    out = os.path.join(HERE, f"narr_{lang}_v5k", f"seg{seg}_cut.wav")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", src,
                           "-filter_complex", fc, "-map", "[out]",
                           "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le",
                           out])
    return out, probe_dur(out)


def build_items(lang):
    sched = json.load(open(os.path.join(HERE, f"schedule_v5_final_{lang}.json")))
    texts = ZH if lang == "zh" else EN
    items, seg64 = [], None
    for it in sched:
        if it.get("seg") in (4, 62, 63, 65):
            continue
        it = dict(it)
        it["_orig_start"], it["_orig_end"] = it["start"], it["end"]
        if it.get("atempo",1.0)!=1.0:
            it["dur"]=round(it["dur"]*it["atempo"],6); it["atempo"]=1.0
            it["end"]=round(it["start"]+it["dur"],3)
        if it.get("seg") == 64:
            seg64 = it
        items.append(it)
    assert seg64 is not None and seg64["start"] == SEG64_V5_START[lang]

    def new_item(seg, part, text, audio, dur, clip_start=0.0, source=None):
        it = {"kind": "seg", "seg": seg, "part": part, "start": None,
              "end": None, "dur": round(dur, 6), "text": text,
              "audio": audio, "clip_start": clip_start, "clip_end": None,
              "atempo": 1.0}
        if source:
            it["source_audio"] = source
        return it

    # --- Mars distance segment (moved later, as v1)
    mars_src = os.path.join(HERE, f"narr_{lang}_v5k", "seg4_new.mp3")
    mars = new_item(4, "seg4_new", texts["seg4_new"][0], mars_src,
                    probe_dur(mars_src))
    mars["_orig_start"] = MARS_START[lang]
    mars["_orig_end"] = round(MARS_START[lang] + mars["dur"], 3)
    mars["start"] = MARS_START[lang]
    mars["end"] = round(mars["start"] + mars["dur"], 3)
    items.append(mars)

    # --- v3: seg16/20/24 transition rewrites (original start kept)
    for seg, key in REPLACEMENTS.items():
        it = next(x for x in items if x.get("seg") == seg)
        src = os.path.join(HERE, f"narr_{lang}_v5k", f"{key}.mp3")
        it["part"] = key
        it["text"] = texts[key][0]
        it["audio"] = src
        it["clip_start"], it["clip_end"], it["atempo"] = 0.0, None, 1.0
        it["dur"] = round(probe_dur(src), 6)
        it["end"] = round(it["start"] + it["dur"], 3)

    # --- v3: duplicate-sentence deletions (gap left in place)
    for seg, (text, cut) in DELETIONS[lang].items():
        it = next(x for x in items if x.get("seg") == seg)
        it["text"] = text
        if isinstance(cut, list):
            wav, d = render_splice(lang, seg, it["audio"], cut)
            it["source_audio"] = it["audio"]
            it["audio"] = wav
            it["clip_start"], it["clip_end"] = 0.0, None
            it["dur"] = round(d, 6)
        else:
            it["clip_end"] = cut
            it["dur"] = round(cut - it["clip_start"], 6)
        it["end"] = round(it["start"] + it["dur"], 3)

    # --- v3: Zhurong narration after the Perseverance photo sentence
    mars_it = next(x for x in items if x.get("key") == "mars")
    z_src = os.path.join(HERE, f"narr_{lang}_v5k", "zhurong.mp3")
    zhurong = {"kind": "photo", "key": "zhurong", "after": 5,
               "start": round(mars_it["end"] + GAP, 3), "end": None,
               "dur": round(probe_dur(z_src), 6), "text": texts["zhurong"][0],
               "audio": z_src, "clip_start": 0.0, "clip_end": None,
               "atempo": 1.0}
    zhurong["end"] = round(zhurong["start"] + zhurong["dur"], 3)
    items.append(zhurong)

    # --- Chain propagation: shifted items are absorbed by later gaps
    # (gap floor = min(original gap, 0.4)); nothing is sped up.
    base = sorted((x for x in items if x is not seg64),
                  key=lambda x: x["start"])
    # original gaps (inserted zhurong excluded from the original chain)
    orig_gap = {id(zhurong): GAP}
    prev_orig = None
    for it in base:
        if it is zhurong:
            continue
        if prev_orig is not None:
            orig_gap[id(it)] = it["_orig_start"] - prev_orig["_orig_end"]
        prev_orig = it
    shifts = {}
    prev = None
    for it in base:
        orig_start = it["start"]
        if prev is not None:
            floor = min(orig_gap.get(id(it), GAP), GAP)
            it["start"] = round(max(orig_start, prev["end"] + floor), 3)
        it["end"] = round(it["start"] + it["dur"], 3)
        shifts[id(it)] = round(it["start"] - orig_start, 3)
        prev = it
    for it in base:
        it.pop("_orig_start", None); it.pop("_orig_end", None)
    seg64.pop("_orig_start", None); seg64.pop("_orig_end", None)
    items = base + [seg64]
    chain_info = {
        "zhurong_start": zhurong["start"], "zhurong_end": zhurong["end"],
        "max_shift": max(shifts.values()),
        "seg16_shift": shifts[id(next(x for x in base if x.get("seg") == 16))],
        "seg20_shift": shifts[id(next(x for x in base if x.get("seg") == 20))],
        "seg24_shift": shifts[id(next(x for x in base if x.get("seg") == 24))],
        "virgo_shift": shifts[id(next(x for x in base
                                      if x.get("key") == "virgo"))],
    }
    resync = next((x for x in base if x["start"] > zhurong["start"]
                   and shifts[id(x)] == 0), None)
    chain_info["resync_at"] = (resync.get("seg", resync.get("key"))
                               if resync else None)
    chain_info["resync_start"] = resync["start"] if resync else None
    assert chain_info["virgo_shift"] == 0, (lang, chain_info)

    # --- Tail A/B/C at natural pace (original durations, atempo 1.0)
    tail = {}
    for part, seg in (("segA", 62), ("segB", 63), ("segC_front", 65)):
        src = os.path.join(HERE, f"narr_{lang}_v5k", f"{part}.mp3")
        tail[part] = new_item(seg, part, texts[part][0], src, probe_dur(src))
    back_src = os.path.join(HERE, f"narr_{lang}", "seg65.mp3")
    tail["segC_back"] = new_item(
        65, "segC_back", C_BACK[lang], back_src,
        probe_dur(back_src) - C_BACK_CUT[lang],
        clip_start=C_BACK_CUT[lang], source=back_src)
    tail["segC_back"]["source_clip_start"] = C_BACK_CUT[lang]

    # Place B->64->C as late as possible (C_back ends at C_END);
    # segA anchored after Virgo; spare split evenly into A->B, B->64.
    c_back_start = C_END - tail["segC_back"]["dur"]
    c_front_start = c_back_start - GAP - tail["segC_front"]["dur"]
    seg64_start = c_front_start - GAP - seg64["dur"]
    b_start_latest = seg64_start - GAP - tail["segB"]["dur"]
    a = tail["segA"]
    a["start"] = A_START[lang]
    a["end"] = round(a["start"] + a["dur"], 3)
    spare = (b_start_latest - GAP) - a["end"]
    assert spare >= 0, (lang, spare)
    gap_ab = GAP + spare / 2
    b = tail["segB"]
    b["start"] = round(a["end"] + gap_ab, 3)
    b["end"] = round(b["start"] + b["dur"], 3)
    gap_b64 = round(seg64_start - b["end"], 3)
    assert gap_b64 >= GAP - 0.001, (lang, gap_b64)
    seg64["v5_start"] = seg64["start"]
    seg64["start"] = round(seg64_start, 3)
    seg64["end"] = round(seg64_start + seg64["dur"], 3)
    for part, start in (("segC_front", c_front_start),
                        ("segC_back", c_back_start)):
        it = tail[part]
        it["start"] = round(start, 3)
        it["end"] = round(start + it["dur"], 3)
    assert abs(tail["segC_back"]["end"] - C_END) < 0.01
    items += list(tail.values())
    items.sort(key=lambda x: x["start"])
    for x, y in zip(items, items[1:]):
        assert y["start"] >= x["end"] - 0.001, (lang, x, y)
    assert items[-1]["end"] <= TOTAL, items[-1]

    c_span = tail["segC_front"]["dur"] + GAP + tail["segC_back"]["dur"]
    info = {
        "spare": round(spare, 3), "gap_a_b": round(gap_ab, 3),
        "gap_b_64": gap_b64,
        "seg64_shift_vs_v5": round(seg64["start"] - SEG64_V5_START[lang], 3),
        "c_span_incl_gap": round(c_span, 3),
        "c_end_if_seg64_in_v5_place": round(
            SEG64_V5_START[lang] + seg64["dur"] + GAP + c_span, 3),
        "mention_offset": mention_offset(lang),
    }
    info.update(chain_info)
    info["mention_start"] = round(tail["segC_front"]["start"]
                                  + info["mention_offset"], 3)
    return items, tail, seg64, info


def decode_piece(it):
    af = []
    if it["clip_start"] > 0 or it["clip_end"] is not None:
        end = f":end={it['clip_end']}" if it["clip_end"] is not None else ""
        af.append(f"atrim=start={it['clip_start']}{end},asetpts=PTS-STARTPTS")
    if it["atempo"] != 1.0:
        af.append(f"atempo={it['atempo']}")
    cmd = ["ffmpeg", "-v", "error", "-i", it["audio"]]
    if af:
        cmd += ["-af", ",".join(af)]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def loudnorm_measure(path, extra_af=None):
    af = "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json"
    if extra_af:
        af = extra_af + "," + af
    m = subprocess.run(["ffmpeg", "-i", path, "-af", af, "-f", "null", "-"],
                       capture_output=True, text=True)
    return json.loads(m.stderr[m.stderr.rindex("{"):m.stderr.rindex("}") + 1])


def assemble(lang, items):
    buf = np.zeros(int(TOTAL * SR), dtype=np.float64)
    for it in items:
        x = decode_piece(it)
        x = x[: int(round(it["dur"] * SR))]
        st = int(round(it["start"] * SR)); en = st + len(x)
        assert en <= len(buf), (lang, it)
        assert not np.any(buf[st:en] != 0), (lang, it["start"],
                                              it.get("seg", it.get("key")))
        buf[st:en] += x
    stereo = np.repeat(buf[:, None], 2, axis=1).astype(np.float32)
    raw_path = os.path.join(HERE, f"narration_v5k_{lang}_raw.wav")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le",
                          "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-c:a", "pcm_f32le", raw_path], stdin=subprocess.PIPE)
    p.communicate(stereo.tobytes()); assert p.returncode == 0
    meas = loudnorm_measure(raw_path)
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={meas['input_i']}:"
          f"measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
          f"measured_thresh={meas['input_thresh']}:"
          f"offset={meas['target_offset']}:linear=true")
    dst = os.path.join(HERE, f"narration_v5k_{lang}.wav")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", raw_path,
                           "-af", af, "-ar", str(SR), "-ac", "2",
                           "-c:a", "pcm_s16le", dst])
    m4a = os.path.join(HERE, f"narration_v5k_{lang}.m4a")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", dst,
                           "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                           "-ac", "2", m4a])
    print(lang, "flight loudnorm in I/TP", meas["input_i"], meas["input_tp"],
          "->", m4a)
    return meas


def build_opening(lang):
    texts = ZH if lang == "zh" else EN
    src = os.path.join(HERE, f"narr_{lang}_v5k", "opening.mp3")
    voice_dur = probe_dur(src)
    seg_dur = round(voice_dur + OPENING_FADE, 3)
    meas = loudnorm_measure(src)
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={meas['input_i']}:"
          f"measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
          f"measured_thresh={meas['input_thresh']}:"
          f"offset={meas['target_offset']}:linear=false,"
          f"aresample={SR},asetpts=PTS-STARTPTS,apad=whole_dur={seg_dur},"
          f"asetpts=PTS-STARTPTS")
    wav = os.path.join(HERE, f"opening_v5k_{lang}.wav")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", src,
                           "-af", af, "-ar", str(SR), "-ac", "2",
                           "-c:a", "pcm_s16le", wav])
    m4a = os.path.join(HERE, f"opening_v5k_{lang}.m4a")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", wav,
                           "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                           "-ac", "2", m4a])
    item = {"start": 0.0, "dur": round(voice_dur, 6),
            "end": round(voice_dur, 3), "text": texts["opening"][0]}
    cues = subtitles(lang, [item],
                     os.path.join(HERE, f"subtitles_opening_v5k_{lang}.ass"),
                     f"opening {lang}")
    meta = {
        "lang": lang, "version": "v5k v2 opening (replaces title_voice)",
        "text": texts["opening"][0],
        "voice": ZH_VOICE if lang == "zh" else EN_VOICE,
        "speed": SPEEDS[(lang, "opening")],
        "source_mp3": src,
        "voice_dur": round(voice_dur, 3),
        "fade_out_tail": OPENING_FADE,
        "segment_dur": seg_dur,
        "flight_dur": TOTAL,
        "total_dur": round(seg_dur + TOTAL, 3),
        "audio_wav": wav, "audio_m4a": m4a,
        "subtitles": os.path.join(HERE, f"subtitles_opening_v5k_{lang}.ass"),
        "subtitle_cues": len(cues),
        "note": "Opening picture push-in adapts to segment_dur per language; "
                "flight timeline starts at 0 after this segment.",
    }
    json.dump(meta, open(os.path.join(HERE, f"opening_v5k_{lang}.json"), "w"),
              ensure_ascii=False, indent=1)
    print(lang, "opening voice", round(voice_dur, 3), "segment", seg_dur,
          "total", meta["total_dur"], "loudnorm in I/TP",
          meas["input_i"], meas["input_tp"])
    return meta


# ---------- subtitles (same logic as build_narration_v5.py) ----------
def split_en(text, maxc=42):
    words = text.split()
    if len(text) <= maxc:
        return [text]
    n = len(words)
    INF = float("inf")
    dp = [(INF, -1)] * (n + 1); dp[0] = (0.0, -1)
    for i in range(1, n + 1):
        for j in range(i):
            if dp[j][0] == INF:
                continue
            chunk = " ".join(words[j:i])
            if len(chunk) > maxc:
                continue
            cost = dp[j][0] + (maxc - len(chunk)) ** 2
            if len(chunk) < 16 and i < n:
                cost += 300.0
            if i < n:
                if words[i - 1][-1] in ".!?;:,":
                    cost -= 200.0
                elif words[i - 1].lower() in ("the", "a", "an", "of", "to",
                                              "in", "and", "or"):
                    cost += 150.0
            if cost < dp[i][0]:
                dp[i] = (cost, j)
    out, i = [], n
    while i > 0:
        j = dp[i][1]; out.append(" ".join(words[j:i])); i = j
    return out[::-1]


HEADER = """[Script Info]
Title: universe flight v5k subtitles {title} (single line, bottommost)
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,2,150,150,14,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def subtitles(lang, items, path, title):
    cues = []
    for idx, it in enumerate(items):
        chunks = split_zh(it["text"]) if lang == "zh" else split_en(it["text"])
        weights = [max(zh_width(c), 1.0) if lang == "zh" else max(len(c), 1)
                   for c in chunks]
        total_w = sum(weights)
        span = it["dur"]
        if span < 1.2 * len(chunks) and idx + 1 < len(items):
            span = min(1.2 * len(chunks),
                       items[idx + 1]["start"] - 0.2 - it["start"])
            span = max(span, it["dur"])
        durs = [span * w / total_w for w in weights]
        for _ in range(20):
            short = [i for i, d in enumerate(durs) if d < 1.2]
            if not short or len(durs) == 1:
                break
            i = short[0]
            donor = max(range(len(durs)), key=lambda k: durs[k])
            if durs[donor] <= 1.2:
                break
            take = min(1.2 - durs[i], durs[donor] - 1.2)
            durs[i] += take; durs[donor] -= take
        t = it["start"]
        for c, d in zip(chunks, durs):
            cues.append((t, t + d, c)); t += d
    cues.sort()
    lines = [f"Dialogue: 0,{fmt_t(s)},{fmt_t(e)},Default,,0,0,0,,{c}"
             for s, e, c in cues]
    open(path, "w", encoding="utf-8").write(
        HEADER.format(title=title) + "\n".join(lines) + "\n")
    mx = max(zh_width(c) if lang == "zh" else len(c) for _, _, c in cues)
    print(lang, os.path.basename(path), "cues", len(cues), "max_line",
          round(mx, 2), "min_dur", round(min(e - s for s, e, _ in cues), 3),
          "under_1.2s", sum(1 for s, e, _ in cues if e - s < 1.2))
    return cues


def photo_overlays(lang, tail, mention_start, opening_seg_dur, items):
    src = json.load(open(os.path.join(HERE, f"photo_overlays_v5_{lang}.json")))
    narr = {}
    for it in items:
        if it.get("key"):
            narr[it["key"]] = (it["start"], it["end"])
    for seg, key in ((50, "pillars"), (58, "sgra")):
        it = next(x for x in items if x.get("seg") == seg)
        narr[key] = (it["start"], it["end"])
    out = []
    for e in src:
        if e["key"] == "mom":
            continue  # early display removed; no photo during segA
        e = dict(e)
        if e["key"] in PHOTO_ANCHORS:
            dur = round(e["end"] - e["start"], 3)
            e["start"] = PHOTO_ANCHORS[e["key"]]
            e["end"] = round(e["start"] + dur, 3)
        if e["key"] == "mom_hold":
            e["start"] = mention_start
            e["end"] = TOTAL
            e["narration_start"] = tail["segC_front"]["start"]
            e["narration_end"] = tail["segC_back"]["end"]
            e["subject_window"] = [mention_start, TOTAL]
        elif e["key"] in narr:
            e["narration_start"], e["narration_end"] = narr[e["key"]]
        elif e["key"] in ("pillars_hubble", "pillars_webb"):
            e["narration_start"], e["narration_end"] = narr["pillars"]
        e["final_film_start"] = round(opening_seg_dur + e["start"], 3)
        e["final_film_end"] = round(opening_seg_dur + e["end"], 3)
        out.append(e)
        if e["key"] == "mars":
            zs, ze = ZHURONG_PHOTO[lang]
            z = {"key": "zhurong", "file": ZHURONG_FILE,
                 "caption": ZHURONG_CAPTION[lang], "start": zs, "end": ze,
                 "narration_start": narr["zhurong"][0],
                 "narration_end": narr["zhurong"][1],
                 "subject_window": [zs, ze],
                 "final_film_start": round(opening_seg_dur + zs, 3),
                 "final_film_end": round(opening_seg_dur + ze, 3)}
            out.append(z)
    path = os.path.join(HERE, f"photo_overlays_v5k_{lang}.json")
    json.dump(out, open(path, "w"), ensure_ascii=False, indent=1)
    print(lang, "photo overlays", len(out), "mom_hold start", mention_start,
          "->", path)
    return out


if __name__ == "__main__":
    for lang in ("zh", "en"):
        items, tail, seg64, info = build_items(lang)
        json.dump(items, open(os.path.join(
            HERE, f"schedule_v5k_final_{lang}.json"), "w"),
            ensure_ascii=False, indent=1)
        print(lang, "items", len(items), "first", items[0]["start"],
              "last_end", items[-1]["end"], "info", info)
        for it in items:
            if it.get("part") or it.get("seg") in (64, 66):
                print("  ", it.get("part", f"seg{it['seg']}"), it["start"],
                      it["end"], "dur", round(it["dur"], 3),
                      "atempo", it["atempo"])
        assemble(lang, items)
        subtitles(lang, items,
                  os.path.join(HERE, f"subtitles_v5k_{lang}_win.ass"), lang)
        opening = build_opening(lang)
        photo_overlays(lang, tail, info["mention_start"],
                       opening["segment_dur"], items)
