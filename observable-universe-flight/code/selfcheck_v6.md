# 宇宙飞行 v6 录制前自查（2026-12-15）

设计依据：script/trajectory_solar_design_v1.md（含“时间与实时速度定版”646秒17段、无月球段）
+ film/trajectory_solar_v27.png / trajectory_galaxy_v3.png / trajectory_universe_v8.png。

## 逐项核对
1. 轨迹与定版图：太阳系行星切线进/切线出、交替进入（mars+ jupiter- saturn+ uranus- neptune+ pluto-）、
   绕约110°（phi45°→155°）到背阳面斜侧、太阳自然入画；银河系目标直线飞掠不绕；
   宇宙段回望银河系远离、三星系同框（mw_recede 含银河系/大麦哲伦云/小麦哲伦云/仙女座 waypoint）、
   到边界成点。数值审计：切线接缝方向差0.13°、速度比≈1.0；行星弧末偏轴10°、太阳偏轴15°同框。
2. 无月球段：gen_v6.py 已删 moon unit，se_v6/ 无 moon.se，manifest/timeline 无 moon，
   Windows 脚本目录 v6_*.se 共17个（v6_moon.se 已删），batch/compose 无 moon，HUD 无 moon。
   地球出发直接去火星（earth waypoint 改火星）。
3. 每段时长写进 .se：SplinePath Duration=T+12（8秒 preroll+T+4秒 tail），Wait 同值；
   earth25 mars/jupiter/saturn/uranus/neptune/pluto各36 solar_lookback45 proxima35 orion35
   horsehead/lagoon/eagle/omega各30 galcenter35 mw_recede60 universe_recede75，总646秒17段。
   起始时刻 0/25/61/97/133/169/205/241/286/321/356/386/416/446/476/511/571。
4. 速度曲线写进 .se：样条节点每0.2秒一个，位置由 pos(t) 决定，节点疏密即速度。
   行星：接近先加速（m0=1.2，火星 t0 2.45万→t2 2.69万 km/s）再减速到绕行速度（约0.2万 km/s
   近目标放慢），离开加速（火星末6.71万 km/s）；状态 加速接近→减速接近→切线绕行→加速离开。
   地球/回望/远离段单调加速；星云飞掠 sinh 剖面最近点最慢（减速接近→飞掠→加速离开）。
   全程速度>0无停顿。
5. 镜头转向写进 .se：旋转节点四元数每0.2秒，aim(t) 决定。太阳系对准行星中心
   （离开段太阳混合 f≤0.40，行星偏轴≤24.2°仍在画面，水平半FOV约36°）；
   银河系飞掠对准目标中心（aimdev=0）；宇宙段回望银河系（aimdev=0）。
   旋转角速度峰值：行星28.7°/s@接近末，飞掠21.7–25.3°/s@最近点，回望段约0；全段≤28.7°/s<30°/s，
   无甩镜跳变（段内航向转向已删，转向压缩在段界硬切，见瑕疵）。
6. 固定历元：每段脚本头 Date "1982.03.31 00:00:00" + TimeScale 0。
7. 段界连续：段内切线接缝连续（见1）；段界为硬切，位置/背景/速度数值有跳变（尺度压缩固有，
   如冥王星末2.35万 km/s→出太阳系回望首1.75亿 km/s），列瑕疵不掩盖。
8. HUD与脚本同源：timeline_v6.json 逐秒速度/距目标由 .se 样条节点中心差分计算
   （gen_v6.py knot_speed_dist），非另算；HUD读 timeline，太阳系内公里/小时、
   超光速“光速的X倍”不用c，状态与画面一致，距地球终点465亿光年。
9. 导航小窗两级：太阳系段显太阳系位置，银河系段显银河系位置，
   universe_recede nav=off 出银河系撤掉（数值核实 ship_xy=None）。
10. 标签：批量标签全关只留 waypoint 中文名（v5实录定版，防叠字）；
    星云段 DSO 抑制背景、mw_recede 防过曝参数、proxima/回望眩光参数按 v5 定版。

## 已知瑕疵（录制前已知，交付时如实列）
- 段界硬切跳变（位置/背景/HUD速度数值），直线中点转向压缩在切点。
- 录制时序：SE样条按墙钟播放，4K渲染帧率<24时画面事件提前于设计时刻
  （火星半亮设计t≈16.7s、实录约t6s），HUD时刻与画面事件有偏移；已试 RealTime=false、
  TimeScale1、AVI模式（NVENC编码失败）、降画质配置，待火星验证段确认改善程度。
- universe_recede 画面尺度只到约30亿光年，HUD距地球报465亿光年（叙事距离与画面尺度不一致）。
- waypoint 名字在盘面后可能被遮挡，远距离才可读。

## 审计修复（2026-12-15 15:37 自查表后）
- 段界改为下一目标接近入口：太阳系同坐标系（日心）Bezier 巡航段，切线出弧、切线入下一接近，
  巡航中点镜头 slerp 平滑转向（回望上一颗→下一颗）；银河系巡航+飞掠、回望段同理衔接。
- 段界速度比（timeline 节点差分）：全部 1.01–1.06，无跳变。
- 镜头角速度峰值：行星28.7°/s、飞掠26.4–30.8°/s、地球12.8°/s、回望约0。
- solar_lookback 只标“太阳系”；mw_recede 去掉“太阳系”标注，保留银河系/仙女座/大小麦哲伦云。
- 巡航速度剖面 sin^8 形状，接近加速/近目标放慢/离开加速，节点疏密写进 .se。
