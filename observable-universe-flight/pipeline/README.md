# 从地球飞向可观测宇宙边缘 — 一键流水线 v23

SpaceEngine 一镜到底宇宙飞行视频的完整复现脚本包：从地球出发，飞掠八大行星
（至冥王星）、比邻星、五大星云、欧米伽星团、银河系中心，远离银河系，
最后朝前穿过星系场，飞到距银河系约 179.4 亿光年（5500 Mpc，约 180 亿光年）处停下，
再转身回头看整个飞过的宇宙，星系场铺满画面。可观测宇宙半径约
465 亿光年，停靠点不是边界；465 亿光年处回望在游戏内几乎全黑，
179.4 亿光年是 15 等下回望星系场仍铺满屏幕、前方仍有星系光点的实测停靠点；260.9 亿光年（8000 Mpc）前方已全黑。全片 1122 秒（18 分 42 秒），
单条样条、一条全局镜头时间线，HUD 导航与飞行数据和画面同秒同步。

## 前置条件

| 项 | 要求 |
|---|---|
| SpaceEngine | 0.990 系列（Steam 版可用）；发布/商用请自行确认 PRO/商业许可 |
| 录制机器 | Windows 桌面会话，GPU 能跑 3840×2160；游戏内逐帧录制，不是录屏 |
| Python | 3.11+，`pip install numpy pillow` |
| ffmpeg | 带 libx264（有 NVIDIA 可自行改 NVENC） |
| 字体 | Windows 微软雅黑（HUD/字幕）；其他系统改 `HUD_FONT_BOLD/HUD_FONT_REG` |

银河系导航底图 `assets/milkyway_reconstruction.jpg` 为 NASA PIA10748
银河系重构图（无人能从银河外拍摄，这是基于红外数据的重构/艺术概念图）。

## 快速开始

改 `run_all.py` 顶部 CONFIG 区的路径（游戏脚本目录、帧目录等），然后分阶段跑：

```bash
python run_all.py --stage generate   # 生成飞行脚本+时间线+审计 (约1分钟)
python run_all.py --stage record     # 触发 Windows 录制 (见下)
python run_all.py --stage hud        # 逐帧叠 HUD/导航图
python run_all.py --stage narrate    # 编码+解说+字幕 -> output/full23_final.mp4
python run_all.py --stage encode     # 只编码无解说版
python run_all.py --stage hud --scale 2160   # 4K 母版 HUD
python run_all.py --stage all --dry-run      # 只看命令不执行
```

## 各阶段说明

1. **generate**：`build_full_single_v23.py` 生成
   `output/full_single23.se`（游戏脚本）、`timeline_full_single23.json`
   （HUD/解说共用的同一条时间线）、`audit_full_single23.json`（审计数值）。
   天体中心用实测坐标 `loc_measurements_full.json`，不要手算替换。
2. **record**：把 `.se` 复制到游戏 `addons/<mod>/scripts/`，写录制驱动
   模式文件并触发计划任务。没有驱动时手动：启动游戏（无边框 3840×2160、
   前台），运行脚本 `full_single23.se`，开启游戏内逐帧录制，录满
   27200 帧（1122 秒 + 8 秒预热，24fps）后停止，帧目录填到 CONFIG
   的 `FRAMES_DIR`。预热必须跑完再正式录，否则名字/时间线错位。
   编码与 HUD 从第 192 帧起（t=0），共 26928 帧。
3. **hud**：`overlay_hud.py` 逐帧叠加。左下速度弧+数字（km/s，超 0.1 倍
   光速显示“光速的多少倍”），中下 T+/状态·目标/距地球/距目标，右下圆形
   导航图（太阳系段八大行星轨道图，银河系段真实重构图，宇宙段撤掉）。
   所有数值由同一 timeline 逐秒计算，与画面同秒，不滞后。
4. **narrate**：编码同时混入解说 `narration_v18.mp3` 并烧录字幕
   `subtitles.srt`（整句显示、无黑底）。解说稿 `narration_v18.json`
   按阶段窗口逐段对位（约 3.7 字/秒）；换声音时按稿逐段合成、
   每段放回 `start_s` 即可。注意宇宙段已改朝前飞到约 180 亿光年停靠再回头：结尾稿
   已备在 `narration_v23_draft.json`（912 秒起 5 段按新时间窗改写，
   全陈述句，诚实说明停靠点不是 465 亿光年可观测宇宙边界），但音频/字幕
   仍是 v18 回望版，重新合成并验收前不要用 v18 音频发布 v23 画面。
5. **encode**：无解说版编码，720 预览 / 2160 母版用 `--scale` 切换，
   母版直接在 4K 原帧上叠 HUD，不要先降到 720 再放大。

## 画面规则（已固化在脚本里，改前先读）

- 名字用游戏自带标签/waypoint，不做后期叠字；重叠时只显示关键名字：
  远离太阳系只显示“太阳”，远离银河系只显示“银河系”，宇宙段朝前飞行
  与结尾回望定格均无名字（结尾不显示“银河系”，避免显得距离很近）。
- 行星飞行段不显示轨道；太阳系回眸段（389–413 秒）才显示行星+矮行星轨道。
- 亮度分段：全片 `GalaxyMagnLimit 10 / AutoGalaxyMagnitude true`；
  只有宇宙段（912 秒起）切 `GalaxyMagnLimit 15 / AutoGalaxyMagnitude false`
  让暗星系显现，行星/恒星/星云亮度全程不变。
- 宇宙段镜头 912–932 秒平滑从回望银河系转向前方，之后朝前飞穿星系场
  3 分钟，星系逐渐稀疏、远处星系越来越暗；1092 秒在距银河系约
  179.4 亿光年（5500 Mpc，约 180 亿光年）处减速停下，1092–1110 秒平滑转身，
  1110–1122 秒静止回望整个飞过的宇宙等解说收尾，星系场铺满画面。
  可观测宇宙半径约 465 亿光年，停靠点不是边界，解说须如实说明。
- 欧米伽是球状星团，名字统一“欧米伽星团”。

## 文件清单

- `run_all.py` — 流水线入口，配置在顶部
- `build_full_single_v23.py` + `gen_*.py` + `loc_measurements_full.json`
  + `se_full_v1/sun_dirs.json` + `v8_label_rules.json` — 飞行脚本生成器
- `overlay_hud.py` — HUD/导航叠加（`--timeline` 指定时间线）
- `narration_v18.json` / `narration_v18.mp3` / `subtitles.srt` — 解说与字幕
- `assets/milkyway_reconstruction.jpg` — 银河系导航底图
- `output/` — 生成产物（.se / timeline / audit / 成片）

## 验收清单

- [ ] 抽帧检查每个天体、接缝、太阳系回眸轨道、银河系全貌、宇宙段星系场
- [ ] 导航图飞船位置/方向与画面同秒，到达天体时导航同步到达
- [ ] 名字无堆叠、无程序星表名刷屏；宇宙段星系可见、结尾不全黑
- [ ] 成片解码完整（帧数 26928、时长 1122 秒），解说逐句对位
- [ ] 发布前确认 SpaceEngine 商业许可
