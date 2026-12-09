# screenshot_ocr.ps1 — read the text of a screenshot without an image tool call.
#
# The session that owns this project was told "you cannot use image tool calls", so the
# owner's screenshots are read here through the Windows OCR engine (Windows.Media.Ocr),
# which is present on this machine (measured 2026-12-01: TryCreateFromUserProfileLanguages
# returns an engine). Nothing is uploaded and nothing in the Pictures folder is modified.
#
# Usage:
#   powershell -NoProfile -File probes\screenshot_ocr.ps1                # newest 4
#   powershell -NoProfile -File probes\screenshot_ocr.ps1 -Count 8
#   powershell -NoProfile -File probes\screenshot_ocr.ps1 -Path "<home>\...\x.png"
#
# Lines are emitted in OCR reading order, one text line per output line, prefixed with the
# source file name so a claim can cite the capture it came from.

param(
    [string]$Dir = (Join-Path $env:USERPROFILE 'Pictures\Screenshots'),
    [int]$Count = 4,
    [string]$Path = ''
)

$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Runtime.WindowsRuntime | Out-Null

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and
    $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]

function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}

$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if (-not $engine) {
    Write-Output 'ocr-engine-unavailable: no Windows.Media.Ocr engine for the user profile languages'
    exit 2
}

if ($Path) {
    $files = @(Get-Item -LiteralPath $Path)
} else {
    $files = @(Get-ChildItem -LiteralPath $Dir -Filter *.png -File |
        Sort-Object LastWriteTime -Descending | Select-Object -First $Count)
}

if (-not $files -or $files.Count -eq 0) {
    Write-Output "no-screenshots: nothing under $Dir"
    exit 3
}

foreach ($file in $files) {
    Write-Output ('===== {0}  [{1}]  {2} bytes =====' -f $file.Name, $file.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'), $file.Length)

    $storageFile = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($file.FullName)) ([Windows.Storage.StorageFile])
    $stream = Await ($storageFile.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])

    $result = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])

    $n = 0
    foreach ($line in $result.Lines) {
        $n++
        Write-Output ('{0,3} | {1}' -f $n, $line.Text)
    }
    if ($n -eq 0) { Write-Output '  0 | (no text recognized — probably a photographic or 3D viewport capture)' }

    $stream.Dispose()
}

Write-Output ('engine: {0}; language: {1}' -f 'Windows.Media.Ocr', $engine.RecognizerLanguage.LanguageTag)
