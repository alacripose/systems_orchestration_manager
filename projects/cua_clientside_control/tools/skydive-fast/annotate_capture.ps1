param(
    [Parameter(Mandatory=$true)][string]$InputPath,
    [Parameter(Mandatory=$true)][string]$OutputPath,
    [string]$Agent = '',
    [int]$X = 0,
    [int]$Y = 0,
    [int]$ScreenWidth = 1920,
    [int]$ScreenHeight = 1080,
    [string]$TextB64 = ''
)

# Draw the active bubble above the cursor point and the civilian name under it.
# The input file stays untouched; the output file is the annotated copy.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$text = ''
if ($TextB64) {
    $text = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($TextB64))
}

$src = [System.Drawing.Image]::FromFile($InputPath)
$bmp = $null
$g = $null
try {
    $bmp = New-Object System.Drawing.Bitmap -ArgumentList @([int]$src.Width, [int]$src.Height, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $g.DrawImage($src, 0, 0, $src.Width, $src.Height)

    $sx = if ($ScreenWidth -gt 0) { [double]$src.Width / [double]$ScreenWidth } else { 1.0 }
    $sy = if ($ScreenHeight -gt 0) { [double]$src.Height / [double]$ScreenHeight } else { 1.0 }
    $px = [single]($X * $sx)
    $py = [single]($Y * $sy)

    $pink = [System.Drawing.Color]::FromArgb(255, 93, 200)
    $pinkLight = [System.Drawing.Color]::FromArgb(255, 255, 212, 241)
    $dark = [System.Drawing.Color]::FromArgb(230, 18, 20, 26)
    $light = [System.Drawing.Color]::FromArgb(255, 244, 247, 255)
    $ink = [System.Drawing.Color]::FromArgb(255, 18, 20, 26)

    $dotBrush = New-Object System.Drawing.SolidBrush -ArgumentList $pink
    $ringPen = New-Object System.Drawing.Pen -ArgumentList ([System.Drawing.Color]::White), 2
    $g.FillEllipse($dotBrush, [single]($px - 6), [single]($py - 6), 12, 12)
    $g.DrawEllipse($ringPen, [single]($px - 7), [single]($py - 7), 14, 14)
    $dotBrush.Dispose()
    $ringPen.Dispose()

    if ($Agent) {
        $fontLabel = New-Object System.Drawing.Font -ArgumentList 'Segoe UI', 14, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
        $labelSize = $g.MeasureString($Agent, $fontLabel)
        $lx = [single]($px + 10)
        $ly = [single]($py + 10)
        if ($lx + $labelSize.Width + 14 -gt $src.Width) { $lx = [single]([Math]::Max(2, $src.Width - $labelSize.Width - 16)) }
        if ($ly + $labelSize.Height + 10 -gt $src.Height) { $ly = [single]([Math]::Max(2, $py - $labelSize.Height - 14)) }
        $labelBrush = New-Object System.Drawing.SolidBrush -ArgumentList $dark
        $labelTextBrush = New-Object System.Drawing.SolidBrush -ArgumentList $pinkLight
        $g.FillRectangle($labelBrush, $lx, $ly, [single]($labelSize.Width + 12), [single]($labelSize.Height + 6))
        $g.DrawString($Agent, $fontLabel, $labelTextBrush, $lx + 6, $ly + 2)
        $labelBrush.Dispose()
        $labelTextBrush.Dispose()
        $fontLabel.Dispose()
    }

    if ($text.Trim().Length -gt 0) {
        $fontBubble = New-Object System.Drawing.Font -ArgumentList 'Segoe UI', 15, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
        $fmt = New-Object System.Drawing.StringFormat
        $maxTextWidth = [single]([Math]::Min(280, [Math]::Max(120, $src.Width - 48)))
        $size = $g.MeasureString($text, $fontBubble, (New-Object System.Drawing.SizeF -ArgumentList $maxTextWidth, 1000), $fmt)
        $pad = 9
        $bw = [single]([Math]::Min($src.Width - 8, [Math]::Ceiling($size.Width) + $pad * 2))
        $bh = [single]([Math]::Ceiling($size.Height) + $pad * 2)
        $bx = [single]($px - $bw / 2)
        $by = [single]($py - $bh - 18)
        if ($bx -lt 4) { $bx = 4 }
        if ($bx + $bw -gt $src.Width - 4) { $bx = [single]($src.Width - 4 - $bw) }
        if ($by -lt 4) { $by = 4 }

        $radius = [single]10
        $path = New-Object System.Drawing.Drawing2D.GraphicsPath
        $path.AddArc($bx, $by, $radius * 2, $radius * 2, 180, 90)
        $path.AddArc($bx + $bw - $radius * 2, $by, $radius * 2, $radius * 2, 270, 90)
        $path.AddArc($bx + $bw - $radius * 2, $by + $bh - $radius * 2, $radius * 2, $radius * 2, 0, 90)
        $path.AddArc($bx, $by + $bh - $radius * 2, $radius * 2, $radius * 2, 90, 90)
        $path.CloseFigure()

        $bubbleBrush = New-Object System.Drawing.SolidBrush -ArgumentList $light
        $borderPen = New-Object System.Drawing.Pen -ArgumentList ([System.Drawing.Color]::FromArgb(130, 60, 70, 90)), 1
        $textBrush = New-Object System.Drawing.SolidBrush -ArgumentList $ink
        $g.FillPath($bubbleBrush, $path)
        $g.DrawPath($borderPen, $path)
        $rect = New-Object System.Drawing.RectangleF -ArgumentList ([single]($bx + $pad)), ([single]($by + $pad)), $maxTextWidth, ([single]($bh))
        $g.DrawString($text, $fontBubble, $textBrush, $rect, $fmt)
        $bubbleBrush.Dispose()
        $borderPen.Dispose()
        $textBrush.Dispose()
        $path.Dispose()
        $fmt.Dispose()
        $fontBubble.Dispose()
    }

    $dir = Split-Path -Parent $OutputPath
    if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    $bmp.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png)
}
finally {
    if ($g) { $g.Dispose() }
    if ($bmp) { $bmp.Dispose() }
    if ($src) { $src.Dispose() }
}
Write-Output ("annotated=" + $OutputPath)
