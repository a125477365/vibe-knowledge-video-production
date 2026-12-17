param([string]$Only='')
if(-not $Only -and (Test-Path '<WORKDIR>\batch_v7_only.txt')){ $Only=(Get-Content '<WORKDIR>\batch_v7_only.txt' -Raw).Trim() }
$ProgressPreference='SilentlyContinue'
# label, script, record Dur = T+4 tail (spline = 8 preroll + T + 4 tail;
# record discards 192 preroll frames, encodes Dur; compose trims to T)
$units=@(
 @('earth','v7_earth.se',46),
 @('mars','v7_mars.se',61),
 @('jupiter','v7_jupiter.se',61),
 @('saturn','v7_saturn.se',61),
 @('uranus','v7_uranus.se',61),
 @('neptune','v7_neptune.se',61),
 @('pluto','v7_pluto.se',61),
 @('solar_lookback','v7_solar_lookback.se',49),
 @('proxima','v7_proxima.se',44),
 @('orion','v7_orion.se',44),
 @('horsehead','v7_horsehead.se',44),
 @('lagoon','v7_lagoon.se',44),
 @('eagle','v7_eagle.se',44),
 @('omega','v7_omega.se',44),
 @('galcenter','v7_galcenter.se',44),
 @('mw_recede','v7_mw_recede.se',74),
 @('universe_recede','v7_universe_recede.se',114)
)
New-Item -ItemType Directory -Force '<WORKDIR>\fullv7' | Out-Null
$log='<WORKDIR>\fullv7\record_v7_log.txt'
Add-Content $log "BATCH_V7_START only=$Only $(Get-Date -Format HH:mm:ss)"
foreach($u in $units){
  if($Only -and ($Only.Split(',') -notcontains $u[0])){ continue }
  $wait=0
  while((Get-ScheduledTask MuseRecV7).State -eq 'Running' -and $wait -lt 1800){ Start-Sleep 10; $wait+=10 }
  [IO.File]::WriteAllText('<WORKDIR>\rec_v7_mode.txt',"$($u[0]):$($u[1]):$($u[2])")
  Start-ScheduledTask MuseRecV7
  Start-Sleep 15
  $wait=0
  while((Get-ScheduledTask MuseRecV7).State -eq 'Running' -and $wait -lt 1800){ Start-Sleep 10; $wait+=10 }
  if((Get-ScheduledTask MuseRecV7).State -eq 'Running'){ Add-Content $log "BATCH_TIMEOUT $($u[0])" }
  Add-Content $log "BATCH_NEXT $($u[0]) $(Get-Date -Format HH:mm:ss)"
}
Add-Content $log "BATCH_V7_DONE $(Get-Date -Format HH:mm:ss)"
Get-ChildItem '<WORKDIR>\fullv7\*.mp4' | ForEach-Object { Add-Content $log "MP4 $($_.Name) $($_.Length)" }
