param([string]$Image,[string]$OutJson,[string]$Lang="fr-FR")
# Windows built-in OCR (Windows.Media.Ocr), used as an independent reader of raster figures.
# Output: JSON list of lines {text, words:[{text,x,y,w,h}]} in image pixel coordinates.
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$ext=[System.WindowsRuntimeSystemExtensions].GetMethods()
$g = ($ext | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Aw($op,[Type]$t){$t2=$g.MakeGenericMethod($t).Invoke($null,@($op));$t2.Wait(-1)|Out-Null;$t2.Result}
$file = Aw ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Image)) ([Windows.Storage.StorageFile])
$stream = Aw ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$dec = Aw ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bmp = Aw ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($Lang))
$res = Aw ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
$lines = @()
foreach($l in $res.Lines){
  $ws = @(); foreach($w in $l.Words){ $r=$w.BoundingRect; $ws += [ordered]@{text=$w.Text; x=[int]$r.X; y=[int]$r.Y; w=[int]$r.Width; h=[int]$r.Height} }
  $lines += [ordered]@{text=$l.Text; words=$ws}
}
$stream.Dispose()
[System.IO.File]::WriteAllText($OutJson, (ConvertTo-Json $lines -Depth 5), (New-Object System.Text.UTF8Encoding($false)))
"$($lines.Count) lignes ; max dim $([Windows.Media.Ocr.OcrEngine]::MaxImageDimension)"
