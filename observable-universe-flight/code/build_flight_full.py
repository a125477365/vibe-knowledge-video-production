# -*- coding: utf-8 -*-
"""宇宙飞行全片：旁白稿 md + MAI_03 速度95逐句合成 + narration_full.wav
+ segment_timings.json + subtitles.ass + 小地图面板PNG + minimap_points.json
用法: python3 build_flight_full.py [--check]  (--check 只报字数不合成)"""
import json, os, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "script")
NARR = os.path.join(ROOT, "narration", "flight_full")
ASSETS = os.path.join(ROOT, "assets")
SR = 24000
HEAD, GAP_SENT, GAP_SEG, TAIL = 0.5, 0.35, 0.9, 1.5

# (id, 段名, 设计时间, 设计秒数, [句子...]) 数字一律中文读法
SEGMENTS = [
 # 第一级震撼：地球不断远离
 ("earth_depart", "地球起飞", "0:00–0:12", 12, [
   "你知道宇宙有多大吗？我们从地球出发，飞向可观测宇宙的边缘，中途不停靠任何天体。",
   "这是不断加速的虚拟镜头，真实飞船远远达不到这个速度。",
   "脚下直径一万二千七百五十六公里的蓝色星球，是我们唯一的家园。"]),
 ("earth_moon", "地球到月球", "0:12–0:30", 18, [
   "前方长大的是月球，它离地球三十八万四千四百公里，光走完这段路只要一点二八秒。",
   "可就是这段路，人类用飞船飞了三天。",
   "回头看，地球已经缩成一个蓝点，家园远离的感觉，从这里开始。"]),
 ("moon_flyby", "掠过月球", "0:30–0:42", 12, [
   "月球直径三千四百七十五公里，只有地球的四分之一。",
   "我们不降落，从它身旁掠过，把它和地球一起甩在身后。"]),
 ("moon_mars", "月球到火星", "0:42–1:10", 28, [
   "下一站是火星。地火距离随两颗行星的轨道不断变化，最近时也有五千五百万公里左右，光要走三分钟上下。",
   "这段路是地月距离的一百四十多倍，刚才十几秒飞完的路程，现在要飞几十秒。",
   "注意周围，几乎什么都没有，太阳系的空旷，从这里开始显形。"]),
 ("mars_belt", "掠过火星到小行星带", "1:10–1:35", 25, [
   "火星直径六千七百九十二公里，约是地球的一半，是一颗寒冷的红色行星。",
   "掠过它，前方是小行星带。真实的小行星带远没有电影里那么密，岩石彼此相距很远。",
   "这里全部岩石加起来，质量还不到月球的百分之四。"]),
 # 第二级震撼：太阳系宏大
 ("jupiter", "木星", "1:35–2:00", 25, [
   "木星直径约十四万三千公里，体积能装下一千三百个地球。",
   "它身上的大红斑，是一场至少持续了一百多年的巨大风暴，比整个地球还要宽。",
   "它离太阳五点二个天文单位，阳光到这里要走四十三分钟。",
   "从它身旁掠过，我们的速度再升一档。"]),
 ("saturn", "土星", "2:00–2:25", 25, [
   "土星直径约十二万公里，离太阳九点六个天文单位。",
   "它的光环由无数冰粒和碎石组成，宽达几十万公里，厚度却只有几十米量级，薄得像一张纸。",
   "阳光到这里要走一个多小时。我们贴着光环掠过，继续向外。"]),
 ("uranus", "天王星", "2:25–2:45", 20, [
   "天王星是一颗冰巨星，离太阳十九点二个天文单位。",
   "它的自转轴倾斜了九十八度，几乎是躺着绕太阳滚动。",
   "阳光到这里要走两个多小时，它冷到零下二百多度。",
   "行星之间的距离，正在成倍拉大。"]),
 ("neptune", "海王星", "2:45–3:05", 20, [
   "海王星，离太阳三十个天文单位，是最后一颗行星。",
   "它有太阳系最强的风，时速超过两千公里。",
   "阳光到这里，要走四个多小时。",
   "但行星结束，不等于太阳系结束，前面还有更远的疆域。"]),
 ("kuiper_heliopause", "柯伊伯带到日球层顶", "3:05–3:25", 20, [
   "这一带是柯伊伯带，冥王星就住在这里，从我们身旁一闪而过。",
   "前方约一百二十个天文单位处是日球层顶，太阳风到这里为止。",
   "旅行者一号飞了三十五年才穿过它，我们几秒就掠了过去。"]),
 ("oort_lookback", "奥尔特云回眸太阳系", "3:25–3:40", 15, [
   "再往外是奥尔特云，理论预测的彗星仓库，边缘约一点六光年，至今从未被直接拍到。",
   "回头看，整个太阳系已经缩成一个小光点。"]),
 # 第三级震撼：银河系宏大
 ("proxima", "比邻星", "3:40–4:05", 25, [
   "从这里起，距离要用光年来算。比邻星是离太阳最近的恒星，四点二四光年，连光也要飞四年多。",
   "如果把地日距离缩成一米，它就在二百六十八公里之外。",
   "恒星之间，就是这么空。右下角小地图上，红点刚刚离开太阳的位置。"]),
 ("orion_nebula", "猎户座大星云", "4:05–4:35", 30, [
   "我们先向猎户座方向飞。猎户座大星云离地球约一千三百四十四光年，宽约二十四光年，比整个奥尔特云还宽好几倍。",
   "它是离我们最近的恒星诞生地，晴朗的夜晚，肉眼在猎户座腰带下方就能看到那团微光。",
   "我们穿过它发光的边缘，恒星正在气体里点火。",
   "小地图上，我们位于猎户旋臂。"]),
 ("horsehead", "马头星云", "4:35–5:00", 25, [
   "马头星云离地球约一千五百光年，高约三光年多。",
   "它本身不发光，是一团冷气体和尘埃，挡住背景的亮光，留下马头形状的剪影。",
   "它和猎户座大星云同属一片恒星诞生区，同一片云气，一边发光，一边遮光。"]),
 ("lagoon", "礁湖星云", "5:00–5:30", 30, [
   "现在转向银河系中心。礁湖星云在人马座方向，离地球约四千一百光年，长约一百一十光年。",
   "它发出的光出发时，地球上的人类文明才刚刚起步。",
   "年轻的星团藏在里面，把周围气体照得发红。",
   "看小地图，红点正在向银心移动。"]),
 ("eagle_pillars", "鹰状星云创生之柱", "5:30–6:00", 30, [
   "鹰状星云离地球约五千七百光年，里面的创生之柱高约五光年。",
   "这些气体柱里，新的恒星正在诞生，一九九五年哈勃望远镜拍下的名照，拍的就是它。",
   "柱子被恒星的辐射一点点侵蚀，恒星就从侵蚀中诞生。",
   "我们贴着柱体掠过，继续向银心深入。"]),
 ("omega_centauri", "半人马座欧米伽星团", "6:00–6:20", 20, [
   "半人马座欧米伽星团离地球约一万五千八百光年，约一千万颗恒星挤在一百五十光年的范围里。",
   "它不在盘面上，而在银晕中绕着银心运转。",
   "它可能是被银河系吞掉的一座矮星系的残骸。"]),
 ("galactic_center", "银心回眸银河系", "6:20–6:50", 30, [
   "银河系中心藏着人马座A星，一个四百多万倍太阳质量的黑洞，二零二二年人类第一次拍到它的影像。",
   "太阳离银心二万六千光年，绕一圈要二亿三千万年。",
   "冲出盘面回头看，银河系直径十万光年，有上千亿颗恒星。这是观测数据重建的结构，不是外部实拍，而我们，就住在一条旋臂的边上。"]),
 # 第四级震撼：宇宙宏大
 ("lmc", "大麦哲伦星系", "6:50–7:15", 25, [
   "离开银河系，第一站是大麦哲伦星系，离地球约十六万光年，宽约一万四千光年。",
   "它是银河系的伴星系，我们看到的是它十六万年前的样子。",
   "回头看，银河系已经变成黑暗中的一座孤岛。"]),
 ("smc", "小麦哲伦星系", "7:15–7:30", 15, [
   "小麦哲伦星系离地球约二十万光年，宽约七千光年，是另一座伴星系。",
   "两座伴星系，都被银河系的引力牵着。"]),
 ("andromeda", "仙女座星系", "7:30–8:00", 30, [
   "仙女座星系离地球二百五十万光年，直径约二十二万光年，比银河系更宽。",
   "我们现在看到的，是它二百五十万年前的样子。",
   "它正以每秒一百一十公里朝银河系靠近，约四十五亿年后，两座星系将迎面相撞。"]),
 ("triangulum", "三角座星系", "8:00–8:20", 20, [
   "三角座星系离地球约二百七十三万光年，直径约六万一千光年。",
   "它是本星系群的第三大成员，仅次于银河系和仙女座。",
   "我们看到的，是它二百七十三万年前的光。"]),
 ("local_group", "本星系群全貌", "8:20–8:40", 20, [
   "拉远回望，银河系、仙女座、三角座，加上八十多座矮星系，组成了本星系群，尺度约一千万光年。",
   "画面里每一个亮点，都是一整座星系。",
   "而这，仍然只是宇宙的一个小角落。"]),
 ("virgo_m87", "室女座星系团", "8:40–9:05", 25, [
   "室女座星系团离地球约五千四百万光年，聚集着一千多座星系。",
   "其中的M87星系中心，有一个六十五亿倍太阳质量的黑洞，二零一九年人类拍到的第一张黑洞照片，拍的就是它。"]),
 ("laniakea", "拉尼亚凯亚", "9:05–9:25", 20, [
   "再拉远，是拉尼亚凯亚，尺度约五亿光年，包含约十万座星系。",
   "它没有实体边界，是按星系运动的流向划分出来的，名字的意思是无尽的天空。",
   "银河系只是其中一座，本星系群在小地图上只是一个点。"]),
 ("cosmic_web", "宇宙网", "9:25–9:45", 20, [
   "在更大的尺度上，星系连成一张网，节点是星系团，丝线连接彼此，中间是跨度数亿光年的巨大空洞。",
   "这一幕是科学模拟，不是照片。"]),
 ("horizon_end", "可观测宇宙视界结尾", "9:45–10:00", 15, [
   "宇宙年龄一百三十八亿年，可观测半径却有四百六十五亿光年，因为光在路上时空间一直在膨胀。",
   "边缘不是墙，只是光能到达的最远范围，再往外多大没人知道。",
   "地球很小，银河系也很小，但我们已经能测量它了。"]),
]

LEVELS = [(0, "第一级震撼：地球不断远离"), (5, "第二级震撼：太阳系宏大"),
          (11, "第三级震撼：银河系宏大"), (18, "第四级震撼：宇宙宏大")]


def check():
    tot = 0
    for sid, name, dt, ds, sents in SEGMENTS:
        n = sum(len(s) for s in sents)
        tot += n
        print(f"{sid:20s} {name:12s} 设计{ds:3d}s 字数{n:4d} 目标{round((ds-1.5)*4.22):4d} 句{len(sents)}")
    print("总字数", tot, "预估语音秒", round(tot/4.22, 1))


def write_md():
    lines = ["# 从地球飞向可观测宇宙边缘 · 全片旁白稿", "",
             "按 flight_design.md 分段表逐段写；每段标注设计表时间段；数字一律中文读法；",
             "声音 MAI_03 速度 95，无背景音乐。实际时长见 segment_timings.json。", ""]
    lv = dict(LEVELS)
    for i, (sid, name, dt, ds, sents) in enumerate(SEGMENTS):
        if i in lv:
            lines += [f"## {lv[i]}", ""]
        lines += [f"### {name}（设计表 {dt}，{ds} 秒）", ""]
        lines += ["".join(sents), ""]
    open(os.path.join(SCRIPT, "flight_full_narration.md"), "w", encoding="utf-8").write("\n".join(lines))


def synth(args):
    sid, idx, text = args
    path = os.path.join(NARR, f"{sid}-{idx:02d}.wav")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return path
    for attempt in range(3):
        r = subprocess.run(["/opt/hatch/bin/tts", "speak", "--voice", "MAI_03",
                            "--language", "zh", "--speed", "95", "--format", "wav",
                            "--output", path, "--text", text],
                           capture_output=True, text=True, timeout=300)
        if r.returncode == 0 and os.path.exists(path) and os.path.getsize(path) > 1000:
            data = open(path, "rb").read()
            if data[:3] == b"ID3":
                size = ((data[6] & 0x7f) << 21) | ((data[7] & 0x7f) << 14) | \
                       ((data[8] & 0x7f) << 7) | (data[9] & 0x7f)
                open(path, "wb").write(data[10 + size:])
            return path
        print("retry", sid, idx, attempt, r.returncode, r.stderr[-200:], flush=True)
    raise RuntimeError(f"TTS failed {sid}-{idx}")


def read_pcm(path):
    w = wave.open(path)
    p = w.getparams()
    assert (p.nchannels, p.sampwidth, p.framerate) == (1, 2, SR), (path, p)
    frames = w.readframes(p.nframes); w.close()
    return frames


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_audio():
    os.makedirs(NARR, exist_ok=True)
    jobs = [(sid, i + 1, s) for sid, _, _, _, sents in SEGMENTS for i, s in enumerate(sents)]
    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(synth, jobs))
    out = [b"\x00\x00" * int(HEAD * SR)]
    offset = HEAD
    seg_rows, sent_rows = [], []
    for si, (sid, name, dt, ds, sents) in enumerate(SEGMENTS):
        if si:
            out.append(b"\x00\x00" * int(GAP_SEG * SR)); offset += GAP_SEG
        start = offset
        for i, s in enumerate(sents):
            if i:
                out.append(b"\x00\x00" * int(GAP_SENT * SR)); offset += GAP_SENT
            pcm = read_pcm(os.path.join(NARR, f"{sid}-{i+1:02d}.wav"))
            dur = len(pcm) / 2 / SR
            sent_rows.append({"segment": sid, "text": s, "start": round(offset, 3),
                              "end": round(offset + dur, 3), "duration": round(dur, 3)})
            out.append(pcm); offset += dur
        seg_rows.append({"id": sid, "name": name, "design_time": dt, "design_seconds": ds,
                         "start": round(start, 3), "end": round(offset, 3),
                         "duration": round(offset - start, 3), "sentences": len(sents)})
    narration_end = offset
    out.append(b"\x00\x00" * int(TAIL * SR)); offset += TAIL
    wav_path = os.path.join(ROOT, "narration", "narration_full.wav")
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(out))
    json.dump({"voice": "MAI_03", "speed": 95, "sample_rate": SR,
               "head_silence": HEAD, "sentence_gap": GAP_SENT, "segment_gap": GAP_SEG,
               "tail_silence": TAIL, "narration_end": round(narration_end, 3),
               "total_duration": round(offset, 3), "segments": seg_rows,
               "sentences": sent_rows},
              open(os.path.join(SCRIPT, "segment_timings.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    # 字幕：整句一次显示、无标点、无黑底黑影（用户既定规则）
    import re
    head = """[Script Info]
Title: 从地球飞向可观测宇宙边缘
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK SC,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,120,120,64,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for r in sent_rows:
        txt = re.sub(r"[，。？！、；：·…—,.?!;:]", " ", r["text"]).strip()
        txt = re.sub(r"\s+", " ", txt)
        ev.append(f"Dialogue: 0,{ass_time(r['start'])},{ass_time(r['end'])},Default,,0,0,0,,{txt}")
    open(os.path.join(SCRIPT, "subtitles.ass"), "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")
    print(f"total={offset:.2f}s ({offset/60:.2f} min) narration_end={narration_end:.2f}s")
    for r in seg_rows:
        print(f"{r['id']:20s} {r['name']:12s} start={r['start']:7.2f} dur={r['duration']:6.2f} 设计{r['design_seconds']}s")
    return seg_rows


# ---------- 小地图面板 ----------
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONTB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def panel(w, h, title, note):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGBA", (w, h), (8, 12, 24, 205))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, w - 3, h - 3], 18, outline=(140, 170, 220, 160), width=2)
    d.text((28, 16), title, font=ImageFont.truetype(FONTB, 34, index=3), fill=(255, 255, 255, 255))
    d.text((28, h - 44), note, font=ImageFont.truetype(FONT, 24, index=3), fill=(190, 205, 230, 255))
    return im, d


def marker(d, x, y, label, color=(255, 210, 80, 255), dx=14, dy=-14):
    from PIL import ImageFont
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=color, outline=(255, 255, 255, 255), width=2)
    d.text((x + dx, y + dy), label, font=ImageFont.truetype(FONTB, 28, index=3), fill=color)


# 面板几何：image box (x,y,w,h)，点坐标先用图内分数定义，再换算为面板分数
GEOM = {
    "milkyway":   {"file": "minimap_milkyway_panel.png",   "size": (840, 960), "box": (40, 84, 760, 760)},
    "localgroup": {"file": "minimap_localgroup_panel.png", "size": (840, 700), "box": (40, 84, 760, 540)},
    "laniakea":   {"file": "minimap_laniakea_panel.png",   "size": (960, 800), "box": (30, 84, 900, 659)},
}
SUN = (0.63, 0.71)  # 太阳在银河系重建图内的位置（图内分数，示意）


def build_panels():
    from PIL import Image, ImageDraw, ImageFont
    # 银河系俯视
    g = GEOM["milkyway"]; x, y, w, h = g["box"]
    im, d = panel(*g["size"], "银河系俯视图", "结构重建图 非实拍 · 红点为当前位置")
    src = Image.open(os.path.join(ASSETS, "milkyway_structure_artist.jpg")).convert("RGBA").resize((w, h))
    src.putalpha(235); im.alpha_composite(src, (x, y)); d = ImageDraw.Draw(im)
    marker(d, x + SUN[0] * w, y + SUN[1] * h, "太阳")
    marker(d, x + 0.5 * w, y + 0.5 * h, "银心", (255, 255, 255, 255), dx=14, dy=6)
    im.save(os.path.join(ASSETS, g["file"]))
    # 本星系群示意（无真实全貌照片，明确标注示意图）
    g = GEOM["localgroup"]; x, y, w, h = g["box"]
    im, d = panel(*g["size"], "本星系群", "位置示意图 非比例 · 红点为当前位置")
    dots = [("银河系", 0.30, 0.55, 26), ("大麦哲伦", 0.37, 0.70, 13), ("小麦哲伦", 0.42, 0.78, 10),
            ("仙女座", 0.72, 0.33, 30), ("三角座", 0.82, 0.50, 18)]
    for label, fx, fy, r in dots:
        cx, cy = x + fx * w, y + fy * h
        d.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55],
                  fill=(200, 215, 255, 120), outline=(220, 232, 255, 220), width=2)
        d.text((cx + r + 8, cy - 15), label,
               font=ImageFont.truetype(FONTB, 28, index=3), fill=(255, 255, 255, 255))
    im.save(os.path.join(ASSETS, g["file"]))
    # 拉尼亚凯亚（流场结构模型图，图内已有英文标注）
    g = GEOM["laniakea"]; x, y, w, h = g["box"]
    im, d = panel(*g["size"], "拉尼亚凯亚", "星系流场结构模型图 非照片 · 红点为当前位置")
    src = Image.open(os.path.join(ASSETS, "laniakea_structure.png")).convert("RGBA").resize((w, h))
    src.putalpha(235); im.alpha_composite(src, (x, y)); d = ImageDraw.Draw(im)
    marker(d, x + 0.425 * w, y + 0.375 * h, "银河系所在本星系群", dx=-330, dy=-40)
    marker(d, x + 0.725 * w, y + 0.365 * h, "室女座星系团", dx=-40, dy=-48)
    im.save(os.path.join(ASSETS, g["file"]))
    print("panels done")


# 每段红点：(map, from图内分数, to图内分数, 区域名)；map=None 表示该段无小地图
POINTS = {
    "proxima": ("milkyway", SUN, (0.638, 0.718), "太阳附近"),
    "orion_nebula": ("milkyway", (0.638, 0.718), (0.660, 0.748), "猎户旋臂"),
    "horsehead": ("milkyway", (0.660, 0.748), (0.672, 0.762), "猎户座恒星诞生区"),
    "lagoon": ("milkyway", (0.672, 0.762), (0.595, 0.665), "人马座方向 向银心"),
    "eagle_pillars": ("milkyway", (0.595, 0.665), (0.578, 0.642), "向银心深入"),
    "omega_centauri": ("milkyway", (0.578, 0.642), (0.562, 0.598), "银晕"),
    "galactic_center": ("milkyway", (0.562, 0.598), (0.500, 0.500), "银心 冲出盘面回眸"),
    "lmc": ("localgroup", (0.30, 0.55), (0.37, 0.70), "大麦哲伦星系"),
    "smc": ("localgroup", (0.37, 0.70), (0.42, 0.78), "小麦哲伦星系"),
    "andromeda": ("localgroup", (0.42, 0.78), (0.72, 0.33), "仙女座星系"),
    "triangulum": ("localgroup", (0.72, 0.33), (0.82, 0.50), "三角座星系"),
    "local_group": ("localgroup", (0.82, 0.50), (0.56, 0.50), "本星系群全貌"),
    "virgo_m87": ("laniakea", (0.425, 0.375), (0.725, 0.365), "室女座星系团"),
    "laniakea": ("laniakea", (0.725, 0.365), (0.600, 0.420), "拉尼亚凯亚"),
    "cosmic_web": ("laniakea", (0.600, 0.420), (0.540, 0.450), "宇宙网 面板淡出"),
}


def build_points(seg_rows):
    rows = []
    for r in seg_rows:
        p = POINTS.get(r["id"])
        if not p:
            rows.append({"segment": r["id"], "name": r["name"], "start": r["start"],
                         "duration": r["duration"], "map": None})
            continue
        m, f, t, region = p
        g = GEOM[m]; bx, by, bw, bh = g["box"]; pw, ph = g["size"]

        def conv(pt):
            px, py = bx + pt[0] * bw, by + pt[1] * bh
            return {"x": round(px / pw, 4), "y": round(py / ph, 4),
                    "px": round(px, 1), "py": round(py, 1)}
        rows.append({"segment": r["id"], "name": r["name"], "start": r["start"],
                     "duration": r["duration"], "map": m, "panel_file": "assets/" + g["file"],
                     "panel_size": list(g["size"]), "region": region,
                     "from": conv(f), "to": conv(t)})
    json.dump({"note": "红点按段 start/duration 在 from→to 间插值；坐标为面板内分数(0-1)及面板像素；"
                       "位置为示意非严格比例；map=null 段无小地图（银河系内段起常驻，宇宙网段淡出，视界段无）",
               "sun_on_milkyway_panel": None, "segments": rows},
              open(os.path.join(SCRIPT, "minimap_points.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    # 补太阳面板坐标
    g = GEOM["milkyway"]; bx, by, bw, bh = g["box"]; pw, ph = g["size"]
    data = json.load(open(os.path.join(SCRIPT, "minimap_points.json"), encoding="utf-8"))
    data["sun_on_milkyway_panel"] = {"x": round((bx + SUN[0] * bw) / pw, 4),
                                     "y": round((by + SUN[1] * bh) / ph, 4),
                                     "px": round(bx + SUN[0] * bw, 1), "py": round(by + SUN[1] * bh, 1)}
    json.dump(data, open(os.path.join(SCRIPT, "minimap_points.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("points done")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        write_md()
        seg_rows = build_audio()
        build_panels()
        build_points(seg_rows)
