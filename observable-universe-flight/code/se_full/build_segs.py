import json,os
base=os.path.expanduser('~/workspace/vibe-knowledge/observable-universe-flight')
tim=json.load(open(f'{base}/script/segment_timings.json'))
end={s['id']:s['end'] for s in tim['segments']}
# (target, arrival_end_key or abs time, DistRad, lookback_prev_seconds)
legs=[
 ("Moon",end['moon_flyby'],5.5,10),
 ("Mars",end['mars_belt'],6,4),
 ("Jupiter",end['jupiter'],6,4),
 ("Saturn",end['saturn'],6,4),
 ("Uranus",end['uranus'],6,4),
 ("Neptune",end['neptune'],6,4),
 ("Pluto",end['kuiper_heliopause'],5.5,4),
 ("Proxima",end['proxima'],6,14),   # long Sun lookback during Oort+Proxima leg start handled below
 ("M 42",end['orion_nebula'],5,4),
 ("Horsehead Nebula",end['horsehead'],5,4),
 ("M 8",end['lagoon'],5,4),
 ("M 16",end['eagle_pillars'],5,4),
 ("NGC 5139",end['omega_centauri'],5,4),
 ("Milky Way Central Black Hole",end['galactic_center'],5,4),
 ("LMC",end['lmc'],5,8),
 ("SMC",end['smc'],5,4),
 ("M 31",end['andromeda'],5,4),
 ("M 33",end['triangulum'],5,4),
 ("M 31",end['local_group'],12,4),
 ("M 87",end['virgo_m87'],5,4),
 ("Milky Way",end['laniakea'],25,4),
 ("Milky Way",613.91,60,4),
]
# segment boundaries by leg index: seg1 legs0-2 (to Jupiter), seg2 3-6(+proxima leg start? keep whole leg in seg3)
# Instead split at leg boundaries: seg1 end Jupiter 135.5, seg2 end Pluto 223.8, seg3 end MWCBH 428.4, seg4 rest.
# Oort lookback is inside Proxima leg (223.8-263): Track Sun first 15s.
bounds=[3,7,14,len(legs)]
header="""Set QualityPreset 1
StartTime
TimeScale 1
PauseMusic
FOV 45
MoveMode 2
Set HideCursor true
HideAllDialogs
HideAllToolbars
Hide SelPointer
Hide Markers
Hide Vectors
Set OrbitTrailsLength 0
"""
for v in ["Planets","Moons","DwarfPlanets","DwarfMoons","Asteroids","Comets","Suns","Barycenters","Ships"]:
    header+=f"Set ShowOrbits{v} false\n"
for v in ["Planets","Moons","Suns","Nebulae","Galaxies","Clusters","Stars"]:
    header+=f"Set ShowLabels{v} true\n"
prev="Earth"; tprev=0.0; start_idx=0
for si,b in enumerate(bounds,1):
    out=[header]
    if si==1:
        out.append('Select Earth\nGoto { Time 0 DistRad 5.5 }\nWait 0.5\nHideAllDialogs\nHideAllToolbars\nHide SelPointer\n')
        tprev=0.5
    for i in range(start_idx,b):
        target,arr,dr,lb=legs[i]
        dur=arr-tprev
        look = "Sun" if target=="Proxima" else prev
        if target=="Milky Way" and prev=="M 87": look="M 87"
        q=lambda n:f'"{n}"' if ' ' in n else n
        out.append(f"// leg {prev} -> {target} arrive {arr:.1f}s dur {dur:.1f}s")
        out.append(f"Select {q(look)}\nTrack")
        out.append(f"Select {q(target)}\nGoto {{ Time {dur+1:.2f} AccelTime 1 DriftTime {dur-1:.2f} DecelTime 1 DistRad {dr} Center false }}")
        out.append("Unselect")
        out.append(f"Wait {lb}")
        out.append(f"Untrack\nSelect {q(target)}\nCenter {{ Time 2.5 }}\nWait 2.5\nUnselect\nHideAllDialogs\nHideAllToolbars\nHide SelPointer")
        rest=dur-lb-2.5
        out.append(f"Wait {rest:.2f}")
        prev=target; tprev=arr
    # outro: keep flying to next leg target is in next segment; recording stops at boundary, next segment starts mid-leg?
    # NOTE: segments recorded separately; next segment script must teleport-start at prev body DistRad and continue.
    open(f'{base}/script/se_full/seg{si}_flyby.se','w').write("\n".join(out)+"\n")
    print(si,'end',tprev,'prev',prev)
    start_idx=b
    # for next segment, insert start teleport at prev
    # handled by prepending in next loop via header hack:
    header2=header+f'Select "{prev}"\n' if ' ' in prev else header+f'Select {prev}\n'
    header=header2+f'Goto {{ Time 0 DistRad 6 }}\nWait 0.5\nHideAllDialogs\nHideAllToolbars\nHide SelPointer\n'
    tprev+=0.5
