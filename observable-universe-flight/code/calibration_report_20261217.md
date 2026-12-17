# 单样条探针校准报告 2026-12-17

结论：不合格。地球短探针通过，火星短探针未通过，未录地球-火星-木星全程720p（按任务要求，短探针不过不录全程冒充合格）。

## 已确认根源（已修复）
- gen_v9.py 的 _T_CY=-0.17746 是约数，比 1982-03-31 00:00 UTC 晚约3.8天。
  地球黄经设计193.93°（实际约190.21°），火星/木星位置误差数百万公里。
  这是此前所有 Body Sol / Earth frame 变体只有小标签的主要原因之一，
  此前银河系/黄赤交角/轨道系/地固系候选测试全部被这个误差污染、结论作废。
- 已改为 _T_CY=-0.1775633128，并补 JPL Table 1 全部元素变化率。
  修正后：地球 r0.99894AU 黄经190.209°，火星 r1.63645AU 黄经190.429°，
  木星 r5.43974AU 黄经213.674°，地火距离95,452,728km。
- gen_v9.py 原件备份 gen_v9.py.bak_20261217。
- SpaceEngine 目录证实行星用 DE 解析模型（Mars-DE 等），开普勒近似
  火星黄经名义误差40角秒、距离25,000km，木星400角秒/600,000km，
  飞掠距离火星15.6k km、木星321k km 时仍可能偏出画面，需实测修正。

## 抽帧结果（亲眼核）
- 地球 Body Earth/Parent Sol 短探针：通过。大盘亮面、渐亏、离开连续。
  film/qc_fix9/qc_calib_a2_20261217.jpg
- 火星 Body Earth 短探针（spline t60-76）：不通过。只有绿色小标签，
  t8标签在中心左11°、t11右21°，无盘面。
  film/qc_fix9/qc_calib_mars2_20261217.jpg，crop_mars2_456.jpg
- 火星 Body Mars 短探针：盘面大且亮面可见，但偏右10-29°、t14出镜左。
  film/qc_fix9/qc_calib_marsbodymars_20261217.jpg
  说明每个 Body 的局部帧旋转不同，设计瞄准方向在游戏内被旋转。
- Body Sol/Parent Milky Way 地球短探针：不通过，无地球盘面。
  film/qc_fix9/qc_calib_c2_20261217.jpg

## 已试未通的校准（均为抽帧判定）
- pos+quat+FollowQuat 同步旋转（黄道系/赤道系/轨道系/地固系/银河系）：
  画面与未变换逐像素同标签位置——同步旋转是恒等变换，样条相对几何
  由 Body+FollowQuat 放置，改坐标系名称不改变世界轨迹。
- 只改 FollowQuat：单位四元数、Rx±90左右乘、解算R_eff(85°绕地火轴)
  的四种乘法组合，全部无火星盘面/标签消失。
- 只改 pos（R_eff逆旋转）、pos+quat（F不变）、SyncRot true、去掉Goto：
  均未通。
- 标签方向解算 R_eff 约85°绕地火轴、飞掠距离约45k km（设计15.6k），
  但据此修正 FollowQuat 未能复现，模型不成立或标记像素/FOV假设有误。

## 下一步（未做）
1. 用桌面截图读游戏内信息面板距离（帧捕获不含GUI），或用
   GotoLocation/地点导出读相机相对 Body 的实际坐标，实测 R_body，
   不要再猜旋转候选。
2. 或在 Camera path editor 手录一条已知轨迹导出 .ssp，反推
   pos/quat/FollowQuat 的实际约定，再套设计轨迹。
3. 火星盘面居中短探针通过后，再录全程EMJ 720p抽帧。

## 文件
- 修正后探针脚本 script/se_v9x/probe_single_emj.se（140.6s，未录全程）
- Earth frame 版 script/se_v9x/probe_single_emj_earthframe.se（已上传Windows）
- 校准脚本 script/se_v9x/calib_*.se，生成器 script/build_calib_*.py
- 快速录制驱动 Windows <WORKDIR>\ell_fast.py + 计划任务 MuseCalibFast
  （warmup可调，短探针28s）；本地 script/run_calib_win.py 已修旧日志误判
- 重试cron universe-flight-single-spline-probe-retry 已是禁用状态
- Windows未关机，SpaceEngine仍在运行
