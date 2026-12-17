# SpaceEngine 脚本方案 v2（绕飞/标注/轨道，开机后实测顺序）

依据官方 scenario scripts 手册（spaceengine.org/manual/making-addons/scenario-scripts/，
2026-12-14 查）：Orbit/StopOrbit、Goto 参数、Track、Waypoint 标签、
LabelsSize/MarkersSize、ShowLabels*/ShowOrbits* 变量均有手册条目。
Fly 命令上一轮实测无效，不再走 Fly/按键模拟。录制用游戏内录像逐帧渲染 4K，
不许屏幕捕获。先录无解说全程给用户看镜头，再补旁白后期。

## 1. 绕飞实现（三方案，开机先小段实测 A）

方案 A（首选，手册原生）：接近段 Goto 到绕飞半径，减速段结束前接 Orbit。
```
Select Jupiter
Goto { Time 20 AccelTime 2 DriftTime 12 DecelTime 6 DistRad 6 Center true }
Wait 19.0
Orbit { AngularSpeed 45 FadeTime 2 Func "Cubic" }   // 45°/s × 16s = 两圈
Wait 16
StopOrbit { FadeTime 1.5 Func "Cubic" }
Select Saturn
Goto { Time 20 AccelTime 3 DriftTime 15 DecelTime 2 DistRad 6 Center true }
```
风险：Goto 未走完时 Orbit 是否接管、StopOrbit 后 Goto 是否平滑加速、
Orbit 期间相机朝向（手册：天体在画面静止，背景转动，正合绕飞拍）。
实测验收：木星段抽帧，接近长大→绕两圈背景转动→回眸缩小，全程无静止帧，
占屏 1/3–1/2。FadeTime 做速度衔接，HUD 按同一剖面实算。

方案 B（A 不通时）：Waypoint 切线点链。在目标周围布 8 个极坐标 waypoint
（StaticPosPolar 绑父天体），连续 Goto 切线点、每点提前改向，拼出绕圈。
缺点：半径/朝向要逐点调，圈形可能不圆。

方案 C（最后备选）：SplinePath 相机样条（手册有 PlaySplinePath，PRO 路径编辑器
可录手动飞行）。涉及 PRO 许可决策，不到万不得已不用。

回眸拍：离开段 Goto 下一目标的同时 `Select 上一天体 / Track` 锁朝向，
天体缩到约 5% 后 `Untrack` + `Select 下一目标 / Center { Time 2.5 }` 转向前方。
注意上一轮教训：Goto 期间 Unselect 会取消飞行；Track 与 Goto 并行需实测不打架。

地月段（点8）：Goto 月球 DistRad 大半径掠过 + Track Earth 全程锁地球，
月球自边缘入画；或 Goto 切线 waypoint。实测二选一，验收：地球全程在画、月球入画、
不停、时长约 14 秒。

## 2. 标注与轨道实测清单（点1、点8）

1. `Set LabelsSize 1.4`（1.2/1.4/1.6 三档截图比），`Set MarkersSize` 同步，
   `LabelsPosPlanet/LabelsPosDSO` 各档看标签位置。4K 内录帧上验收可读性。
2. 中文 waypoint 标签：`Waypoint "木星" { Parent "Jupiter" Label true
   LabelColor (1 0.3 0.3 1) FadeRangeKm (...) LabelFadeRangeKm (...) }`，
   验证：标签跟随天体、近距离淡出远距离淡入、与英文目录标签二选一不重叠
   （关 ShowLabelsPlanets 只留 waypoint 中文名，或反之）。
3. 只红下一个轨道：手册无单天体轨道开关。依次实测：
   ① Select 目标后其轨道是否高亮；② ShowOrbitsPlanets true +
   OrbitMajorThickness 最细 + 皮肤配置压暗轨道色 + 红色 waypoint 标签突出目标；
   ③ 仅接近拍开轨道。皮肤文件在 data/textures/common/skins.pak，轨道/标签颜色可改。
4. 全貌拍：回眸太阳系时 `Set ShowOrbitsPlanets true` 全轨道打开，
   拍完关；银河系回眸时 waypoint 标太阳系位置光点+名字。

## 3. 录制流程（用户开机后）

1. 独占 agent 操作 Windows，截图确认桌面/Steam 对话框并自行处理，只在需用户登录时点名。
2. 木星绕飞小段实测（方案 A）+ 标注三档截图，先发用户看镜头语法对不对。
3. 通过后按 flight_design_v2.md 分段表录无解说全程（内录 4K 帧序列），
   分四段录、四段取回，抽帧核：无停止、绕飞两圈、回眸缩小、标注可读、三星系同框。
4. 无解说版发用户审；确认后按 narration_sync_v2.md 配音对位，
   后期叠 HUD（速度剖面实算）+双导航图+字幕，loudnorm 实测 -16 LUFS/TP≤-1。
5. 发布前定 PRO 商用许可；上传走路由器通道八项清单+缩略图亲眼核。

## 4. HUD/导航图后期数据

每腿记录：起止天体、真实距离、接近/绕飞/离开三拍时长、绕飞半径与角速度。
HUD 速度曲线由 Goto 的 Accel/Drift/Decel 剖面 + 绕飞切线速度 v=ωr 拼出，
与脚本参数同源生成，禁止手写档位。导航图红点位置按同一时间轴插值。
