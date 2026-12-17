# 单样条可行性探针 地球-火星-木星 2026-12-17

- 脚本: script/se_v9x/probe_single_emj.se，一条 SplinePath "single_emj"，
  Body "Sol" Parent "Milky Way"，140.6s，1407 knots，位置为日心全局设计坐标(pc)。
- 生成器: script/build_single_spline_probe.py；审计 script/audit_single_emj.json。
- 坐标映射: 沿用 gen_v9 修正映射 (x_ecl, z_ecl, -y_ecl)，H 为 1982-03-31 日心位置；
  此前合并单样条失败是旧镜像映射飞向空点，不是单样条本身不可行。
- FollowQuat: 首 knot 四元数，与分段版同约定；待录制抽帧确认地球/火星/木星都在镜。
- 标签/曝光: header 只设一次，默认曝光 ExposureComp 0 / DSO 1，
  waypoint 只留太阳/地球/火星/木星。样条播放中不能定时执行 Set，
  本段不需要切换；全程若单样条，标签收敛(如只留太阳系)和曝光分级
  无法在样条内定时切换，只能全程一套标签/曝光，或接受分段。
- 镜头: 全局时间线，巡航转向朝下一目标实时方位限速 6°/s，
  偏移单调减小、接近段前追上(<1°)；接近/绕飞跟踪中心速率最高约21°/s。
  严格全程6°/s与现绕飞时长/半径不兼容：目标方位变化约17-21°/s，
  限速6会丢目标(模拟最大偏移>65°)。要严格6°/s须放慢接近/绕飞或加大绕飞半径。
- 录制状态: 待 Windows 连接恢复后录制抽帧确认。
