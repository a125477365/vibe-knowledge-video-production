# 校准续报 2026-12-17 下午（batch2–batch15）

结论：**不合格。火星盘面居中短探针未通过，地球-火星-木星单样条 720p 未录，无有效探针视频路径。** Windows 开着，SpaceEngine 运行中，未关机。

## 实测结果

- 静态轴测（batch2/4/12）：Body Earth/Mars/Jupiter，pos ±轴 60k/600k km，FollowQuat=q_x 时 Y/Z 轴盘面基本居中、半亮面方向与设计帧一致；FQ=q_axis 时 X/Y/Z 三轴都得到同一世界状态（向阳侧 +X 看 -X，火星信息面板距离 60000.00 km、相位 0.992）。静态小偏移下模型 actual = M·R_FQ⁻¹·design、M=R_qx 与帧面一致，FQ=q_x 时 actual≈design。
- 设计位置大偏移（batch5/6/10/13）：Body Earth/Sol，pos=设计火星相对位置 +X 60k/600k/5M km，FQ=q_x，FOV45：无火星盘面、无火星标签。StopTime/TimeScale1/TimeScale0 三种时间头结果相同，排除 TimeScale 0 为主因。
- FOV120 三轴 5M/20M（batch11/14）：火星/木星标签可见但位置与设计模型不一致；三轴背景相同（实际 aim 相同），标签位置无法用单一旋转 R + 设计相对位置拟合（最小二乘残差大）。20M x 轴：火星标签近中心水平、垂直偏移 tan≈-0.34；木星标签水平 tan≈-0.83 与设计 -0.89 接近、垂直 tan≈-0.34 与设计 +0.03 不符。
- batch15：Body Sol/Parent Milky Way 设计火星位置 +X20M 无火星标签；Body Earth/Parent Earth-Moon 与 Body Earth/Parent Sol 结果相同；Body Mars 对照 +X20M 火星标签近中心（垂直小偏移 tan≈-0.10）。Parent 名称不是主因。
- 目录轨道块已读：Earth/Mars/Jupiter AnalyticModel 为 EMB-DE/Earth-EMB-DE、Mars-DE、Jupiter-DE，Fallback Kepler 元素与设计 H 差 10–40 万 km，不足以解释数百万 km 级错位。
- 桌面截图/信息面板：录制后桌面状态停留在 meas_mars_x（距离 60000.00 km），实时脚本队列被长 Wait 阻塞，F6/ShowDialog Locations 未能打开地点导出；Screenshot 命令文件实际在 `C:\Users\<USER>\Documents\Cosmographic\SpaceEngine\screenshots\`，录制中未生成新截图。地点导出读相机相对 Body 实际坐标这条路本轮未打通。
- 上传教训：base64 分块 3000 字节会超命令行长度导致脚本文件 0 字节、触发旧队列脚本（batch13 首录实为 batch12 残段）；已改 1000 字节分块并核文件大小。

## 证据图

- film/qc_fix9/meas_batch2_sheet_20261217.jpg
- film/qc_fix9/meas_batch3_sheet_20261217.jpg
- film/qc_fix9/meas_batch4_sheet_20261217.jpg
- film/qc_fix9/meas_batch5_sheet_20261217.jpg
- film/qc_fix9/meas_batch6_sheet_20261217.jpg
- film/qc_fix9/meas_batch10_sheet_20261217.jpg
- film/qc_fix9/meas_batch11_sheet_20261217.jpg
- film/qc_fix9/meas_batch12_sheet_20261217.jpg
- film/qc_fix9/meas_batch14_sheet_20261217.jpg
- film/qc_fix9/meas_batch15_sheet_20261217.jpg

## 未解与下一步

两个未知量仍未分离：大偏移 pos 的实际变换（可能与 FollowQuat/Goto 首结点交互、或 Body 局部帧随距离/父体不同）与游戏内实际行星相对位置。静态小偏移模型不能外推到 9500 万 km 偏移。下一步仍按原报告：先打通地点导出或信息面板距离实测（清脚本队列/重启游戏后单触发、不用长 Wait），读相机相对 Body 实际坐标，逐 Body 实测局部帧；或用 Camera path editor 录已知轨迹导出 .ssp 反解 pos/quat/FollowQuat 约定。火星短探针通过前不录 EMJ 全程，不报完成。
