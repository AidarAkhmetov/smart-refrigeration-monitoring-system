# Records everything the board prints on the serial port into a text file,
# with a UTC timestamp in front of every line. Stop with Ctrl+C, or give
# -Minutes to stop by itself. Close the Arduino serial monitor first: only
# one program can use the port at a time.
#
#   powershell -ExecutionPolicy Bypass -File tools\capture_serial.ps1 -Port COM3 -Minutes 20 -Out ice-water.log

param(
    [string]$Port = "COM3",
    [int]$Baud = 115200,
    [double]$Minutes = 0,          # 0 = until Ctrl+C
    [Parameter(Mandatory = $true)][string]$Out
)

$sp = New-Object System.IO.Ports.SerialPort $Port, $Baud
# Do not touch DTR/RTS: on this board they reset the ESP32.
$sp.DtrEnable = $false
$sp.RtsEnable = $false
$sp.Encoding = [System.Text.Encoding]::UTF8
$sp.Open()
# Throw away whatever piled up in the driver before we started: it has no
# reliable timestamp.
Start-Sleep -Milliseconds 300
$sp.DiscardInBuffer()

$writer = New-Object System.IO.StreamWriter($Out, $true, (New-Object System.Text.UTF8Encoding $false))
$end = if ($Minutes -gt 0) { (Get-Date).AddMinutes($Minutes) } else { [datetime]::MaxValue }
Write-Host "Recording $Port to $Out ... (Ctrl+C to stop)"
$pending = ""
try {
    while ((Get-Date) -lt $end) {
        # ReadExisting + own line splitting: SerialPort.ReadLine misbehaves
        # after a timeout in the middle of a line.
        $chunk = $sp.ReadExisting()
        if ($chunk.Length -eq 0) { Start-Sleep -Milliseconds 100; continue }
        $pending += $chunk
        $parts = $pending -split "`n"
        $pending = $parts[-1]                     # unfinished last line
        $stamp = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
        foreach ($line in $parts[0..($parts.Length - 2)]) {
            $text = "$stamp $($line.TrimEnd())"
            $writer.WriteLine($text)
            if ($line -match '^probe ') { Write-Host $text }
        }
        $writer.Flush()
    }
}
finally {
    $writer.Close()
    $sp.Close()
    Write-Host "Saved: $Out"
}
