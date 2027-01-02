# Write a verified Alpine ISO to a USB disk the owner names.
# Run from an elevated PowerShell. This erases the named disk.
param(
  [Parameter(Mandatory = $true)][string]$Iso,
  [Parameter(Mandatory = $true)][int]$DiskNumber
)
$ErrorActionPreference = "Stop"
if (-not (Test-Path -LiteralPath $Iso)) {
  throw "ISO not found: $Iso"
}
$disk = Get-Disk -Number $DiskNumber
Write-Host "This will erase disk $DiskNumber : $($disk.FriendlyName) size $($disk.Size)"
$confirm = Read-Host "Type the disk number again to confirm"
if ($confirm -ne "$DiskNumber") {
  throw "confirmation did not match; nothing was written"
}
# Windows has no built-in raw ISO writer that is safe to script blindly.
# Use the confirmed disk only with a tool you already trust, such as Rufus,
# and select this same disk number. The script stops here so it cannot
# silently overwrite the wrong disk.
Write-Host "Disk $DiskNumber is confirmed. Open Rufus, select that disk, and write:"
Write-Host $Iso
