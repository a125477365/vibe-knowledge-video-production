$ProgressPreference='SilentlyContinue'
# Assemble v7: each unit shown [0, T], hard cuts, no xfade. Total 889s.
$units=@(
 @('earth',42),
 @('mars',57),
 @('jupiter',57),
 @('saturn',57),
 @('uranus',57),
 @('neptune',57),
 @('pluto',57),
 @('solar_lookback',45),
 @('proxima',40),
 @('orion',40),
 @('horsehead',40),
 @('lagoon',40),
 @('eagle',40),
 @('omega',40),
 @('galcenter',40),
 @('mw_recede',70),
 @('universe_recede',110)
)
$dir='<WORKDIR>\fullv7'; $log="$dir\compose_v7_log.txt"
function L($s){ $line="$(Get-Date -Format HH:mm:ss) $s"; Write-Output $line; Add-Content $log $line }
$list="$dir\concat_v7.txt"; Remove-Item $list -Force -ErrorAction SilentlyContinue
$total=0
foreach($u in $units){
  $label=$u[0]; $dur=$u[1]; $total+=$dur
  $src="$dir\$label.mp4"
  if(-not (Test-Path $src)){ L "MISSING $label"; exit 1 }
  $sd=[double](ffprobe -v error -show_entries format=duration -of csv=p=0 $src)
  if($sd -lt ($dur-0.1)){ L "SHORT $label srcdur=$sd need=$dur"; exit 1 }
  $out="$dir\trim_$label.mp4"
  ffmpeg -y -v error -i $src -t $dur -frames:v ([int]($dur*24)) -c:v h264_nvenc -preset medium -b:v 35M -maxrate 45M -bufsize 90M -pix_fmt yuv420p -r 24 $out
  L "TRIM $label dur=$dur srcdur=$sd size=$((Get-Item $out -ErrorAction SilentlyContinue).Length)"
  Add-Content $list ("file '" + ($dir -replace '\\','/') + "/trim_$label.mp4'")
}
L "TOTAL_DUR $total"
$master="$dir\observable_universe_flight_v7_4k.mp4"
ffmpeg -y -v error -f concat -safe 0 -i $list -c copy -movflags +faststart $master
L "MASTER rc=$LASTEXITCODE size=$((Get-Item $master -ErrorAction SilentlyContinue).Length)"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames -show_entries format=duration -of default=noprint_wrappers=1 $master | ForEach-Object { L $_ }
$prev="$dir\observable_universe_flight_v7_preview720p_nohud.mp4"
ffmpeg -y -v error -i $master -vf scale=1280:720 -c:v h264_nvenc -preset medium -b:v 2500k -maxrate 3500k -bufsize 7M -pix_fmt yuv420p -movflags +faststart $prev
L "PREVIEW_NOHUD rc=$LASTEXITCODE size=$((Get-Item $prev -ErrorAction SilentlyContinue).Length)"
L "COMPOSE_V7_DONE"
