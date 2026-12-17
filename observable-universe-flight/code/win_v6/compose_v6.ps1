$ProgressPreference='SilentlyContinue'
# Assemble v6: each unit shown [0, T], hard cuts, no xfade. Total 646s.
$units=@(
 @('earth',25),@('mars',36),@('jupiter',36),@('saturn',36),
 @('uranus',36),@('neptune',36),@('pluto',36),@('solar_lookback',45),
 @('proxima',35),@('orion',35),@('horsehead',30),@('lagoon',30),
 @('eagle',30),@('omega',30),@('galcenter',35),@('mw_recede',60),
 @('universe_recede',75)
)
$dir='<WORKDIR>\fullv6'; $log="$dir\compose_v6_log.txt"
function L($s){ $line="$(Get-Date -Format HH:mm:ss) $s"; Write-Output $line; Add-Content $log $line }
$list="$dir\concat_v6.txt"; Remove-Item $list -Force -ErrorAction SilentlyContinue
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
$master="$dir\observable_universe_flight_v6_4k.mp4"
ffmpeg -y -v error -f concat -safe 0 -i $list -c copy -movflags +faststart $master
L "MASTER rc=$LASTEXITCODE size=$((Get-Item $master -ErrorAction SilentlyContinue).Length)"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames -show_entries format=duration -of default=noprint_wrappers=1 $master | ForEach-Object { L $_ }
$prev="$dir\observable_universe_flight_v6_preview720p_nohud.mp4"
ffmpeg -y -v error -i $master -vf scale=1280:720 -c:v h264_nvenc -preset medium -b:v 2500k -maxrate 3500k -bufsize 7M -pix_fmt yuv420p -movflags +faststart $prev
L "PREVIEW_NOHUD rc=$LASTEXITCODE size=$((Get-Item $prev -ErrorAction SilentlyContinue).Length)"
L "COMPOSE_V6_DONE"
