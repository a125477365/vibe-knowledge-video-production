#!/usr/bin/env python3
"""Synthesize v5k changed narration pieces (2026-12-21 rewrite, v2).

zh: avocado_v2:vd_c8_zh_cn_615dc010f130 (opening/mars speed 94, A/B/C-front 96)
v2: opening narration replaces title_voice; segA is the short version
(discovery story moved to opening). Only opening+segA are (re)synthesized
by main; seg4_new/segB/segC_front mp3s from v1 are retained as-is.
en: TruthTeller speed 95 (same as narr_en_v5)
C back half reuses original seg65 audio (clip), not re-synthesized here.
Outputs narr_{zh,en}_v5k/{opening,segA}.mp3 (v2 main)
Subtitle text = rewrite verbatim; TTS text = numbers transcribed
(zh spelled out, MoM-z14 -> "M o M z十四" / "M O M Z fourteen"),
following narration_v25{,_en}.json text_tts practice.
"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ZH_VOICE = "avocado_v2:vd_c8_zh_cn_615dc010f130"
EN_VOICE = "TruthTeller"

# key -> (subtitle_text, tts_text)
ZH = {
    "opening": (
        "2025年5月，韦伯望远镜在六分仪座方向，拍到了人类目前看到的最远的星系，编号MoM-z14。它发出的光走了135亿年才到地球，算上空间膨胀，它现在距我们338亿光年。今天，我们从地球出发，一镜到底，超光速飞向MoM-z14所在的位置，亲身体验宇宙到底有多大。",
        "二零二五年五月，韦伯望远镜在六分仪座方向，拍到了人类目前看到的最远的星系，编号M o M z十四。它发出的光走了一百三十五亿年才到地球，算上空间膨胀，它现在距我们三百三十八亿光年。今天，我们从地球出发，一镜到底，超光速飞向M o M z十四所在的位置，亲身体验宇宙到底有多大。"),
    "seg4_new": (
        "我们下一站是火星。地球和火星最近时相距约5500万公里。真实的探测器要飞6到9个月，信号单程也要等3到22分钟，没法实时操控，工程师需要把探测器的指令提前写好发过去。",
        "我们下一站是火星。地球和火星最近时相距约五千五百万公里。真实的探测器要飞六到九个月，信号单程也要等三到二十二分钟，没法实时操控，工程师需要把探测器的指令提前写好发过去。"),
    "segA": (
        "此时，太阳系已经在约300万光年外。我们继续超光速飞向MoM-z14，338亿光年外的那个目的地。我们正在飞向它的路上。",
        "此时，太阳系已经在约三百万光年外。我们继续超光速飞向M o M z十四，三百三十八亿光年外的那个目的地。我们正在飞向它的路上。"),
    "segB": (
        "这一路上从四周掠过的每一个光点，都不是一颗恒星，而是一个星系。这样的星系直径有几万到十几万光年，里面有几百亿到几千亿颗恒星，和银河系是同一个规模。星系之间的典型距离是几百万光年，相邻光点中间几乎什么都没有。银河系在这里不再特殊，它只是无数星系中的一个。可观测宇宙里星系的数量，估计在2000亿到2万亿之间。像室女座这样的星系团，在1亿光年的尺度上也只是宇宙网上的一个交汇点。",
        "这一路上从四周掠过的每一个光点，都不是一颗恒星，而是一个星系。这样的星系直径有几万到十几万光年，里面有几百亿到几千亿颗恒星，和银河系是同一个规模。星系之间的典型距离是几百万光年，相邻光点中间几乎什么都没有。银河系在这里不再特殊，它只是无数星系中的一个。可观测宇宙里星系的数量，估计在二千亿到二万亿之间。像室女座这样的星系团，在一亿光年的尺度上也只是宇宙网上的一个交汇点。"),
    "segC_front": (
        "我们到了。左上角这张，就是韦伯望远镜拍到的MoM-z14真实照片。它小得惊人：有效半径只有约241光年，直径不到银河系的二百分之一；恒星质量约1亿倍太阳，也远小于银河系。可它亮得反常，正在剧烈地形成恒星，氮元素多得让天文学家意外——宇宙只有2.8亿岁时，星系本不该长得这么快。",
        "我们到了。左上角这张，就是韦伯望远镜拍到的M o M z十四真实照片。它小得惊人：有效半径只有约二百四十一光年，直径不到银河系的二百分之一；恒星质量约一亿倍太阳，也远小于银河系。可它亮得反常，正在剧烈地形成恒星，氮元素多得让天文学家意外——宇宙只有二点八亿岁时，星系本不该长得这么快。"),
    "zhurong": (
        "同一年，中国的天问一号把祝融号送上火星乌托邦平原，这是祝融号和着陆平台的合影。",
        "同一年，中国的天问一号把祝融号送上火星乌托邦平原，这是祝融号和着陆平台的合影。"),
    "seg16_new": (
        "我们下一站是天王星，从土星飞过去还要约14亿公里。它平均距太阳28.7亿公里，阳光只有地球上的约1/370。",
        "我们下一站是天王星，从土星飞过去还要约十四亿公里。它平均距太阳二十八点七亿公里，阳光只有地球上的约三百七十分之一。"),
    "seg20_new": (
        "我们下一站是海王星，从天王星飞过去还要约16亿公里。它平均距太阳45亿公里，阳光只有地球上的约1/900，是最后一颗行星。",
        "我们下一站是海王星，从天王星飞过去还要约十六亿公里。它平均距太阳四十五亿公里，阳光只有地球上的约九百分之一，是最后一颗行星。"),
    "seg24_new": (
        "我们下一站是冥王星。它平均距太阳约59亿公里，阳光要走约5个半小时。1930年发现它以来，它绕太阳一圈要248年，还没走完第一圈。",
        "我们下一站是冥王星。它平均距太阳约五十九亿公里，阳光要走约五个半小时。一九三零年发现它以来，它绕太阳一圈要二百四十八年，还没走完第一圈。"),
}
EN = {
    "opening": (
        "In May 2025, the Webb telescope, looking toward Sextans, captured the most distant galaxy humans have ever seen: MoM-z14. Its light traveled 13.5 billion years to reach Earth, and with space itself expanding, it now lies 33.8 billion light-years away. Today, we set out from Earth in one continuous flight, faster than light, toward MoM-z14 — to feel just how big the universe is.",
        "In May 2025, the Webb telescope, looking toward Sextans, captured the most distant galaxy humans have ever seen: M O M Z fourteen. Its light traveled 13.5 billion years to reach Earth, and with space itself expanding, it now lies 33.8 billion light-years away. Today, we set out from Earth in one continuous flight, faster than light, toward M O M Z fourteen — to feel just how big the universe is."),
    "seg4_new": (
        "Our next stop is Mars. Earth and Mars come within about 55 million kilometers of each other. A probe needs six to nine months to get there, and signals take 3 to 22 minutes one way, so engineers send instructions in advance.",
        "Our next stop is Mars. Earth and Mars come within about 55 million kilometers of each other. A probe needs six to nine months to get there, and signals take 3 to 22 minutes one way, so engineers send instructions in advance."),
    "segA": (
        "By now, the solar system is already about three million light-years behind us. We keep flying faster than light toward MoM-z14, our destination 33.8 billion light-years away. We are on our way there.",
        "By now, the solar system is already about three million light-years behind us. We keep flying faster than light toward M O M Z fourteen, our destination 33.8 billion light-years away. We are on our way there."),
    "segB": (
        "Every point of light sweeping past us on this leg is not a star, but a galaxy. Each spans tens of thousands to over a hundred thousand light-years, holding tens to hundreds of billions of stars — the same scale as the Milky Way. Galaxies typically sit millions of light-years apart, with almost nothing between them. The Milky Way is no longer special; it is one galaxy among countless others. The observable universe may hold 200 billion to two trillion galaxies. Even a cluster like Virgo, on a scale of 100 million light-years, is just one knot in the cosmic web.",
        "Every point of light sweeping past us on this leg is not a star, but a galaxy. Each spans tens of thousands to over a hundred thousand light-years, holding tens to hundreds of billions of stars — the same scale as the Milky Way. Galaxies typically sit millions of light-years apart, with almost nothing between them. The Milky Way is no longer special; it is one galaxy among countless others. The observable universe may hold 200 billion to two trillion galaxies. Even a cluster like Virgo, on a scale of 100 million light-years, is just one knot in the cosmic web."),
    "segC_front": (
        "We are here. The photo at upper left is MoM-z14 as Webb really saw it. It is astonishingly small: an effective radius of only about 241 light-years, less than one two-hundredth the Milky Way's diameter, with about a hundred million suns' worth of stars. Yet it is unusually bright, forming stars furiously, richer in nitrogen than astronomers expected — galaxies were not supposed to grow this fast when the universe was only 280 million years old.",
        "We are here. The photo at upper left is M O M Z fourteen as Webb really saw it. It is astonishingly small: an effective radius of only about 241 light-years, less than one two-hundredth the Milky Way's diameter, with about a hundred million suns' worth of stars. Yet it is unusually bright, forming stars furiously, richer in nitrogen than astronomers expected — galaxies were not supposed to grow this fast when the universe was only 280 million years old."),
    "zhurong": (
        "That same year, China's Tianwen-1 landed the Zhurong rover on Utopia Planitia; this is Zhurong posing with its landing platform.",
        "That same year, China's Tianwen-1 landed the Zhurong rover on Utopia Planitia; this is Zhurong posing with its landing platform."),
    "seg16_new": (
        "Our next stop is Uranus. It is another 1.4 billion kilometers beyond Saturn, averaging 2.87 billion kilometers from the Sun, where sunlight is about 1/370 as strong as on Earth.",
        "Our next stop is Uranus. It is another 1.4 billion kilometers beyond Saturn, averaging 2.87 billion kilometers from the Sun, where sunlight is about one three-hundred-seventieth as strong as on Earth."),
    "seg20_new": (
        "Our next stop is Neptune, another 1.6 billion kilometers beyond Uranus. It is the farthest of the eight planets, averaging 4.5 billion kilometers from the Sun, where sunlight is about 1/900 as strong as on Earth.",
        "Our next stop is Neptune, another 1.6 billion kilometers beyond Uranus. It is the farthest of the eight planets, averaging 4.5 billion kilometers from the Sun, where sunlight is about one nine-hundredth as strong as on Earth."),
    "seg24_new": (
        "Our next stop is Pluto, averaging 5.9 billion kilometers from the Sun; sunlight takes about five and a half hours to reach it. Discovered in 1930, it takes 248 years per orbit and has not finished one since.",
        "Our next stop is Pluto, averaging 5.9 billion kilometers from the Sun; sunlight takes about five and a half hours to reach it. Discovered in 1930, it takes 248 years per orbit and has not finished one since."),
}
# seg65 back half (subtitle text, reused original audio clip)
C_BACK = {
    "zh": "当时它距我们约22亿光年，光线飞往地球的过程中空间一直膨胀，光线走路越走越长，到地球时候已经走了135亿年，整个星系由于宇宙空间膨胀，现在已经被推到了我们现在所在的338亿光年外位置，我们在这里停下。目前人类可观测宇宙的边缘还需要再往外飞行127亿光年，那里没有星系，只有微波望远镜才能测到的大爆炸留下的余辉。",
    "en": "Then it was only about 2.2 billion light-years from us; as its light flew toward Earth, space kept expanding and the road kept growing longer, so by the time it reached Earth it had traveled 13.5 billion years. The expansion of space has since pushed the whole galaxy out to where we now stand, 33.8 billion light-years away, and here we stop. The edge of the universe humans can currently observe is another 12.7 billion light-years beyond, with no galaxies, only the Big Bang's afterglow, detectable only by microwave telescopes.",
}
SPEEDS = {("zh", "opening"): 94, ("en", "opening"): 95,
          ("zh", "zhurong"): 94, ("en", "zhurong"): 95,
          ("zh", "seg16_new"): 94, ("en", "seg16_new"): 95,
          ("zh", "seg20_new"): 94, ("en", "seg20_new"): 95,
          ("zh", "seg24_new"): 94, ("en", "seg24_new"): 95,
          ("zh", "seg4_new"): 94, ("zh", "segA"): 96, ("zh", "segB"): 96,
          ("zh", "segC_front"): 96,
          ("en", "seg4_new"): 95, ("en", "segA"): 95, ("en", "segB"): 95,
          ("en", "segC_front"): 95}


def dur(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path]).strip())


def job(j):
    lang, key = j
    sub, tts = (ZH if lang == "zh" else EN)[key]
    voice = ZH_VOICE if lang == "zh" else EN_VOICE
    speed = SPEEDS[j]
    outdir = os.path.join(HERE, f"narr_{lang}_v5k")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"{key}.mp3")
    tmp = path + ".tmp.mp3"
    p = subprocess.run(["/opt/hatch/bin/tts", "speak", "--voice", voice,
                        "--language", lang, "--speed", str(speed),
                        "--format", "mp3", "--output", tmp, "--text-stdin"],
                       input=tts.encode("utf-8"), capture_output=True,
                       timeout=300)
    if p.returncode != 0:
        raise RuntimeError(f"tts failed {lang} {key}: "
                           f"{p.stdout.decode()[-500:]} {p.stderr.decode()[-500:]}")
    info = json.loads(p.stdout.decode().strip().splitlines()[-1])
    assert info.get("voice", "").split(":")[-1] == voice.split(":")[-1], \
        f"voice substituted {lang} {key}: {info}"
    os.replace(tmp, path)
    d = dur(path)
    print(f"{lang} {key} voice={info.get('voice')} speed={speed} "
          f"dur={d:.3f} sub_chars={len(sub)}", flush=True)
    return lang, key, round(d, 6)


if __name__ == "__main__":
    import sys
    keys = sys.argv[1:] or ["opening", "segA"]
    jobs = [(lang, key) for lang in ("zh", "en") for key in keys]
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(job, jobs))
    print("durations:", {(l, k): d for l, k, d in results})
