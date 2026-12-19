# Voyager 2026 addon probe (2026-12-19)

Game has no built-in Voyager (searched all data/*.pak catalogs/models: only generic ship models, Apollo Eagle).
Custom addon works: Spacecraft objects with state-vector Orbit.

- catalogs/planets/Voyager2026.sc — install to addons/museflight/catalogs/planets/ (or pak), restart game.
- Positions: NASA/JPL Horizons 2026-12-19 00:00 TDB, Sun-centred ecliptic J2000.
  - Voyager 1: 172.69 AU, lon 256.79°, lat +35.16°, speed 16.92 km/s, heading lat +35.53°
  - Voyager 2: 144.77 AU, lon 290.73°, lat -38.55°, speed 15.26 km/s, heading lat -47.85°
  - Neither is in ecliptic plane. V2 position lat -38.5°, velocity direction -47.8°.
- Trick for mixed dates: Orbit Time = JD 2445059.5 (flight freeze epoch),
  Position/Velocity = 2026 state vectors. Planets stay at the frozen epoch, Voyagers sit at 2026 places.
  Do not mention the freeze year in picture, narration, subtitles, descriptions or publish info (user rule).
  SE state-vector axes = (Horizons X, Z, -Y), metres and m/s (validated vs catalog Venus example).
- Display: Set ShowOrbitsShips true + ShowLabelsShips true; Chinese names via Waypoint Parent "Voyager 1/2".
  Overview screenshot samples/voy_overview.jpg: purple hyperbolic orbit lines + 旅行者1号/2号 labels, green planet/dwarf orbits centre.
- Close-up samples/voy_close.jpg / voy_close2.jpg: info panel 航天器 Voyager 1, ship speed 16.91 km/s (matches Horizons),
  but Probe.sss model (295 m) invisible at 442 m — sunlight at 173 AU is ~1/30000 of Earth, model renders black.
  Flyby visual = orbit line + name label + dot unless custom emissive/exaggerated model is made (user decision).
- Probe scripts: scripts/probe_voyager_overview.se (600 AU static spline), probe_voyager_close.se (Goto Voyager 1 DistRad 3).
- Windows: addon+scripts uploaded to addons/museflight/, game restarted, planetarium entered, probes triggered. D: free ~17.0 GB.
- Trajectory implication: Pluto (30 AU) -> Voyager 1 (173 AU, 2026 position) is outward continuous, no backtracking.
  Solar lookback start moves to ~173 AU north of ecliptic; lookback distance curve/labels/HUD nav need redesign.
  Voyager 2 opposite side south; showing both in one lookback frame needs wide pull-back (overview at 600 AU works).
