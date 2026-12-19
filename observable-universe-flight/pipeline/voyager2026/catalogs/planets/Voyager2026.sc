// Voyager 1/2 placed at their 2026-12-19 heliocentric positions,
// independently of the flight script's frozen sim date.
// Trick: Orbit Time is set to the flight freeze epoch (JD 2445059.5),
// but Position/Velocity are the real 2026-12-19 state vectors
// (NASA/JPL Horizons, ecliptic J2000, Sun-centred).
// SpaceEngine state-vector axes: (X, Z, -Y) of Horizons ecliptic, metres / m/s.
// Voyager 1: 172.69 AU, ecliptic lon 256.79, lat +35.16, speed 16.92 km/s
// Voyager 2: 144.77 AU, ecliptic lon 290.73, lat -38.55, speed 15.26 km/s

Spacecraft "Voyager 1"
{
	Model          "spacecraft/default/Probe.sss"
	ParentBody     "Sun"

	Orbit
	{
		RefPlane       "Ecliptic"
		GravParam      1.32712440018e20
		Time           2445059.5
		Position       (-4.825645295723519e12 1.487658234427538e13 2.056157416730196e13)
		Velocity       (-2068.985551796791 9831.177725738929 13611.43424319955)
	}
}

Spacecraft "Voyager 2"
{
	Model          "spacecraft/default/Probe.sss"
	ParentBody     "Sun"

	Orbit
	{
		RefPlane       "Ecliptic"
		GravParam      1.32712440018e20
		Time           2445059.5
		Position       (5.996190616479791e12 -1.349666435974504e13 1.584099441994527e13)
		Velocity       (4203.518688803757 -11315.59977361648 9340.120468344146)
	}
}
