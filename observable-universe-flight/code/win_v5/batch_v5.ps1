param([string]$Only='')
if(-not $Only -and (Test-Path '<WORKDIR>\batch_v5_only.txt')){ $Only=(Get-Content '<WORKDIR>\batch_v5_only.txt' -Raw).Trim() }
$ProgressPreference='SilentlyContinue'
# label, script, record Dur = T+tail_out+2 (gen_v5 2026-12-15 aligned manifest)
$units=@(
 @('earth','earth.se',42),
 @('moon','moon.se',50),
 @('mars','mars.se',70),
 @('jupiter','jupiter.se',75),
 @('saturn','saturn.se',70),
 @('uranus','uranus.se',55),
 @('neptune','neptune.se',50),
 @('pluto','pluto.se',40),
 @('solar_lookback','solar_lookback.se',79),
 @('proxima','proxima.se',55),
 @('orion','orion.se',60),
 @('horsehead','horsehead.se',55),
 @('lagoon','lagoon.se',55),
 @('eagle','eagle.se',55),
 @('omega','omega.se',50),
 @('galcenter','galcenter.se',46),
 @('mw_three','mw_three.se',92),
 @('local_group','local_group.se',32),
 @('m87','m87.se',51),
 @('crossing_boundary','crossing_boundary.se',62)
)
New-Item -ItemType Directory -Force '<WORKDIR>\fullv5' | Out-Null
$log='<WORKDIR>\fullv5\record_v5_log.txt'
Add-Content $log "BATCH_V5_START only=$Only $(Get-Date -Format HH:mm:ss)"
foreach($u in $units){
  if($Only -and ($Only.Split(',') -notcontains $u[0])){ continue }
  $wait=0
  while((Get-ScheduledTask MuseRecV5).State -eq 'Running' -and $wait -lt 1800){ Start-Sleep 10; $wait+=10 }
  [IO.File]::WriteAllText('<WORKDIR>\rec_v5_mode.txt',"$($u[0]):$($u[1]):$($u[2])")
  Start-ScheduledTask MuseRecV5
  Start-Sleep 15
  $wait=0
  while((Get-ScheduledTask MuseRecV5).State -eq 'Running' -and $wait -lt 1800){ Start-Sleep 10; $wait+=10 }
  if((Get-ScheduledTask MuseRecV5).State -eq 'Running'){ Add-Content $log "BATCH_TIMEOUT $($u[0])" }
  Add-Content $log "BATCH_NEXT $($u[0]) $(Get-Date -Format HH:mm:ss)"
}
Add-Content $log "BATCH_V5_DONE $(Get-Date -Format HH:mm:ss)"
Get-ChildItem '<WORKDIR>\fullv5\*.mp4' | ForEach-Object { Add-Content $log "MP4 $($_.Name) $($_.Length)" }
