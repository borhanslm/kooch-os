# Puts the "Try Kooch" icons in a folder: one opens it, the other starts over with an empty virtual disk.
param([string]$Folder = $PSScriptRoot, [string]$Distro = 'Debian')
$scriptPath = wsl.exe -d $Distro -- wslpath -a -u (Join-Path $PSScriptRoot 'try.sh')
if ($LASTEXITCODE -ne 0) { throw 'Cannot locate try.sh in WSL' }
$shell = New-Object -ComObject WScript.Shell
$try = [string][char]0x0627 + -join [char[]](0x0645,0x062A,0x062D,0x0627,0x0646,0x20,0x06A9,0x0648,0x0686)
$again = -join [char[]](0x0627,0x0632,0x20,0x0646,0x0648)
foreach ($item in @(@("$try.lnk", '', 'kooch.ico'), @("$try ($again).lnk", ' new', 'kooch-new.ico'))) {
  $tmp = Join-Path $Folder 'kooch-tmp.lnk'
  $link = $shell.CreateShortcut($tmp)
  $link.TargetPath = (Get-Command wsl.exe).Source
  $link.Arguments = ('-d "{0}" -u root --cd / -- bash "{1}"' -f $Distro, $scriptPath) + $item[1]
  $icon = Join-Path $Folder $item[2]
  if (Test-Path -LiteralPath $icon) { $link.IconLocation = $icon + ',0' }
  $link.WorkingDirectory = $Folder
  $link.Save()
  Move-Item -LiteralPath $tmp -Destination (Join-Path $Folder $item[0]) -Force
}
Get-ChildItem -LiteralPath $Folder -Filter *.lnk | Select-Object Name, Length
