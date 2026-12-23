# Nachgebautes Windows: eine Festplatte mit C:. Der Zustand liegt in einer JSON-Datei.
$global:Z = Get-Content $env:PC -Raw | ConvertFrom-Json
function Merke { $global:Z | ConvertTo-Json | Set-Content $env:PC }
$env:SystemDrive = 'C:'; $env:PROCESSOR_ARCHITECTURE = $Z.arch; $env:firmware_type = $Z.art
function Get-Partition { [CmdletBinding()]param([char]$DriveLetter, [int]$DiskNumber)
  if ($DriveLetter -eq 'C') { return [pscustomobject]@{ DiskNumber = 0; Size = [uint64]$Z.gross } }
  if ($DriveLetter) { return [pscustomobject]@{ DiskNumber = 1; Size = [uint64]20MB } }
  [pscustomobject]@{ GptType = '{c12a7328-f81f-11d2-ba4b-00a0c93ec93b}' }; [pscustomobject]@{ GptType = '{ebd0a0a2-b9e5-4433-87c0-68b6b72699c7}' }
  if ($Z.linux) { [pscustomobject]@{ GptType = '{0fc63daf-8483-4772-8e79-3d69d8477de4}' } } }
function Get-Disk { [CmdletBinding()]param([int]$Number) [pscustomobject]@{ PartitionStyle = $Z.stil; LargestFreeExtent = [uint64]$Z.frei } }
function Get-PartitionSupportedSize { [CmdletBinding()]param([char]$DriveLetter) Start-Sleep -Milliseconds $Z.dauer; if ($Z.kaputt) { throw 'Das Volume enthält Fehler.' }; [pscustomobject]@{ SizeMin = [uint64]$Z.min; SizeMax = [uint64]($Z.gross + $Z.frei) } }
function Resize-Partition { [CmdletBinding()]param([char]$DriveLetter, [uint64]$Size) if ($Size % 1MB -and $Size -ne $Z.gross + $Z.frei) { throw "krumme Größe $Size" }; if ($Size -lt $Z.min) { throw 'zu klein' }; $Z.frei = $Z.frei + $Z.gross - $Size; $Z.gross = $Size; Merke }
function Get-CimInstance { [CmdletBinding()]param($Namespace, $ClassName, $Filter) if ($Filter -ne "DriveLetter='C:'") { throw "Filter $Filter" }; if ($Z.bitlocker -ge 0) { [pscustomobject]@{ ProtectionStatus = $Z.bitlocker } } }
function Set-ItemProperty { [CmdletBinding()]param($Path, $Name, $Value, $Type) if ($Path -notlike 'HKLM:\SYSTEM\*\Power' -or $Name -ne 'HiberbootEnabled') { throw $Path }; $Z.schnellstart = $Value; Merke }
function powercfg.exe { $global:LASTEXITCODE = 0; $Z.min = $Z.min - 30GB; $Z.ruhe = 0; Merke }
function manage-bde.exe { $global:LASTEXITCODE = 0; $Z.pause = "$args"; Merke; 'ok' }
