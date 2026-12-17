# 宇宙飞行 v8 QC（2026-12-16）

## 成品
- 4K 母版：Windows `<WORKDIR>\fullv8\observable_universe_flight_v8_4k.mp4`，3840×2160，24fps，21774 帧，907.25 秒，2,966,707,303 字节。
- 720p 无 HUD：Windows `<WORKDIR>\fullv8\observable_universe_flight_v8_preview720p_nohud.mp4`，1280×720，907.25 秒，252,606,856 字节。
- 720p HUD 预览：Windows `<WORKDIR>\fullv8\observable_universe_flight_v8_preview720p_hud_20261216.mp4`，21768 帧，907.0 秒，111,616,473 字节；副本在路由器 `/mnt/download/v8_preview_hud.mp4`。
- 未发布。Google Drive 未上传成功：本地 VM 经出口代理拉 106MB 预览实测约 1MB/110 秒；路由器 YouTube Chrome profile 的 Google 账号为 Signed out，按规矩不在路由器输入账号密码。需使用者续期登录后上传，或其他中转。

## 探针
- solar_b：轨道线+行星名可见，太阳系逐步缩小，不再是仙女座画面，通过。
- mw_b：银河逐步缩小、星系场密集、不过曝，通过。
- uni_c：两次探针（GalaxyMagnLimit 11/DSO 1.0/曝光 -0.4 与 12/2.0/+0.8）画面均近全黑，只剩「银河系」标签；该尺度 SE 星系场为空，结尾靠 HUD 标注与解说承载，未掩盖。

## 全程
- 22 段全部录完（mars/solar_b/mw_b/uni_c 探针段复用，其余本轮录制；proxima/uni_a/uni_b 因 SSH 帧数读数失败手动收尾编码，帧数均达 need）。
- 拼接：溶解链分组 xfade 0.5 秒、硬切段裁切、concat 流复制；单滤镜全链 xfade 因缓冲/时基问题弃用，改 compose_v8b.py 分组。
- HUD：真实银河圆盘导航、出银河撤窗、速度「光速的 X 倍」不用 c、历元 1982-03-31 冻结标注；抽帧总览 film/qc_v8/qc_final_v8.jpg、结尾帧 qc_end_v8.jpg。

## 已知瑕疵
1. uni_c 及结尾画面近全黑，标注圈在 880 秒抽帧未见，整宇宙区域主要靠标签+HUD。
2. 巡航多段画面偏暗、目标光点小；HUD 速度达亿亿倍光速量级，为距离压缩真实商，解说须处理。
3. omega/solar_c/uranus 帧差 near_static_frac 0.16–0.18，uni_c 0.85，局部近静止。
4. 录制时序可能秒级偏移，解说以成片画面对齐。
