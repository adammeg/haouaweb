param([string]$Img,[string]$Points)
Add-Type -AssemblyName System.Drawing
$b=[System.Drawing.Bitmap]::FromFile($Img)
foreach($line in Get-Content $Points){ if(-not $line.Trim()){continue}
 $p=$line.Split(','); $x=[int]$p[1]; $y=[int]$p[2]; $h=@{}
 for($dx=-15;$dx -le 15;$dx+=3){ for($dy=-10;$dy -le 10;$dy+=2){ $c=$b.GetPixel($x+$dx,$y+$dy); $k="{0},{1},{2}" -f ([int]($c.R/8)*8),([int]($c.G/8)*8),([int]($c.B/8)*8); $h[$k]=1+$h[$k] } }
 $m=($h.GetEnumerator()|Sort-Object Value -Descending|Select-Object -First 1).Key
 "$($p[0])|$m" }
$b.Dispose()
