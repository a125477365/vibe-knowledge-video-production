param([string]$Only='')
if(-not $Only -and (Test-Path '<WORKDIR>\batch_v6_only.txt')){ $Only=(Get-Content '<WORKDIR>\batch_v6_only.txt' -Raw).Trim() }
$ProgressPreference='SilentlyContinue'
# label, script, record Dur = T+4 tail (spline = 8 preroll + T + 4 tail;
# record discards 192 preroll frames, encodes Dur; compose trims to T)
$units=@(
 @('earth','v6_earth.se',29),
 @('mars','v6_mars.se',40),
 @('jupiter','v6_jupiter.se',40),
 @('saturn','v6_saturn.se',40),
 @('uranus','v6_uranus.se',40),
 @('neptune','v6_neptune.se',40),
 @('pluto','v6_pluto.se',40),
 @('solar_lookback','v6_solar_lookback.se',49),
 @('proxima','v6_proxima.se',39),
 @('orion','v6_orion.se',39),
 @('horsehead','v6_horsehead.se',34),
 @('lagoon','v6_lagoon.se',34),
 @('eagle','v6_eagle.se',34),
 @('omega','v6_omega.se',34),
 @('galcenter','v6_galcenter.se',39),
 @('mw_recede','v6_mw_recede.se',64),
 @('universe_recede','v6_universe_recede.se',79)
)
New-Item -ItemType Directory -Force '<WORKDIR>\fullv6' | Out-Null
$log='<WORKDIR>\fullv6\record_v6_log.txt'
Add-Content $log "BATCH_V6_START only=$Only $(Get-Date -Format HH:mm:ss)"
foreach($u in $units){
  if($Only -and ($Only.Split(',') -notcontains $u[0])){ continue }
  $wait=0
  while((Get-ScheduledTask MuseRecV6).State -eq 'Running' -and $wait -lt 1800){ Start-Sleep 10; $wait+=10 }
  [IO.File]::WriteAllText('<WORKDIR>\rec_v6_mode.txt',"$($u[0]):$($u[1]):$($u[2])")
  Start-ScheduledTask MuseRecV6
  Start-Sleep 15
  $wait=0
  while((Get-ScheduledTask MuseRecV6).State -eq 'Running' -and $wait -lt 1800){ Start-Sleep 10; $wait+=10 }
  if((Get-ScheduledTask MuseRecV6).State -eq 'Running'){ Add-Content $log "BATCH_TIMEOUT $($u[0])" }
  Add-Content $log "BATCH_NEXT $($u[0]) $(Get-Date -Format HH:mm:ss)"
}
Add-Content $log "BATCH_V6_DONE $(Get-Date -Format HH:mm:ss)"
Get-ChildItem '<WORKDIR>\fullv6\*.mp4' | ForEach-Object { Add-Content $log "MP4 $($_.Name) $($_.Length)" }
