# Master Skill — 科普视频总路由入口

本文件是本仓库所有科普视频工作的**唯一入口**（用户 2026-12-26 定）。拿到任何科普视频任务，先读本文件，按下表判断题材与格式，再把对应文件**全文打开**后才动手。不要凭记忆写剧本，不要只读根目录 `SKILL.md` 就开工，不要把一个格式的规则套到另一个格式。

## 第一步：解说规则（所有格式共用，先读）

写任何剧本、改任何解说之前，先全文打开 `narration-writing/SKILL.md`（本地 `~/workspace/custom-skills/narration_writing/SKILL.md`）。

- 解说怎么写只以它为准，格式文件不复述、不另立解说条文；冲突时以它为准。
- 硬标准是宇宙意义视频（《如果没有人思考，宇宙的意义是什么》）的解说稿写法：第一句点题、每句完整语法主谓宾齐全、禁止压缩口号、逐句朗读自检、结论克制、比喻划边界、先纠误解再定义、连接词显式推理、大问题分层拆开逐个答。所有解说规则都要跟那条视频做的一样才行（用户 2026-12-26）。
- 长短版剧本分别交付用户审阅后才渲染；视频未经用户明确同意不新建、不重做、不修复、不续做。

## 第二步：按题材选格式，读对应文件

| 题材 | 格式 | 先读文件（全文） |
| --- | --- | --- |
| 物理、数学、概念、推理、智慧与意识 | 黑板粉笔，横屏 16:9 | 根目录 `SKILL.md` + `blackboard-detail.md` |
| 碳基生命一集及同线黑板片 | 黑板（专属规则） | `blackboard-explainer/SKILL.md`（原样保留，不与 `blackboard-detail.md` 合并） |
| 历史、疆域、地理随时间变化 | 地图 + 时间轴 | 根目录 `SKILL.md` + `production-lessons-detail.md` 的 Map and timeline checks；无声地图时间轴（中国五千年那种）另读独立 skill `map_timeline_history_video`（本地 `~/workspace/custom-skills/map_timeline_history_video/SKILL.md`，仓库 a125477365/map-timeline-history-video），有解说的历史片仍走根目录 |
| 太空旅程、路线飞行、回望天体 | 3D 飞行片 | `flight-films-detail.md` |
| 可观测宇宙一镜到底飞行 | SpaceEngine 独立制作 | `observable-universe-flight/SKILL.md`（独立 skill，规则不与根目录互套、不互相覆盖） |
| 机器、车辆、工程系统、内部结构 | 拆解 3D 动画（明示动画，不追照片级） | `teardown-3d-detail.md` |
| 发射、回收等真实事件 | 真实源视频主线 + 公式数据叠加 | `real-event-detail.md` |

格式之间互不套用（用户 2026-12-13）：黑板规则只用于黑板片，飞行规则只用于飞行片，拆解与真实事件同理。共享的只有解说（`narration-writing/`）、声音、无背景音乐、字幕、封面与上传清单。

## 第三步：跨格式文件，按阶段读

| 阶段 | 读文件 |
| --- | --- |
| 查证、数字、公式、主题与系列钩子、剧本先行 | `research-and-formula-detail.md` |
| 渲染、配音合成、字幕、拼接、编码、制作教训 | `production-lessons-detail.md` |
| 标题、封面、合集、定时、多平台发布、上传清单 | `publishing-detail.md` |
| 章节/集数标注（横屏第几章或横屏全集、竖屏第几集含标题封面）与竖屏安全区（刘海、抖音按钮、底部文案） | `blackboard-explainer/SKILL.md`「章节/集数标注与竖屏安全区」节，科普通用，所有格式渲染与验收前读 |
| 学习好视频、更新同步本 skill、推送读回 | `skill-maintenance-detail.md` |
| 黑板底图样式 | `assets/`（纯黑板背景纹理，无图线无文字，不是封面不是成片帧） |

## 仓库结构（五个 skill，先认清再下载更新）

1. `master-skill/`（本文件）：总路由入口，只管去哪学规则，不写具体规则。
2. 仓库根目录：Vibe 科普主 skill，`SKILL.md` + 各格式 detail 文件。
3. `narration-writing/`：所有格式共用的解说 skill，宇宙意义范本标准。
4. `blackboard-explainer/`：碳基生命专属黑板 skill，原样保留不合并。
5. `observable-universe-flight/`：宇宙飞行独立 skill，不覆盖根目录、根目录也不覆盖它。

下载、更新、安装任何 skill 前，先按名字、标题、路径认清是哪一个；仓库最新提交可能属于另一个 skill。先 pull、只改自己的文件、推完读回核对；凭证、密码、服务器地址永不进本仓库。

## 执行顺序（一句话版）

读本文件 → 全文读 `narration-writing/` → 按题材全文读对应格式文件 → 按阶段读跨格式文件 → 出长短剧本给用户审 → 用户同意后才渲染 → 自验收（逐帧、字幕时序、完整听一遍）→ 发布走 `publishing-detail.md` 清单并后台回读。
