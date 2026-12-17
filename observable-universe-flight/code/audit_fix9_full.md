# fix9 全脚本审计 2026-12-17
- 地球: t12近距离亮面出发(删远距离接近), 接缝火星quat跳变0.28deg, 火星光点渐大, 探针抽帧连续
- 18段接缝quat跳变全部<0.6deg(逐段见脚本审计输出), 无瞬移
- 曝光: 默认 ExposureComp 0 / DSO 1, 全片只设一次, 无接缝重设
- 天体: Galaxy/Nebula/Cluster MagnLimit 10, Star 8, 全类型本体打开
- 标签: 批量标签关防叠字, waypoint最小集, 太阳系回望7:18后只留太阳系, 宇宙段只留银河系
- 轨道: 太阳系内关, 回望开行星轨道, 出太阳系关
- 探针: earth/solar/nebula_mw/universe 四组抽帧合格
- 全程: onetake_fix9.se 908.03s, 一条脚本背靠背样条零拼接
