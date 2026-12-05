# What do the BLANK movies contain that the PAINTED ones do not?
#
# The coverage probe says 14 of 41 paint a single colour. "Blank" is a symptom; the question is which
# tag types those files use and the painted ones do not. That answer names the missing capability
# instead of guessing at it.
#
# Reads the tag stream directly. A SWF's tag header is 2 bytes: 10 bits of code and 6 bits of length,
# with a long form (0x3F) where the next 4 bytes hold the real length. That is the same decoder the
# runtime uses; this reimplements the header walk only, which is 10 lines and does not need the whole
# library to answer "which tags appear".
#
# Kept as a file: inline one-liners in this project have produced most of the instrument faults, and a
# probe that cannot run cannot report.

param(
    [string]$Corpus = "F:\Documents\systems_orchestration_manager\projects\swf-cell-runtime\input"
)

$ErrorActionPreference = "Stop"

# Painted (26) vs blank (14) from evidence/corpus-coverage-measured.md.
$painted = @(
    "0a1a91b5f7d371e5326472cfbcbcdef9", "0a91a1ee056bdc9f94e1772832e470ee", "0ed73643b6a75d2701913871b4c6bc39",
    "0f7f17b06a21fbe58148c329972b3a45", "157c7a71ae4a32cc785b623a13d61027", "43cd0f38320fee7b525b810fd75611ce",
    "44a5c0896c8c1bc31fd437395e39aa76", "49dce3465e844102d7be707238667a65", "5c070e95017987e0c087f221478982cf",
    "60688678aba6b6686b1e84c9d5311683", "695f50aa881e7e903d32300a4d5526d3", "7793ee01841011d13d68917ec4db94ef",
    "805f98ca1db9ebbff8aa95849cdff02e", "9a1a10cb32ea8b4cbd33d9dc0f9dace7", "ae72508f0784abc7288d18613f51a78c",
    "b3f238587a2c64e5d38971c66ab21262", "be1cf62fa5a70fca41d8546c33ee324d", "caf0a0f92f7ceb3e6d2ab4e2319370cd",
    "d250b53dd3308ac483905dbaa8188558", "e8e36f4f84b4a5868aefff85faacfdc7", "e9ca61e108a6050cfa9afc9c70d662d7",
    "f04be388ddd8898797dc01cbdccc464e", "f87bbefde1ca34eac0cc6f62265206d6",
    "swf3", "swf4", "44b70fc2eb4144f0cb59cf31941b7502"
)

$blank = @(
    "2bb0165d905cc6d01fa4587c7979c3f9", "39b85a9795b393e8af259fecbe1df019", "AirLoader",
    "812babff390c558f3520d3d2343cd39c", "918c274df4f905def24a7a6ad8c8d269", "a7d6844d168ef40a1fbc8c7f2c4ba7c9",
    "af489ca82c981af9d767986c8b09a450", "ba06505c56125d3ab6ccfff0cb536b35", "ce85a2dc5abd180b708bf9df76676587",
    "dc016cc7411ee803c0feb8c8a4148fdd", "MSA2 Rainbow", "swf1", "swf2"
)

# Tag codes named by the SWF specification, for the ones this project cares about.
$names = @{
    0 = "End"; 1 = "ShowFrame"; 2 = "DefineShape"; 6 = "DefineBits"; 9 = "SetBackgroundColor";
    11 = "DefineText"; 12 = "DoAction"; 15 = "DefineShape2"; 20 = "DefineBitsLossless";
    21 = "DefineBitsJPEG2"; 22 = "DefineShape3"; 24 = "Protect"; 26 = "PlaceObject2";
    32 = "DefineShape4"; 33 = "DefineText2"; 34 = "DefineButton2"; 35 = "DefineBitsJPEG3";
    36 = "DefineBitsLossless2"; 37 = "DefineEditText"; 39 = "DefineSprite"; 43 = "FrameLabel";
    46 = "DefineMorphShape"; 48 = "DefineFont2"; 56 = "ExportAssets"; 59 = "DoInitAction";
    60 = "DefineVideoStream"; 61 = "VideoFrame"; 62 = "DefineFontInfo2"; 69 = "FileAttributes";
    70 = "PlaceObject3"; 73 = "DefineFontAlignZones"; 76 = "SymbolClass"; 77 = "Metadata";
    82 = "DoABC"; 83 = "DefineShape4c"; 86 = "DefineSceneAndFrameLabelData"; 87 = "DefineBinaryData";
    88 = "DefineFontName"; 90 = "DefineBitsJPEG4"; 91 = "DefineFont4"
}

function Get-TagCodes {
    param([string]$Path)

    $bytes = [System.IO.File]::ReadAllBytes($Path)
    if ($bytes.Length -lt 8) { return $null }

    $sig = [System.Text.Encoding]::ASCII.GetString($bytes, 0, 3)

    # **36 of the 41 corpus files are `CWS` — zlib-compressed — so a probe that only reads `FWS` reads 4 files
    # and fabricates the rest.**
    #
    # The first version of this probe returned an empty code list for a CWS file, and the caller counted that
    # empty list as a genuine "no tags", then went on printing a tag histogram built from desynchronised
    # bytes: codes like 1020 and 824, which cannot exist in a 10-bit field. The whole first analysis was
    # nonsense and looked like a finding.
    #
    # A CWS body is a 2-byte zlib header then a raw deflate stream, so skipping 2 bytes and using
    # `DeflateStream` is the whole decoder. No dependency, and it is the same transform the runtime does.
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
        } catch {
            return @{ Compressed = $true; Codes = @(); Error = "inflate-failed" }
        }
    } else {
        return $null
    }

    $codes = New-Object System.Collections.Generic.List[int]
    # **The tag stream does not begin at byte 0.** It begins after the frame `RECT`, the 16-bit frame
    # rate, and the 16-bit frame count — which is what the first version got wrong. Parsing from zero
    # produced a header of `code=1 len=56` (a 56-byte ShowFrame, impossible), then desynchronised into
    # codes like 255, 824 and 1023 that cannot be real. The histogram looked like a finding for two
    # rounds and was noise.
    #
    # The RECT is 5 bits of `nbits` then 4 signed fields of `nbits` each, byte-aligned at the end.
    $i = 0
    if ($body.Length -lt 1) { return @{ Compressed = ($sig -eq "CWS"); Codes = @() } }
    $nbits = [int]$body[0] -shr 3
    # 5 bits of size, then 4 values of nbits, then padding to a byte boundary.
    $rectBits = 5 + (4 * $nbits)
    $i = [int]([math]::Ceiling($rectBits / 8.0)) + 4
    while ($i + 2 -le $body.Length) {
        $header = [int]$body[$i] -bor ([int]$body[$i + 1] -shl 8)
        $code = $header -shr 6
        $length = $header -band 0x3F
        $i += 2
        if ($length -eq 0x3F) {
            if ($i + 4 -gt $body.Length) { break }
            $length = [BitConverter]::ToUInt32($body, $i)
            $i += 4
        }
        $codes.Add($code)
        if ($code -eq 0) { break }
        $i += $length
    }
    return @{ Compressed = ($sig -eq "CWS"); Codes = $codes }
}

$paintedTags = @{}
$blankTags = @{}
$tally = @()

foreach ($set in @(@{Names = $painted; Bucket = "painted"; Into = $paintedTags}, @{Names = $blank; Bucket = "blank"; Into = $blankTags})) {
    foreach ($stem in $set.Names) {
        $file = Get-ChildItem $Corpus -Recurse -Filter "$stem.swf" | Select-Object -First 1
        if (-not $file) { continue }
        $parsed = Get-TagCodes -Path $file.FullName
        if ($null -eq $parsed) {
            $tally += [pscustomobject]@{ File = $stem; Bucket = $set.Bucket; Note = "not-a-swf" }
            continue
        }
        if ($null -ne $parsed.Error) {
            $tally += [pscustomobject]@{ File = $stem; Bucket = $set.Bucket; Note = $parsed.Error }
            continue
        }
        # `Compressed` now means "the body was zlib and was inflated successfully", NOT "unreadable". The first
        # version of this caller skipped every compressed file, which was all but 4 of them, so the histogram
        # below was built from 4 files and 33 fabricated ones.
        # Count FILES, not tag instances. The first version incremented once per tag, so a movie with
        # 19537 tags in one file reported `in 19537 painted file(s)` — a number larger than the corpus.
        # That is the kind of figure that looks like a strong signal and is a counting fault.
        $seen = @{}
        foreach ($c in $parsed.Codes) {
            if ($seen.ContainsKey($c)) { continue }
            $seen[$c] = $true
            if (-not $set.Into.ContainsKey($c)) { $set.Into[$c] = 0 }
            $set.Into[$c] = $set.Into[$c] + 1
        }
        $tally += [pscustomobject]@{ File = $stem; Bucket = $set.Bucket; Note = "$($seen.Count) distinct tag types" }
    }
}

Write-Output "=== tag codes present in BLANK movies but in NO painted movie ==="
$onlyBlank = $blankTags.Keys | Where-Object { -not $paintedTags.ContainsKey($_) } | Sort-Object
foreach ($c in $onlyBlank) {
    $name = if ($names.ContainsKey($c)) { $names[$c] } else { "unknown-$c" }
    Write-Output ("  {0,-4} {1,-26} in {2} blank file(s)" -f $c, $name, $blankTags[$c])
}

Write-Output ""
Write-Output "=== tag codes in painted movies but in NO blank movie ==="
$onlyPainted = $paintedTags.Keys | Where-Object { -not $blankTags.ContainsKey($_) } | Sort-Object
foreach ($c in $onlyPainted) {
    $name = if ($names.ContainsKey($c)) { $names[$c] } else { "unknown-$c" }
    Write-Output ("  {0,-4} {1,-26} in {2} painted file(s)" -f $c, $name, $paintedTags[$c])
}

Write-Output ""
Write-Output "=== how many blank files contain each tag ==="
foreach ($c in ($blankTags.Keys | Sort-Object { -$blankTags[$_] })) {
    $name = if ($names.ContainsKey($c)) { $names[$c] } else { "unknown-$c" }
    Write-Output ("  {0,-4} {1,-26} {2}" -f $c, $name, $blankTags[$c])
}
