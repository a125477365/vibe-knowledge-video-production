$ProgressPreference='SilentlyContinue'
# Assemble v5 aligned edit: unit shown [ss_in, ss_in+compose_dur], hard cuts, no xfade.
# ss_in = previous unit tail_out (turn completes in previous tail). Total 960s.
$units=@(
 @('earth',0,40),
 @('moon',10,38),
 @('mars',8,60),
 @('jupiter',8,65),
 @('saturn',8,60),
 @('uranus',8,45),
 @('neptune',8,40),
 @('pluto',8,30),
 @('solar_lookback',8,69),
 @('proxima',12,41),
 @('orion',8,50),
 @('horsehead',8,45),
 @('lagoon',8,45),
 @('eagle',8,45),
 @('omega',8,40),
 @('galcenter',8,36),
 @('mw_three',9,81),
 @('local_group',0,30),
 @('m87',0,49),
 @('crossing_boundary',9,51)
)
$dir='<WORKDIR>\fullv5'; $log="$dir\compose_v5_log.txt"
function L($s){ $line="$(Get-Date -Format HH:mm:ss) $s"; Write-Output $line; Add-Content $log $line }
$list="$dir\concat_v5.txt"; Remove-Item $list -Force -ErrorAction SilentlyContinue
$total=0
foreach($u in $units){
  $label=$u[0]; $ss=$u[1]; $dur=$u[2]; $total+=$dur
  $src="$dir\$label.mp4"
  if(-not (Test-Path $src)){ L "MISSING $label"; exit 1 }
  $sd=[double](ffprobe -v error -show_entries format=duration -of csv=p=0 $src)
  if($sd -lt ($ss+$dur-0.1)){ L "SHORT $label srcdur=$sd need=$($ss+$dur)"; exit 1 }
  $out="$dir\trim_$label.mp4"
  ffmpeg -y -v error -ss $ss -i $src -t $dur -frames:v ([int]($dur*24)) -c:v h264_nvenc -preset medium -b:v 35M -maxrate 45M -bufsize 90M -pix_fmt yuv420p -r 24 $out
  L "TRIM $label ss=$ss dur=$dur srcdur=$sd size=$((Get-Item $out -ErrorAction SilentlyContinue).Length)"
  Add-Content $list ("file '" + ($dir -replace '\\','/') + "/trim_$label.mp4'")
}
L "TOTAL_DUR $total"
$master="$dir\observable_universe_flight_v5_4k.mp4"
ffmpeg -y -v error -f concat -safe 0 -i $list -c copy -movflags +faststart $master
L "MASTER rc=$LASTEXITCODE size=$((Get-Item $master -ErrorAction SilentlyContinue).Length)"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames -show_entries format=duration -of default=noprint_wrappers=1 $master | ForEach-Object { L $_ }
$prev="$dir\observable_universe_flight_v5_preview720p_nohud.mp4"
ffmpeg -y -v error -i $master -vf scale=1280:720 -c:v h264_nvenc -preset medium -b:v 2500k -maxrate 3500k -bufsize 7M -pix_fmt yuv420p -movflags +faststart $prev
L "PREVIEW_NOHUD rc=$LASTEXITCODE size=$((Get-Item $prev -ErrorAction SilentlyContinue).Length)"
L "COMPOSE_V5_DONE"
