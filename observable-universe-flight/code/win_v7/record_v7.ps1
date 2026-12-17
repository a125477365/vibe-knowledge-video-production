$ProgressPreference='SilentlyContinue'
try{
$parts=(Get-Content '<WORKDIR>\rec_v7_mode.txt' -Raw).Trim().Split(':')
$Label=$parts[0]; $Script=$parts[1]; $Dur=[double]$parts[2]
$src='<WORKDIR>\se_frames_flyby'; $OutDir='<WORKDIR>\fullv7'; $log="$OutDir\record_v7_log.txt"
New-Item -ItemType Directory -Force $OutDir | Out-Null
New-Item -ItemType Directory -Force $src | Out-Null
function L($s){ $line="$(Get-Date -Format HH:mm:ss) $s"; Write-Output $line; Add-Content $log $line }
Get-ChildItem $src -File -Filter 'f*.jpg' | Remove-Item -Force
$durF=[int][math]::Round($Dur*24); $need=192+$durF+48; $window=[int](($Dur+16)*7+180)
L "START $Label script=$Script dur=$Dur window=$window"
[IO.File]::WriteAllText('<WORKDIR>\ell_v7_mode.txt',"record:${Script}:$need`:$window")
Start-ScheduledTask MuseEllV7
Start-Sleep 15
$wait=0
# proceed when frames reached even if ell task state lags (v7 earth stall:
# RECORDDONE written but record waited on task state >9min)
while($wait -lt 600){
  $fc=(Get-ChildItem $src -File -Filter 'f*.jpg' -ErrorAction SilentlyContinue).Count
  if($fc -ge $need){ L "FRAMES_REACHED $Label count=$fc wait=$wait"; break }
  if((Get-ScheduledTask MuseEllV7).State -ne 'Running' -and $wait -gt 60){ L "ELL_EXITED $Label frames=$fc wait=$wait"; break }
  Start-Sleep 5; $wait+=5
}
Start-Sleep 12
# if capture still running (frames growing), toggle it off via desktop task
$c1=(Get-ChildItem $src -File -Filter 'f*.jpg' -ErrorAction SilentlyContinue).Count
Start-Sleep 4
$c2=(Get-ChildItem $src -File -Filter 'f*.jpg' -ErrorAction SilentlyContinue).Count
if($c2 -gt $c1){
  L "CAPTURE_STILL_ON $Label $c1->$c2 toggling off"
  Start-ScheduledTask MuseStop2 -ErrorAction SilentlyContinue
  Start-Sleep 12
}
$new=Get-ChildItem $src -File -Filter 'f*.jpg' | Sort Name
if($new.Count -lt (192+$durF)){ L "FAIL $Label frames=$($new.Count) need=$(192+$durF)"; exit 1 }
$dst="$OutDir\$Label"; New-Item -ItemType Directory -Force $dst | Out-Null
Get-ChildItem $dst -File | Remove-Item -Force
# only move frames up to need+96 to avoid runaway tail filling dst
$take=$new | Select-Object -First ($need+96)
L "MOVING $Label count=$($take.Count)"
robocopy $src $dst f*.jpg /MOVE /NFL /NDL /NJH /NJS /R:2 /W:2 | Out-Null
L "MOVED $Label rc=$LASTEXITCODE dstcount=$((Get-ChildItem $dst -File -Filter 'f*.jpg').Count)"
$a=[int]$take[0].BaseName.Substring(1); $b=[int]$take[-1].BaseName.Substring(1)
L "FRAMES $Label count=$($take.Count) range=$a-$b"
$mp4="$OutDir\$Label.mp4"
ffmpeg -y -v error -framerate 24 -start_number 192 -i "$dst\f%07d.jpg" -frames:v $durF -vf scale=3840:2160 -c:v h264_nvenc -preset medium -b:v 35M -maxrate 45M -bufsize 90M -pix_fmt yuv420p -r 24 $mp4
$d=ffprobe -v error -show_entries format=duration -of csv=p=0 $mp4
$wh=ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $mp4
L "ENCODE $Label frames=$durF duration=$d size=$((Get-Item $mp4).Length) wh=$wh"
$qc=E:\miniconda3\python.exe <WORKDIR>\qc_v7.py $Label $dst 192 $durF
$qc | ForEach-Object { L $_ }
L "DONE $Label"
}catch{ Add-Content '<WORKDIR>\fullv7\record_v7_log.txt' "ERROR $($_.Exception.Message)"; throw }
