param(
    [Parameter(Mandatory=$true)][string]$TitlePart,
    [Parameter(Mandatory=$true)][string]$OutFile,
    [switch]$ClientOnly
)

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;

public class SortLabWindowCapture {
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);

    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
    [DllImport("user32.dll")] public static extern int GetWindowTextLength(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr hWnd, ref POINT lpPoint);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();

    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }

    [StructLayout(LayoutKind.Sequential)]
    public struct POINT { public int X; public int Y; }

    public static IntPtr FindByTitlePart(string part) {
        IntPtr found = IntPtr.Zero;
        EnumWindows((hWnd, lParam) => {
            if (!IsWindowVisible(hWnd)) return true;
            int len = GetWindowTextLength(hWnd);
            if (len <= 0) return true;
            StringBuilder sb = new StringBuilder(len + 1);
            GetWindowText(hWnd, sb, sb.Capacity);
            if (sb.ToString().IndexOf(part, StringComparison.OrdinalIgnoreCase) >= 0) {
                found = hWnd;
                return false;
            }
            return true;
        }, IntPtr.Zero);
        return found;
    }
}
"@

[void][SortLabWindowCapture]::SetProcessDPIAware()
$hwnd = [SortLabWindowCapture]::FindByTitlePart($TitlePart)
if ($hwnd -eq [IntPtr]::Zero) {
    Write-Error "Window not found: $TitlePart"
    exit 1
}

[void][SortLabWindowCapture]::ShowWindow($hwnd, 9)
[void][SortLabWindowCapture]::SetForegroundWindow($hwnd)
Start-Sleep -Milliseconds 600

if ($ClientOnly) {
    $rect = New-Object SortLabWindowCapture+RECT
    [void][SortLabWindowCapture]::GetClientRect($hwnd, [ref]$rect)
    $point = New-Object SortLabWindowCapture+POINT
    $point.X = 0
    $point.Y = 0
    [void][SortLabWindowCapture]::ClientToScreen($hwnd, [ref]$point)
    $left = $point.X
    $top = $point.Y
    $width = $rect.Right - $rect.Left
    $height = $rect.Bottom - $rect.Top
} else {
    $rect = New-Object SortLabWindowCapture+RECT
    [void][SortLabWindowCapture]::GetWindowRect($hwnd, [ref]$rect)
    $left = $rect.Left
    $top = $rect.Top
    $width = $rect.Right - $rect.Left
    $height = $rect.Bottom - $rect.Top
}

if ($width -le 0 -or $height -le 0) {
    Write-Error "Invalid window size: ${width}x${height}"
    exit 1
}

$bitmap = New-Object System.Drawing.Bitmap($width, $height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($left, $top, 0, 0, $bitmap.Size)
$dir = Split-Path -Parent $OutFile
if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
$bitmap.Save($OutFile, [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose()
$bitmap.Dispose()
Write-Output ("CAPTURED {0} {1}x{2} at {3},{4}" -f $OutFile, $width, $height, $left, $top)
