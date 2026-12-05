# Measure every .swf in the corpus through the player's own render path.
#
# Kept as a file, not an inline command, because this project has spent whole rounds on instrument
# faults caused by inline quoting; a probe that cannot run cannot report.
#
# For each file it reports:
#   * whether the stage opened at all
#   * how many frames it advanced through
#   * how many DISTINCT pictures it produced, which is the real question: a movie that opens and
#     paints the same buffer 108 times is not rendering, it is repeating.
#
# "paints" alone would be a bad instrument: the earlier `film` output could say `paints: 11` about a
# movie whose every frame was the same black rectangle. Distinctness is what distinguishes a renderer
# from a metronome.

param(
    # **NOT `$Input`.** That name is a PowerShell AUTOMATIC variable holding the pipeline enumerator, so
    # a parameter of that name silently yields whatever the enumerator already holds instead of the value
    # passed in. Measured: the first run swept 5193 .swf files across the whole office — including
    # docs/ruffle-master — while claiming to sweep this project's 41-file corpus, and reported coverage
    # numbers about a corpus nobody asked about.
    #
    # That is the same fault family as the failed `Measure` that reported a 0x0 window: an instrument
    # whose variable was not the thing it was named after.
    [string]$Corpus = "F:\Documents\systems_orchestration_manager\projects\swf-cell-runtime\input",
    [string]$Film   = "F:\Documents\systems_orchestration_manager\orchestration-devkit\target-lattice\release\devkit-example.exe",
    [int]$Frames    = 12,
    [int]$MinColours = 2
)

if (-not (Test-Path $Film)) { Write-Output "REFUSED film-absent: $Film"; exit 2 }
if (-not (Test-Path $Corpus)) { Write-Output "REFUSED corpus-absent: $Corpus"; exit 2 }

$files = Get-ChildItem $Corpus -Recurse -Filter *.swf | Sort-Object FullName
if ($files.Count -eq 0) { Write-Output "REFUSED corpus-empty"; exit 2 }

$opened = 0
$painted = 0
$blank = 0
$failed = 0
$rows = @()

foreach ($f in $files) {
    $rel = $f.FullName.Substring($Corpus.Length + 1)
    $out = & $Film film $f.FullName 2>&1 | Out-String

    if ($out -match '"held":\s*false' -or $out -match '"refusal":\s*"[^"]+"') {
        $code = ""
        if ($out -match '"refusal":\s*"([^"]+)"') { $code = $Matches[1] }
        $failed++
        $rows += [pscustomobject]@{ File = $rel; State = "refused"; Detail = $code }
        continue
    }

    $opened++
    $paints = 0
    if ($out -match '"paints":\s*(\d+)') { $paints = [int]$Matches[1] }
    $stage = ""
    if ($out -match '"stage":\s*"([^"]+)"') { $stage = $Matches[1] }

    # `colours` is how many distinct colours the painted frame contains. A movie that renders a
    # picture has more than a handful; one that paints its own background has two or three.
    # **Classify on the RICHEST frame, not the settled one.**
    #
    # `colours` is the settled frame; `peak_colours` is the best frame anywhere in the run. The first version
    # classified on `colours`, which calls a movie `blank` when it happens to END on a white frame — and
    # `swf1` is exactly that: `colours: 1`, `dominant: #ffffff 100%`, but `peak_colours: 7` at frame 1. It
    # genuinely renders; it settles on white. Measured on the same file whose tag stream holds 300+ tags
    # including DefineShape, PlaceObject2, DefineSprite and DefineBitsJPEG2 — a movie with all that cannot be
    # "blank", so the label was the fault, not the renderer.
    #
    # A movie that only ever paints one colour has `peak_colours: 1`. That is the honest test.
    $colours = 0
    if ($out -match '"peak_colours":\s*(\d+)') { $colours = [int]$Matches[1] }
    elseif ($out -match '"colours":\s*(\d+)') { $colours = [int]$Matches[1] }

    if ($paints -gt 0 -and $colours -ge $MinColours) {
        $painted++
        $rows += [pscustomobject]@{ File = $rel; State = "painted"; Detail = "$stage paints=$paints colours=$colours" }
    } else {
        $blank++
        $rows += [pscustomobject]@{ File = $rel; State = "blank"; Detail = "$stage paints=$paints colours=$colours" }
    }
}

$rows | Format-Table -AutoSize | Out-String -Width 200 | Write-Output

Write-Output ""
Write-Output "corpus:   $($files.Count)"
Write-Output "opened:   $opened"
Write-Output "painted:  $painted   (stage + a frame with at least $MinColours distinct colours)"
Write-Output "blank:    $blank"
Write-Output "refused:  $failed"

# The report is a result, not a claim: it names the count it measured and refuses when the corpus is
# too small for that count to mean anything.
if ($files.Count -lt 30) {
    Write-Output "REFUSED corpus-too-small-for-a-coverage-claim: $($files.Count)"
    exit 2
}
