Add-Type -AssemblyName System.Drawing
$path = $args[0]
$bmp = [System.Drawing.Bitmap]::FromFile($path)
"image: $($bmp.Width)x$($bmp.Height)  format $($bmp.PixelFormat)"

# Distinct colours, and the histogram's shape. A real SWF frame is photographic or vector art with
# many colours and structure. A "grid of squares" is a handful of colours in a regular lattice.
$colours = @{}
$rowSignature = @{}
for ($y = 0; $y -lt $bmp.Height; $y++) {
    $sig = New-Object System.Text.StringBuilder
    for ($x = 0; $x -lt $bmp.Width; $x++) {
        $c = $bmp.GetPixel($x, $y)
        $key = "{0:x2}{1:x2}{2:x2}" -f $c.R, $c.G, $c.B
        $colours[$key] = 1 + ($colours[$key] -as [int])
        if ($x % 8 -eq 0) { [void]$sig.Append($key.Substring(0,2)) }
    }
    $s = $sig.ToString()
    $rowSignature[$s] = 1 + ($rowSignature[$s] -as [int])
}
"distinct colours: $($colours.Count)"
"distinct row signatures (sampled every 8px): $($rowSignature.Count)"

# How periodic is it vertically? A grid repeats; a picture does not.
$repeats = ($rowSignature.Values | Sort-Object -Descending | Select-Object -First 1)
"most common row signature occurs: $repeats of $($bmp.Height) rows"

""
"top colours:"
$colours.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 8 | ForEach-Object {
    "  #$($_.Key)  $($_.Value) pixels"
}
$bmp.Dispose()
