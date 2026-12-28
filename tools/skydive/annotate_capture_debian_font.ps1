param(
    [string]$Out = 'F:/Temp/skydive-font-atlas.json'
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

function Make-Atlas {
    param([string]$Style)
    $fontStyle = if ($Style -eq 'bold') { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    $size = if ($Style -eq 'bold') { 14 } else { 15 }
    $font = New-Object System.Drawing.Font -ArgumentList 'Segoe UI', $size, $fontStyle, ([System.Drawing.GraphicsUnit]::Pixel)
    $bmp0 = New-Object System.Drawing.Bitmap 8, 8
    $g0 = [System.Drawing.Graphics]::FromImage($bmp0)
    $g0.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $fmt = [System.Drawing.StringFormat]::GenericTypographic
    $lineHeight = 0
    foreach ($ch in @('A', 'g', 'j', 'y', 'Q')) {
        $sf = $g0.MeasureString([string]$ch, $font, 1000, $fmt)
        $h = [int][Math]::Ceiling($sf.Height)
        if ($h -gt $lineHeight) { $lineHeight = $h }
    }
    $lineHeight += 1
    $bytes = New-Object System.Collections.Generic.List[byte]
    for ($code = 32; $code -le 126; $code++) {
        $ch = [char]$code
        $sf = $g0.MeasureString([string]$ch, $font, 1000, $fmt)
        $adv = [int][Math]::Round($sf.Width)
        if ($adv -lt 1) { $adv = 1 }
        $cw = [int][Math]::Ceiling($sf.Width) + 2
        if ($cw -gt 250) { $cw = 250 }
        $bmp = New-Object System.Drawing.Bitmap $cw, $lineHeight, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.Clear([System.Drawing.Color]::Black)
        $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
        $g.DrawString([string]$ch, $font, [System.Drawing.Brushes]::White, 0, 0, $fmt)
        $bytes.Add([byte]$cw)
        $bytes.Add([byte]$lineHeight)
        $bytes.Add([byte]$adv)
        for ($y = 0; $y -lt $lineHeight; $y++) {
            for ($x = 0; $x -lt $cw; $x++) {
                $p = $bmp.GetPixel($x, $y)
                $bytes.Add([byte]$p.R)
            }
        }
        $g.Dispose()
        $bmp.Dispose()
    }
    $g0.Dispose()
    $bmp0.Dispose()
    $font.Dispose()
    return @{ line_height = $lineHeight; data_b64 = [Convert]::ToBase64String($bytes.ToArray()) }
}

$regular = Make-Atlas 'regular'
$bold = Make-Atlas 'bold'
$outObj = [ordered]@{
    schema = 'family.skydive-debian-font/1'
    source = 'Segoe UI glyphs rasterized on Windows with System.Drawing TextRenderingHint AntiAliasGridFit'
    regular = $regular
    bold = $bold
}
$json = $outObj | ConvertTo-Json -Depth 5 -Compress
[System.IO.File]::WriteAllText($Out, $json, (New-Object System.Text.UTF8Encoding($false)))
Write-Output ("font_atlas=" + $Out + " regular_lh=" + $regular.line_height + " bold_lh=" + $bold.line_height + " bytes=" + $json.Length)
