# 宇宙飞行 v8 录制计划（管线核查，2026-12-15）

只读核查结论：v7 管线可整体复用，v8 只需把版本号成套换名（脚本/计划任务/
mode 文件/输出目录/HUD/timeline），不要改时序常数。Windows 当前关机不可达
（见文末状态），开工前须先开机并做只读预检。

## v7 管线全图（本地文件为据）

| 环节 | 文件 | 作用 |
|---|---|---|
| 生成 | `script/gen_v7.py` → `script/se_v7/<key>.se`、`manifest_v7.json`、`timeline_v7.json` | 17 单元，总时长 T 合计 889s；每单元样条 = 8s preroll + (T+4)s |
| 桌面驱动 | `script/win_v7/ell_v7.py`（计划任务 `MuseEllV7`） | 桌面会话内触发 .se、Ctrl+F9 开关游戏内帧捕获 |
| 录制编排 A | `script/win_v7/batch_v7.ps1` + `record_v7.ps1`（计划任务 `MuseRecV7`） | Windows 侧批量：写 `rec_v7_mode.txt` → 触发 ell → 移帧 → NVENC 编码 → QC |
| 录制编排 B | `script/win_v7/drive_v7.py`（本地跑） | 本地经路由器跳板 SSH 编排：写 `ell_v7_mode.txt` → `MuseEllV7` → 30s 轮询帧数 → 移帧/编码/QC。v7 后半段（galcenter→universe）实测走此路，日志 `script/drive_v7_tail.log` |
| 逐段 QC | `script/win_v7/qc_v7.py` | 18 帧联系表 `qc_<key>.jpg` + 每 0.5s 帧差统计（mean/min/p5/near_static_frac） |
| 拼接 | `script/win_v7/compose_v7.ps1` | 每段裁到 T → concat 流复制 → 4K 母版 + 720p 无 HUD 预览，均 +faststart |
| HUD/导航 | `film/hud_nav_v7.py` + `script/timeline_v7.json` | 底部 HUD + 右下导航叠加到 720p 预览，输出 faststart |
| 成品 | Windows `<WORKDIR>\fullv7\observable_universe_flight_v7_4k.mp4`（3840×2160/24fps/889s/21336 帧/2.29GB）；本地 `film/observable_universe_flight_v7_preview720p_hud_20261215.mp4`（1280×720/889s/21336 帧/99,044,024 B，moov 在文件头，本地 ffprobe 实测）；Drive 链接见 `script/qc_v7.md` |

## 时序模型（去 preroll 的关键常数，v8 不许改）

- 样条：`spline_lines(..., T+4, preroll=8)`，`.se` 内 `Duration = T+12`、
  `PlaySplinePath` + `Wait T+12`；脚本头固定历元 `Date "1982.03.31 00:00:00"`、
  `TimeScale 0`、FOV 45、批量标签全关、只留 waypoint 标签、统一 EXTRAS
  （ExposureComp -0.4 / BloomBright 0.3 / 眩光 0.7-1.0 等，见 se_v7/earth.se 头）。
- 录制：`record_dur = T+4`；需捕获帧数 `need = 192 + (T+4)*24 + 48`
  （192 = 8s preroll 帧，尾部多录 48 帧保险）；等待窗口
  `window = (record_dur+16)*7+180` 秒。
- 编码（去 preroll）：帧序列从 `f0000192.jpg` 起取 `(T+4)*24` 帧：
  `ffmpeg -framerate 24 -start_number 192 -i f%07d.jpg -frames:v (T+4)*24
  -vf scale=3840:2160 -c:v h264_nvenc -preset medium -b:v 35M -maxrate 45M
  -bufsize 90M -pix_fmt yuv420p -r 24 <key>.mp4`。
- 拼接：每段再裁到正片 T（`-t T -frames:v T*24`，同 NVENC 参数重编码，
  保证 concat 流复制参数一致），硬切无 xfade，concat 列表用绝对路径，
  `-f concat -safe 0 -c copy -movflags +faststart` 出 4K 母版；
  720p 无 HUD 预览：`scale=1280:720`，NVENC 2500k/maxrate 3500k/bufsize 7M，
  +faststart。
- 相位风险：ell 第二次触发脚本后 0.4s 才按 Ctrl+F9，帧 0 与样条 t=0
  有亚秒级偏移，靠 8s preroll + 4s 尾巴吸收；v7 QC 已记「画面事件与设计
  时刻可能有秒级偏移，HUD 按设计时刻走」。v8 短段验证必须抽首帧核对
  设计 t=0 画面，不要靠改 192 这个数去凑。

## 帧捕获设置（ell_v7.py 实测做法）

- 只能走 Windows 桌面会话计划任务触发；严禁 SSH 会话直启游戏 exe
  （第二实例会关掉正在运行的游戏；Steam 令牌过期无本地绕过，须用户登录）。
- ell 纯 ctypes（pyautogui 在该桌面会话卡死）；必须
  `SetProcessDpiAwareness(2)`，否则 300% 缩放下窗口变 11520×6480、
  捕获 3 倍大且慢、NVENC 超宽失败。
- 找标题以 `SpaceEngine` 开头的窗口，去边框后先 3800×2100 再
  3840×2160 定位 (0,0)，置前台，点画面中心 (1920,1000)。
- 触发方式：`Popen([SpaceEngine.exe, addons\museflight\scripts\v7_<key>.se])`
  两次——第一次 warmup 后等 55s（预热纹理/样条缓存），第二次正式触发，
  0.4s 后 Ctrl+F9 开始捕获；帧数达 need 或停滞 60s（20×3s 无增长）
  或超时后 Ctrl+F9 停止，并复查帧数是否还在涨，还在涨再 toggle 一次。
- 捕获输出：`<WORKDIR>\se_frames_flyby\f%07d.jpg`（4K JPEG 逐帧，
  游戏内录非录屏）。捕获帧率/格式/路径/GUI 开关不在 .se 里，是
  SpaceEngine 本机 VideoCapture 配置，本地无副本——v8 开工预检时须在
  Windows 上只读核对该配置仍为 24fps、输出到上述目录、无信息面板，
  不要凭记忆假设。
- 编排层防呆（record_v7.ps1 已有，drive_v7.py 部分有）：帧数达 need
  即推进、不死等计划任务状态；捕获未停（帧数还在涨）时用 `MuseStop2`
  计划任务关；移帧只取前 need+96 防尾巴失控填盘（drive 版是全移，
  v8 建议补上这个上限）；段失败只重跑该 key（drive 版传逗号 key 列表、
  batch 版写 `<WORKDIR>\batch_v7_only.txt`）。

## v8 换名清单（成套换，漏一处串版）

- 生成：`gen_v8.py` → `script/se_v8/<key>.se`，样条名 `v8_<key>`
  （新名同时避开同会话样条缓存重放旧路径；验证版仍建议重启游戏后
  第一条脚本跑并抽帧与旧版对比）；`manifest_v8.json`、`timeline_v8.json`。
- Windows：脚本放 `<STEAM_LIBRARY>\steamapps\common\SpaceEngine\addons\museflight\scripts\v8_<key>.se`；
  驱动 `ell_v8.py`/`record_v8.ps1`/`batch_v8.ps1`/`qc_v8.py` 放 `<WORKDIR>\`；
  计划任务新建 `MuseEllV8`/`MuseRecV8`（动作照抄 v7 任务，预检时读出核对；
  `MuseStop2` 通用可复用）；mode 文件 `ell_v8_mode.txt`/`rec_v8_mode.txt`；
  输出目录 `<WORKDIR>\fullv8\`（母版 `observable_universe_flight_v8_4k.mp4`），
  不覆盖 fullv7。
- HUD：`film/hud_nav_v8.py`，`NAV_XY`/`CAMERA` 的 key 必须与
  manifest_v8 段名一致；银河圆盘图路径改 `<WORKDIR>\fullv8\milkyway_structure_artist.jpg`
  （本地跑则走 `assets/` 相对路径）；字体 Windows 用 msyh、本地用
  Noto Sans CJK index 3，代码已双路适配。
- 传输：.se + 驱动脚本 + 圆盘图打成单个 tar.gz 一次传（逐个小文件会卡），
  经路由器跳板（`ssh -o ProxyCommand=none -p 2222 root@<HOST>`
  再跳 `<USER>@<HOST>`，见 TOOLS.md 与 drive_v7.py 的 SSH 写法；
  出口代理会重置 SSH CONNECT，必须 ProxyCommand=none 直连）。
  传完核文件数与大小、grep 新内容确实在 Windows 副本里再开录。

## 短段验证（全程前硬门）

1. 选段覆盖本次修复点（至少：地球+火星一对段界、一个行星绕飞+离开段、
   mw_recede 或 universe_recede 一段），用 drive 编排只录这些 key。
2. 每段核：帧数 ≥ need、编码时长 = record_dur、QC 联系表亲眼看
   （主体居中、太阳是否自然入画、名字清晰无叠字、首帧 = 设计 t=0）、
   帧差 near_static_frac 无异常静止。
3. QC 图（小文件）取回本地看；不过只重录该段，不进全程。

## 全程录制与后期

1. 17 段（或 manifest_v8 实际段数）严格串行——单 SE 实例、单帧目录、
   单 GPU，不要并行。每 5 分钟核进度（帧数/日志/进程），15 分钟无进展
   判定卡住，查 ell 日志与帧目录后只重跑失败段。v7 实测单段墙钟约
   3.5 分钟（44s 段）到 6 分钟（114s 段，含编码），全程约 1 小时量级。
2. compose 出 4K 母版 + 720p 无 HUD 预览，ffprobe 核
   宽高/帧率/总帧数 = ΣT×24/时长 = ΣT。
3. HUD 叠加在 720p 无 HUD 预览上：
   `python hud_nav_v8.py --input <720p_nohud> --output <720p_hud_日期>.mp4
   --trajectory timeline_v8.json --duration <ΣT> --encoder h264_nvenc`
   （Windows 跑用 NVENC 1100k/maxrate 1500k；本地跑去掉 encoder 走
   libx264 CRF18）。`--overlay-step` 默认 1（逐帧重绘）；赶时间可用 4
   （数字 6Hz 更新，v5 用过）。每版预览换新文件名，防缓存看旧片。
4. 720p faststart 核验：ffprobe 时长/帧数 + 文件头 moov 在 mdat 之前
   （v7 预览 moov@36）。约 95MB 量级，聊天可播。
5. Drive 上传：预览先到本地 `film/`（Windows→本地经路由器跳板 scp；
   大文件注意出口代理限速，卡住改走 Drive 中转），再用 Google Drive
   连接器 `hatch_gws_cli drive +upload <本地绝对路径>`（路径须在家目录内，
   会弹批准卡），上传后 `files get` 取 `webViewLink` 报告，不自己拼 URL。

## 风险清单

- Windows 当前关机（见下）：开工需用户开机 + 桌面会话登录 Steam/
  SpaceEngine；计划任务 v7 三件套的动作、D 盘剩余空间、fullv7 实际
  清单、SE 捕获配置，本轮均未能在 Windows 上核实，预检时逐项只读确认。
- 磁盘：每段 4K JPEG 帧保留在 `fullv8\<key>\`（全程约 2.5 万帧）+
  段 mp4 + trim + 2.3GB 级母版，D 盘空间先核再录；发布后按规矩清理
  过程文件、母版归路由器。
- 样条缓存：同会话改坐标可能重放首次路径；新样条名 + 重启游戏后
  第一条跑验证段 + 抽帧对比，三件套缺一不可。
- 捕获 toggle 脱同步：Ctrl+F9 是开关不是命令，状态错位会把「停」
  按成「录」；靠帧数增长复查兜底，人工不要在录制中途点游戏窗口。
- GPU/NVENC 被占或显卡另有任务时先跟用户确认再排队；录制中不要关机，
  全部显卡活集中用完、确认无后续才关。
- HUD 与画面秒级相位差（见时序模型）：解说对齐以成片画面为准微调。

## 本轮状态核查（2026-12-15 22:56–22:59，只读）

- 路由器 .3 公网 SSH（2222，ProxyCommand=none）通，路由器时间正常。
- Windows <HOST>：SSH 跳板 4 次重试均 `Host is unreachable`，
  路由器 ping 2 包 100% 丢失——Windows 关机或不在内网，与「做完关机」
  一致。未启动任何录制、未改任何文件、未关机。
- 因此 v7 母版在 Windows 的现状、SE 进程、计划任务动作、捕获配置
  本轮未实测，文中相关数字来自本地 qc_v7.md / 日志 / 预览文件实测。

## 整合补充（2026-12-15，A+B 整合后，取代上文段数/拼接假设）

- 录制段 22 个（manifest_v8.json 为准）：pluto 缩为 26s，新增
  solar_a/b/c、mw_a/b、uni_a/b/c 子段；旧 solar_lookback/mw_recede/
  universe_recede 段名作废。总时长 929s。
- 子段时长为帧对齐分数秒（如 solar_b 12.583s）：need 帧数公式改
  `need = 192 + ceil((T+4)*24) + 48`，编码/裁切帧数按 round(T*24)。
- 拼接不再全硬切：manifest dissolve_next_s=0.5 的 9 个段界做 0.5s
  叠化——前段取到界后 +0.25s（tail 帧）、后段从界前 −0.25s 起
  （编码保留 preroll 最后 6 帧，start_number 186），xfade
  duration=0.5、offset=界时刻−0.25（相对前段起点），两层同一全局
  时刻、总时长不变。其余段界硬切。细节见 design_v8_integrated.md。
- HUD key 换新 22 段名；timeline_v8.json 为全局逐秒 930 行，含
  observable_sphere_deg/annotation_alpha（结尾标注圈）字段。
- 录制前探针门新增：MagnLimit 7/9.5/11 静帧对比（r=500万/5亿/
  500亿/1600亿光年）、1600亿光年回望光点/球面终止核查、标签三档
  抽帧；银河真实相对位置校准仍为硬门。见 design_v8_integrated.md。
