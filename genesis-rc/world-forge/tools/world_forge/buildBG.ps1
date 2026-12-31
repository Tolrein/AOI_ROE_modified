$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
python ../prepare_cf.py
if ($LASTEXITCODE) {throw 'data'}
python pack.py
if ($LASTEXITCODE) {throw 'pack'}
& "$env:windir/Microsoft.NET/Framework64/v4.0.30319/csc.exe" /nologo /target:winexe /platform:x64 /optimize+ /win32icon:ny.ico /resource:assets.zip,assets /out:NY_Forge_Genesis_1.0BG.exe /reference:System.IO.Compression.dll,System.IO.Compression.FileSystem.dll,System.Web.Extensions.dll,sdk/lib/net462/Microsoft.Web.WebView2.Core.dll,sdk/lib/net462/Microsoft.Web.WebView2.WinForms.dll Forge.cs
if ($LASTEXITCODE) {throw 'build'}
Get-Item NY_Forge_Genesis_1.0BG.exe | Select-Object Name,Length
