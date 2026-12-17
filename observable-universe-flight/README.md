# Observable Universe Flight

遨游宇宙一镜到底（SpaceEngine 单样条）通用 skill + 全部生成代码。

- 入口：`SKILL.md`（自包含：前置条件、完整流程、命令、参数表、验收、故障排查）
- 代码：`code/`（632 个文本文件：106 py、397 se、73 json、38 md、9 ps1 等）
- 主生成器：`code/build_full_single_v4.py`，已在脱敏副本实跑验证
  （1214 秒、12141 knots、相邻四元数点积 0.999692、巡航末端偏移 0°）
- 依赖：`requirements.txt` + SpaceEngine + ffmpeg；银河导航底图按 SKILL.md §1 下载
- 未过关：远段暗段与宇宙结尾整宇宙占满画面尚未帧验证通过，见 SKILL.md §0/§11

脱敏：服务器 IP、账号、本机绝对路径已替换为占位符；
日志（20 个 .log）、桌面截图 jpg、__pycache__/.pyc 未入库。
