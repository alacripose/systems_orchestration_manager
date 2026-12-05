# What distinguishes the 8 remaining blanks from the 32 that render?
#
# Previous attempts at this question produced four wrong histograms. This one asks a narrower, answerable
# question: for each of the 8 blanks, list its tag types with names, so the missing capability is read
# off directly instead of inferred from a diff.
#
# The decoder here is the corrected one: skip the 8-byte file header, inflate a CWS body after its 2-byte
# zlib header, then skip the RECT (5 + 4*nbits bits, byte-rounded) plus 4 bytes of frame rate and frame
# count, and only then read 16-bit little-endian tag headers.
#
# Kept as a file. Getting this wrong four times is why.

param(
    [string]$Corpus = "F:\Documents\systems_orchestration_manager\projects\swf-cell-runtime\input"
)

$ErrorActionPreference = "Stop"

$names = @{
    0 = "End"; 1 = "ShowFrame"; 2 = "DefineShape"; 4 = "PlaceObject"; 5 = "RemoveObject";
    6 = "DefineBits"; 7 = "DefineButton"; 8 = "JPEGTables"; 9 = "SetBackgroundColor";
    10 = "DefineFont"; 11 = "DefineText"; 12 = "DoAction"; 14 = "DefineSound";
    15 = "StartSound"; 17 = "SoundStreamHead"; 18 = "SoundStreamBlock"; 19 = "DefineBitsLossless";
    20 = "DefineBitsLossless"; 21 = "DefineBitsJPEG2"; 22 = "DefineShape2"; 24 = "Protect";
    25 = "RemoveObject2"; 26 = "PlaceObject2"; 28 = "RemoveObject2"; 32 = "DefineShape3";
    33 = "DefineText2"; 34 = "DefineButton2"; 35 = "DefineBitsJPEG3"; 36 = "DefineBitsLossless2";
    37 = "DefineEditText"; 39 = "DefineSprite"; 43 = "FrameLabel"; 45 = "SoundStreamHead2";
    46 = "DefineMorphShape"; 48 = "DefineFont2"; 56 = "ExportAssets"; 57 = "ImportAssets";
    58 = "EnableDebugger"; 59 = "DoInitAction"; 60 = "DefineVideoStream"; 61 = "VideoFrame";
    62 = "DefineFontInfo2"; 64 = "EnableDebugger2"; 65 = "ScriptLimits"; 66 = "SetTabIndex";
    69 = "FileAttributes"; 70 = "PlaceObject3"; 71 = "ImportAssets2"; 73 = "DefineFontAlignZones";
    74 = "CSMTextSettings"; 75 = "DefineFont3"; 76 = "SymbolClass"; 77 = "Metadata";
    78 = "DefineScalingGrid"; 82 = "DoABC"; 83 = "DefineShape4"; 84 = "DefineMorphShape2";
    86 = "DefineSceneAndFrameLabelData"; 87 = "DefineBinaryData"; 88 = "DefineFontName";
    89 = "StartSound2"; 90 = "DefineBitsJPEG4"; 91 = "DefineFont4"
}

function Get-Tags {
    param([string]$Path)

    $bytes = [System.IO.File]::ReadAllBytes($Path)
    if ($bytes.Length -lt 8) { return $null }
    $sig = [System.Text.Encoding]::ASCII.GetString($bytes, 0, 3)
    $body = $null
    if ($sig -eq "FWS") {
        $body = New-Object byte[] ($bytes.Length - 8)
        [Array]::Copy($bytes, 8, $body, 0, $body.Length)
    } elseif ($sig -eq "CWS") {
        $stripped = New-Object byte[] ($bytes.Length - 8)
        [Array]::Copy($bytes, 8, $stripped, 0, $stripped.Length)
        try {
            $ms = New-Object System.IO.MemoryStream(,$stripped)
            $ms.Position = 2
            $ds = New-Object System.IO.Compression.DeflateStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
            $out = New-Object System.IO.MemoryStream
            $ds.CopyTo($out)
            $body = $out.ToArray()
        } catch { return $null }
    } else { return $null }

    $nbits = [int]$body[0] -shr 3
    $i = [int]([math]::Ceiling((5 + 4 * $nbits) / 8.0)) + 4
    $codes = New-Object System.Collections.Generic.List[int]
    while ($i + 2 -le $body.Length) {
        $h = [int]$body[$i] -bor ([int]$body[$i + 1] -shl 8)
        $c = $h -shr 6
        $l = $h -band 0x3F
        $i += 2
        if ($l -eq 0x3F) {
            if ($i + 4 -gt $body.Length) { break }
            $l = [BitConverter]::ToUInt32($body, $i)
            $i += 4
        }
        $codes.Add($c)
        if ($c -eq 0) { break }
        $i += $l
    }
    return @{ Signature = $sig; Codes = $codes; BodyBytes = $body.Length }
}

$blank = @(
    "2bb0165d905cc6d01fa4587c7979c3f9", "39b85a9795b393e8af259fecbe1df019",
    "812babff390c558f3520d3d2343cd39c", "918c274df4f905def24a7a6ad8c8d269",
    "ce85a2dc5abd180b708bf9df76676587", "dc016cc7411ee803c0feb8c8a4148fdd"
)

foreach ($stem in $blank) {
    $file = Get-ChildItem $Corpus -Recurse -Filter "$stem.swf" | Select-Object -First 1
    if (-not $file) { Write-Output "$stem : absent"; continue }
    $parsed = Get-Tags -Path $file.FullName
    if ($null -eq $parsed) { Write-Output "$stem : unreadable"; continue }

    $kinds = $parsed.Codes | Select-Object -Unique | Sort-Object
    $readable = ($kinds | ForEach-Object {
        if ($names.ContainsKey($_)) { $names[$_] } else { "tag-$_" }
    }) -join ", "

    Write-Output ""
    Write-Output "$stem   [$($parsed.Signature)] $([int]($file.Length/1024)) KB, $($parsed.Codes.Count) tags"
    Write-Output "  $readable"

    # The three capabilities that would explain a blank frame, named explicitly.
    $protect = $kinds -contains 24
    $video = ($kinds -contains 60) -or ($kinds -contains 61)
    $abc = $kinds -contains 82
    $initAction = $kinds -contains 59
    $place = ($kinds -contains 26) -or ($kinds -contains 70) -or ($kinds -contains 4)
    $shape = ($kinds -contains 2) -or ($kinds -contains 22) -or ($kinds -contains 32) -or ($kinds -contains 83)
    $bits = ($kinds -contains 6) -or ($kinds -contains 21) -or ($kinds -contains 35) -or ($kinds -contains 36) -or ($kinds -contains 20)
    $notes = @()
    if ($protect) { $notes += "PROTECT" }
    if ($video) { $notes += "video" }
    if ($abc) { $notes += "DoABC(AS3)" }
    if ($initAction) { $notes += "DoInitAction(AVM1)" }
    if (-not $place) { $notes += "no-PlaceObject" }
    if (-not $shape) { $notes += "no-DefineShape" }
    if (-not $bits) { $notes += "no-bitmap" }
    if ($notes.Count -eq 0) { $notes += "has-shapes-places-bitmaps" }
    Write-Output "  -> $($notes -join ' | ')"
}
