# Reads the live address from the repository and refuses a stale one by name.
#
# Ticket RELAY-0004. Governing law: Colorado.
#
# The repository is the fixed name. The address inside it moves on every renewal, so a reader that trusts an
# old copy reaches nothing: the machine may be off, the tunnel dead, or the file old. This reader refuses that
# case by name instead of dialling it.
param(
  [string]$Tree = "F:\Documents\systems_orchestration_manager\lives\ember\tree",
  [string]$Branch = "emb/live-address",
  [string]$Path = "probes/relay-2026-12-12/endpoint.json",
  [int]$MaxAgeMinutes = 65
)

$ErrorActionPreference = "Continue"
& git -C $Tree fetch gh $Branch 2>&1 | Out-Null
$raw = (& git -C $Tree show "gh/$Branch`:$Path" 2>&1) -join "`n"
if ($LASTEXITCODE -ne 0 -or -not $raw) {
  [ordered]@{ held = $false; refusal = "endpoint-absent"; detail = "no $Path on gh/$Branch" } | ConvertTo-Json -Compress
  exit 1
}

$endpoint = $raw | ConvertFrom-Json
$age = ((Get-Date).ToUniversalTime() - ([datetime]::Parse($endpoint.measured).ToUniversalTime())).TotalMinutes
$answer = [ordered]@{
  held = $false
  measured = $endpoint.measured
  age_minutes = [math]::Round($age, 1)
  max_age_minutes = $MaxAgeMinutes
  branch = $Branch
  refusal = $null
  detail = $null
  hosts = $endpoint.hosts
}

if ($age -gt $MaxAgeMinutes) {
  $answer.refusal = "endpoint-stale"
  $answer.detail = "the address was measured $([math]::Round($age, 1)) minutes ago, past $MaxAgeMinutes; the machine may be off"
  $answer | ConvertTo-Json -Depth 5 -Compress
  exit 1
}

$answer.held = $true
$answer | ConvertTo-Json -Depth 5 -Compress
exit 0
