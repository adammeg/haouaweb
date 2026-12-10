param([string]$Pdf,[string]$OutDir,[int[]]$Pages,[int]$Width=1100)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null = [Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]
$ext=[System.WindowsRuntimeSystemExtensions].GetMethods()
$g = ($ext | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$a = ($ext | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' })[0]
function Aw($op,[Type]$t){$t2=$g.MakeGenericMethod($t).Invoke($null,@($op));$t2.Wait(-1)|Out-Null;$t2.Result}
$file = Aw ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Pdf)) ([Windows.Storage.StorageFile])
$doc = Aw ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
$folder = Aw ([Windows.Storage.StorageFolder]::GetFolderFromPathAsync($OutDir)) ([Windows.Storage.StorageFolder])
foreach($p in $Pages){ $page=$doc.GetPage($p-1)
 $out = Aw ($folder.CreateFileAsync("p$p.png",[Windows.Storage.CreationCollisionOption]::ReplaceExisting)) ([Windows.Storage.StorageFile])
 $s = Aw ($out.OpenAsync([Windows.Storage.FileAccessMode]::ReadWrite)) ([Windows.Storage.Streams.IRandomAccessStream])
 $o = New-Object Windows.Data.Pdf.PdfPageRenderOptions; $o.DestinationWidth=$Width
 $t=$a.Invoke($null,@($page.RenderToStreamAsync($s,$o)));$t.Wait(-1)|Out-Null; $s.Dispose() }
"rendered $($Pages.Count) of $($doc.PageCount)"

