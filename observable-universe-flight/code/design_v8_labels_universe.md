# 宇宙飞行 v8 修复 B：标签、导航、宇宙结尾与星系密度


> 整合定版见 `design_v8_integrated.md`（总时长 929s、22 段）；本文与整合版冲突处以整合版为准。
机器可读版：`script/v8_label_rules.json`（阈值、waypoint 集、密度参数都在里面，gen_v8 直接读）。
不覆盖任何 v7 文件；本文只给方案与代码片段，未录制。

## 证据：v7 现在是怎么回事

段界（manifest_v7.json）：solar_lookback 384–429s，mw_recede 709–779s，
universe_recede 779–889s，总 889s。用户三个时间点正好落在：

- 6:24 = 384s = solar_lookback 第一秒。抽帧 386/395/405/420s：轨道圈线巨大、
  只有「太阳系/地球」两个 waypoint 名挤在太阳眩光里，其余行星轨道没有任何名字；
  405s 时轨道已缩成一团、名字重叠。原因：solar_lookback 的 waypoint 集只有
  太阳系/地球/比邻星（gen_v7.py solar 段 wps），而 ShowOrbitsPlanets +
  ShowOrbitsDwarfPlanets 是开的——有轨道、没名字。
- 13:32 = 812s = universe_recede 第 33s，r=546 万光年。抽帧 795/812/830s：
  银河系/银河系中心/仙女座/大小麦哲伦云五个 waypoint 名从 mw_recede 一直带到
  universe_recede 结束（mw_wps 同一份用在两段，gen_v7.py:397、417-418），
  星系一变小就全挤在中心。银河系中心与银河系本来就在同一位置，盘一小必然重叠。
- 14:27 = 867s = universe_recede 第 88s，正处回眸转向（85–100s），
  r=204 亿光年。抽帧 845/860/875/887s：前方全黑、回望只剩稀疏条纹和一个标签，
  结尾宇宙成点基本不可见（qc_v7.md 瑕疵清单也如实记了这两条）。

标签开关现状：gen_v7.py:500-501 把所有批量标签强制关掉
（ShowLabelsPlanets/Moons/Suns/Stars/Nebulae/Galaxies/Clusters/DwarfPlanets 全 false），
画面上的名字全部是 waypoint。所以重叠不是批量标签，是 waypoint 邻居集不随尺度收敛。
v8 继续保持批量标签全关，只按半径分档 waypoint。

星系密度现状：是被过滤了。v7 为统一背景把全片 EXTRAS 锁成一套
（gen_v7.py:448-453 BASE_EXTRAS）：GalaxyMagnLimit 7、NebulaMagnLimit 7、
ClusterMagnLimit 7、StarMagnLimit 7、DSOBrightness 1.0、ExposureComp -0.4、
PointOverbright 0.9、BloomBright 0.3。v6 的 universe 段是 GalaxyMagnLimit 9，
v2 的星系镜头是 GalaxyMagnLimit 9 + DSOBrightness 1.5 + PointOverbright 1.5。
MagnLimit 越大显示越暗的天体，7→10 相当于放进约 16 倍暗的星系。
所以飞向边界不密集，一半是这个上限压的，一半是曝光 -0.4 + PointOverbright 0.9 偏暗。

宇宙结尾现状：universe_recede 110s，r 从 65 万光年到 465 亿光年，
对数半径 quintic hermite，m1h=0.12——结尾速度仍有 1.79e16 倍光速（timeline_v7
末行），是硬切结束，不是停下；镜头 65s 才转向前方、85–100s 才回眸，
回望只剩最后 10s，且 r 恰好停在可观测宇宙半径上：从球面内部/边缘看，
整个可观测宇宙的张角 ≥180°，原理上就不可能在一个画面区域里显示。
要「整个宇宙显示在一个画面区域后停下」，必须飞出边缘再回望。

## v8 方案总览

只动三段，其余 14 段原样。solar_lookback 45→60s，universe_recede 110→140s，
总时长 889→934s（15:34）。三段各拆成子段（solar 3、mw 2、universe 3），
每子段独立 .se、独立 waypoint 集与 EXTRAS，样条从同一条连续 pos/aim 函数
按时间偏移采样——位置/朝向/速度在切换点完全一致，只变标签和密度。
拼接时标签切换点用 12 帧（0.5s）叠化代替硬切，名字淡入淡出不跳。
这是只用 v7 已验证机制（分段 .se + preroll 裁剪 + 拼接）的落地方式；
不依赖「样条播放中途执行 Set 命令」，那在本项目没验证过。

### 1. 太阳系轨道段（6:24 问题）

时长 60s，r 25 AU → 3.5 光年，quintic 对数半径 m0h=0.293（接冥王星巡航出口速度）、
m1h=0.667（接比邻星入口速度，即 v7 solar vend）。拉长是为了把可读窗口撑开：
v7 海王星轨道张角从 57° 缩到 15° 只用约 5s，10 个名字根本读不完。
LabelsSize 1.3→1.1。轨道圈线全程开（1000 AU 后自动亚像素，不用关、无跳变）。

| 子段 | 本地时间 | r | 显示名字 | 理由 |
|---|---|---|---|---|
| solar_a | 0–11.6s | 25–55 AU | 太阳、木星、土星、天王星、海王星、冥王星 | 海王星轨道张角 100°→57°，只有外行星轨道分得开；内行星全挤在太阳眩光 1.5 AU 内，标了就是 v7 的重叠。内行星名在右下太阳系导航图上一直有 |
| solar_b | 11.6–21.1s | 55–220 AU | 太阳、地球、火星、木星、土星、天王星、海王星、冥王星 | 可读窗口：海王星轨道 57°→15°。水星/金星仍不标——此距离与太阳张角差 <1°，标了必与太阳/地球重叠；解说与导航图点名 |
| solar_c | 21.1–60s | 220 AU–3.5 光年 | 只留「太阳系」 | 用户规则：系统变小后屏蔽其他名字。v7 的「比邻星」waypoint 一并去掉，它是下一段目标，在这里只是杂散标签 |

导航：r<0.3 光年太阳系导航、之后银河导航，阈值不变（新剖面下切换在本地 42.3s，
HUD 读 timeline 的 nav 字段自动跟随）。

### 2. 银河系段（13:32 问题）

mw_recede 70s 不变，r 1 万→65 万光年。galcenter 段先瘦身：去掉银河系/仙女座/
大小麦哲伦云四个提前出现的标签，只留欧米伽星团+银河系中心。

| 子段 | 本地时间 | r | 显示名字 |
|---|---|---|---|
| mw_a | 0–44.3s | 1 万–18 万光年 | 银河系、银河系中心、仙女座星系、大麦哲伦云、小麦哲伦云 |
| mw_b | 44.3–70s | 18 万–65 万光年 | 银河系、仙女座星系、大麦哲伦云、小麦哲伦云（去掉银河系中心：与银河系同位置，盘 <30° 后纯重叠） |
| uni_a | 0–20.0s | 65 万–120 万光年 | 同 mw_b（三系同框带名字的时刻） |
| uni_b/c | 20.0–140s | >120 万光年 | 只留「银河系」 |

切换点 r=120 万光年（universe 本地 20s），远早于 v7 在 13:32（r=546 万光年）
已经挤成一团的位置。导航 r>20 万光年撤图不变（mw 本地 45.5s）。

### 3. 宇宙结尾：提前减速、回眸、整宇宙成区域停下（14:27 问题）

universe_recede 改 140s，r 65 万光年 → 1627.5 亿光年（=3.5×465 亿）。
为什么必须飞出边缘：可观测宇宙球半径 R=465 亿光年，飞船在距中心 d 处回望，
球张角 = 2·asin(R/d)。d=R（v7 结尾）张角 180°，永远装不进画面；
d=2.5R 张角 47.2° 仍溢出 45° 竖直 FOV；d=3R 为 38.9°（能装，紧）；
d=3.5R 为 33.2°，占画面高度约 74%，是一个完整区域且 HUD 条上方有余量。取 3.5R。

速度曲线：对数半径 quintic hermite，m0h=0.201（与 mw 出口速度严丝合缝）、
m1h=0（真停下，v_end=0，取代 v7 结尾 1.79e16 倍光速硬切）。
画面可感知的减速是角收缩率 dlnr/dt：t=72s 峰值 0.158/s，此后单调下降——
106s 时 0.084、118s 0.043、125s 0.022、132s 0.007、140s 0。
即后半程整整约 35s 在明显减速，球装进画面（119s）之前减速已经很明显，
最后约 8s 近乎静止停在整宇宙区域画面上。注意 HUD 线速度数值因 r 巨大
仍会先升后降（峰值约 t=118s），解说/HUD 状态词按 dlnr/dt 判「减速」，
不要按线速度判，否则画面在减速、仪器说加速。

镜头（本地时间，转向 trap 剖面峰值 14.1°/s，与 v7 上限一致）：
0–72s 回望银河系 → 72–87s 转向前方 → 87–91s 前方停留仅 4s（变暗一瞥，
不再是 v7 的长黑段）→ 91–106s 回眸转回 → 106–140s 回望减速。
r 超过 465 亿在 t=104.3s（回眸刚完成），球张角收进 45° 在 t=119.2s，
之后 21s 整宇宙在画面区域内缓缓变小到停。对比 v7：回眸完成只剩 10s 且全黑。

结尾标注：SE 里没有可观测宇宙边界天体。后期/HUD 在 t=119–126s 淡入一个
标注圈+「可观测宇宙 · 直径约930亿光年」，圈张角按 2·asin(465亿/r) 实时算、
以银河系 waypoint 为中心；「银河系」名字保留在中心。这是尺度标注，
不伪造星系纹理。若探针帧显示 SE 程序星系在球面处自然终止，圈与之对齐；
若星系场在该距离全空，圈+解说承载全貌，必须如实报告（见探针门）。

HUD/解说连带改动：目标栏在 r<465 亿时「距可观测宇宙边缘」倒数到 0，
越过后切「可观测宇宙全貌」；距地球继续走到 1627.5 亿光年。
解说结尾须改：飞出边缘、回头看整个可观测宇宙——旧稿「到 465 亿光年结束」
与新画面对不上。定版设计里「到边界前方变暗后回眸继续前行直到宇宙成点」
被用户本次要求取代（提前减速、成区域、停下），成点不再是结尾。

### 4. 星系密度：能多显示，参数分档抬

批量星系标签保持关，密度增加不带标签 clutter。StarMagnLimit 在宇宙段保持 7
（恒星会稀释星系场）。分档抬升，台阶藏在标签叠化点和前方停留段里：

| 段 | GalaxyMagnLimit | ClusterMagnLimit | DSOBrightness | ExposureComp | PointOverbright | BloomBright |
|---|---|---|---|---|---|---|
| v7 全片（对照） | 7 | 7 | 1.0 | -0.4 | 0.9 | 0.3 |
| mw_a | 8 | 7→8 | 1.15 | -0.2 | 1.05 | 0.3 |
| mw_b / uni_a / uni_b | 9.5 | 9 | 1.35 | 0.0 | 1.25 | 0.35 |
| uni_c（89s 起，藏在前方停留 87–91s 内切换） | 11 | 9 | 1.6 | 0.3 | 1.6 | 0.4 |

uni_c 单独拆子段就是为了这个密度台阶：面向前方变暗时换参数，
回眸转回时直接看到更密的星系场，无可见跳变。
NebulaMagnLimit 保持 7（星云在星系尺度无意义，抬了只添雾）。

探针门（全片录制前必做，本次未录）：在 r=500 万 / 5 亿 / 500 亿 / 1600 亿光年
四处，GalaxyMagnLimit 7/9.5/11 × DSOBrightness 1.0/1.35/1.6 出静帧对比，
选最密但不糊不噪的一档；同时确认 SE 程序星系在 r=1600 亿光年回望时
是否在球面附近自然终止、画面是否还有光点。若所有档位都空，
结尾全貌只能靠标注圈+解说，须先报用户再录，不要录完才发现全黑。

## gen_v8 代码片段（在 gen_v7.py 基础上改，不覆盖 v7）

```python
# --- solar: 60s, m0/m1 matched to neighbours ---
solar = recede_h_unit('solar_lookback', 'Earth', 'Sol', 25 * AU, 3.5 * LY,
                      60, '太阳系', 'solar', [], 'solar',
                      lambda x: sdir, m0h=0.293, m1h=0.667,
                      state_name='远离回望太阳系')
# --- universe: 140s to 3.5R, m1h=0 true stop ---
r0u, r1u, Tu = r1mw, 3.5 * 46.5e9 * LY, 140
uni = recede_h_unit('universe_recede', 'Milky Way', 'Milky Way', r0u, r1u,
                    Tu, '可观测宇宙', 'galaxy', [], 'off',
                    lambda x: mwdir, m0h=0.201, m1h=0.0,
                    state_name='远离回望')
def uni_aim(t, p):  # lookback -> fwd 72-87 -> hold -> back 91-106 -> lookback
    back = -p / np.linalg.norm(p); fwd = -back
    if t < 72: return back
    if t < 87:
        f = trap_frac_fast((t - 72) / 15) * math.pi
        return norm(back * math.cos(f) + perp * math.sin(f))
    if t < 91: return fwd
    if t < 106:
        f = trap_frac_fast((t - 91) / 15) * math.pi
        return norm(fwd * math.cos(f) - perp * math.sin(f))
    return back

# --- phase sub-segments: (unit, t0, t1, waypoints, extras) from v8_label_rules.json ---
def emit_subsegment(un, t0, t1, wps, extras, name):
    pos = lambda t: un.pos(t0 + t)
    aim = lambda t, p: un.aim(t0 + t, un.pos(t0 + t))
    lines = spline_lines(name, un.body, un.parent, pos, aim, un.up, (t1 - t0) + 4)
    L = g.header(un.labels, wps, extras) + [''] + lines
    L = ['TimeScale 0' if x == 'TimeScale 1' else x for x in L]
    L = [re.sub(r'^(Set ShowLabels(?:Planets|Moons|Suns|Stars|Nebulae|Galaxies|Clusters|DwarfPlanets)) true$',
                r'\1 false', x) for x in L]  # bulk labels stay OFF
    open(f'{OUT}/{name}.se', 'w').write('\n'.join(L) + '\n')
```

waypoint 集、切换时刻、每档 EXTRAS 全在 `v8_label_rules.json`，
emit 时逐子段读入；manifest 记子段时长，compose 在子段接缝用
`xfade=transition=fade:duration=0.5` 叠化（其余段界仍硬切）。
timeline 按新剖面重算，HUD 目标栏按上文 r=465 亿切换文案。

## 风险与待验

- Mercury/Venus 本次不标，无新天体名风险；其余 waypoint 父名均为 v7 已用过的。
- GalaxyMagnLimit 11 的渲染帧率/噪点未实测，探针门先验；若掉帧降到 10。
- r=1627.5 亿光年处 SE 星系场是否还有光点未实测（v7 在 465 亿已近乎全黑，
  但那是 MagnLimit 7 + 曝光 -0.4 的结果）。探针门结论决定结尾靠画面还是靠标注圈。
- 总时长 +45s，解说稿三段（太阳系回望、银河远离、宇宙结尾）须按新时长与新结尾重写对齐。
- 录制子段数 17→22 段（3 段拆 8 子段），每子段多一次 preroll 录制开销。
