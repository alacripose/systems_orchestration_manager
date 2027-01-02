param([Parameter(ValueFromRemainingArguments=$true)][string[]]$Paths)
$ErrorActionPreference = "SilentlyContinue"
foreach ($p in $Paths) {
  if (-not (Test-Path -LiteralPath $p)) { Write-Output ("ABSENT`t" + $p); continue }
  $sum = [long]0
  $count = 0
  try {
    foreach ($f in [System.IO.Directory]::EnumerateFiles($p, "*", [System.IO.SearchOption]::AllDirectories)) {
      try { $sum += ([System.IO.FileInfo]$f).Length; $count++ } catch {}
    }
  } catch {}
  $mb = [math]::Round($sum / 1MB, 1)
  Write-Output ("{0,10} MB  {1,8} files  {2}" -f $mb, $count, $p)
}
