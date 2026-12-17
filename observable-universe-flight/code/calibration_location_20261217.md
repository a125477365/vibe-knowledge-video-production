# Location-export calibration 2026-12-17

## Breakthrough
- Restarted SpaceEngine via desktop scheduled task, clearing script queue.
- Locations dialog buttons were off-screen due GUI scale/DPI. Fix in script:
  `Set GUIScaleDPI false`, `Set GUIScale 150`.
- `ShowDialog "Locations" { Tab "user" Mode "save" }`, click 保存 appends to
  `C:\Users\<USER>\Documents\Cosmographic\SpaceEngine\save\places-user.cfg`.
  (Modal Add -> 当前位置 click did not add; save mode works.)
- Missing `StereoSpline "Catmull-Rom"` caused SplinePath parameter error.

## Pos decoding
`Pos` component = signed hex integer / 2^80, parsecs, barycentric solar-system frame.
Mars centre, Earth/Jupiter/Sol centres and +X/+Y/+Z 1 AU axis probes for
Sol/Earth/Mars/Jupiter all measured (`loc_measurements.json`):
- Every axis delta is exactly (1,0,0)/(0,1,0)/(0,0,1) AU with FollowQuat identity.
- So spline pos frame = location Pos frame, no per-Body rotation.
- Centres rel Sol (km): Earth (-2.43014326e7,-1.05373210e7,-1.47075410e8),
  Mars (-4.26597048e7,-1.30481808e7,-2.40712553e8),
  Jupiter (-4.21251847e8,-1.64079414e8,-6.76580668e8).
- Design frame (x_ecl,z_ecl,-y_ecl) -> location frame (y_eq,z_eq,x_eq):
  actual = (-sin(eps)*d_y - cos(eps)*d_z, cos(eps)*d_y - sin(eps)*d_z, d_x),
  eps=23.4392811 deg. Design Kepler centres still differ 100-193k km from DE
  actual, so use measured centres, not rotated design.

## FollowQuat transform (measured)
- Body Sol, pos +X 1 AU, FQ identity, quat identity: Pos = Sol+(1,0,0) AU, Rot identity.
- FQ Ry90, quat Ry90: Pos = Sol+(0,0,1) AU, Rot identity.
- FQ Ry90, quat identity: Pos = Sol+(0,0,1) AU, Rot = Ry-90.
- FQ identity, quat Ry90: Pos = Sol+(1,0,0) AU, Rot = Ry90.
=> world pos = Body_pos + FQ^-1 * pos_data; world quat = FQ^-1 * quat_data.
Previous probes set FollowQuat = first knot quat, rotating the whole
trajectory by q0^-1 away from the planets. Fix: FollowQuat identity always,
pos/quat data in location frame rel Body centre.

## Mars short probe
Body Sol, FQ identity, camera Mars centre + sunward 60,000 km, aim Mars:
full bright Mars disk centred (desk_mars_short_loc_20261217.jpg). PASS.

## EMJ single spline
`build_emj_loc.py`: measured Earth/Mars/Jupiter centres, other planets design
rotated by exact frame rotation (Jupiter exit approx only), one SplinePath
Body Sol, FQ identity, 140.6 s, 1407 knots, cruise aim rate-limited 6 deg/s
toward live next-target bearing after exact 4 s lookback.
First recording showed Mars exiting left during lookback because rate limit
started at flyby end while desired target was still Mars; fixed by starting
rate limit at target switch (tg 22.44 / 83.20). Offset catches 0 before
Mars approach (t40) and at Jupiter approach start (t105.2).
Flyby centre-tracking quat rate up to 20.9 deg/s (approach/flyby, not cruise).
Waypoint labels render as small green dots, text unreadable: use post overlays.

## EMJ recording result
- v1: <WORKDIR>\probe_emj_loc_720p_20261217.mp4 (19,642,244 bytes)
- v2 (lookback fix): <WORKDIR>\probe_emj_loc2_720p_20261217.mp4 (23,482,280 bytes, 1280x720, 140.6 s trim from frame 192)
- Frame check v2: Earth large sunlit disk opening, waning departure; Mars
  approach centred, flyby half-lit, departure crescent with Sun entering
  frame; cruise turn smooth, Jupiter grows from point centred, flyby
  half-lit, departure dark disk shrinking with Sun glare. No target
  exit/re-entry, no teleport, no static section in sheets
  (emj_loc2_sheet/mars/end_20261217.jpg).
- Caveats: trim start frame 192 is approximate (capture start delay varies);
  waypoint label text unreadable (green dots) - post overlays needed;
  flyby tracking rate 20.9 deg/s; full film still needs measured centres
  for remaining planets/galactic targets and label/orbit overlay plan.
