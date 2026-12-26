param(
    [Parameter(Mandatory = $true)][string]$SceneJsonPath,
    [Parameter(Mandatory = $true)][string]$OutPngPath
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

function Parse-HexColor {
    param([string]$Hex, [int]$Alpha = 255)
    $clean = $Hex.TrimStart('#')
    if ($clean.Length -eq 8) {
        $Alpha = [Convert]::ToInt32($clean.Substring(0, 2), 16)
        $clean = $clean.Substring(2)
    }
    $r = [Convert]::ToInt32($clean.Substring(0, 2), 16)
    $g = [Convert]::ToInt32($clean.Substring(2, 2), 16)
    $b = [Convert]::ToInt32($clean.Substring(4, 2), 16)
    return [System.Drawing.Color]::FromArgb($Alpha, $r, $g, $b)
}

function New-RoundedRectPath {
    param([float]$X, [float]$Y, [float]$W, [float]$H, [float]$Radius)
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = [Math]::Min($Radius * 2, [Math]::Min($W, $H))
    if ($d -le 0) {
        $path.AddRectangle([System.Drawing.RectangleF]::new($X, $Y, $W, $H))
        return $path
    }
    $path.AddArc($X, $Y, $d, $d, 180, 90)
    $path.AddArc($X + $W - $d, $Y, $d, $d, 270, 90)
    $path.AddArc($X + $W - $d, $Y + $H - $d, $d, $d, 0, 90)
    $path.AddArc($X, $Y + $H - $d, $d, $d, 90, 90)
    $path.CloseFigure()
    return $path
}

$data = Get-Content -Path $SceneJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
$w = [int]($data.width)
$h = [int]($data.height)

$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality

$bgHex = if ($data.background) { [string]$data.background } else { "#18243E" }
$g.Clear((Parse-HexColor $bgHex))

foreach ($s in $data.shapes) {
    $alpha = if ($null -ne $s.alpha) { [int]$s.alpha } else { 255 }
    $fillBrush = $null
    if ($s.fill) {
        $fillBrush = New-Object System.Drawing.SolidBrush (Parse-HexColor $s.fill $alpha)
    }
    $strokePen = $null
    if ($s.stroke) {
        $sw = if ($null -ne $s.stroke_width) { [float]$s.stroke_width } else { 4.0 }
        $strokePen = New-Object System.Drawing.Pen (Parse-HexColor $s.stroke $alpha), $sw
        $strokePen.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Round
        $strokePen.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
        $strokePen.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
    }

    switch ($s.type) {
        "gradient_rect" {
            $rect = [System.Drawing.RectangleF]::new([float]$s.x, [float]$s.y, [float]$s.w, [float]$s.h)
            $c1 = Parse-HexColor $s.from $alpha
            $c2 = Parse-HexColor $s.to $alpha
            $grad = [System.Drawing.Drawing2D.LinearGradientBrush]::new($rect, $c1, $c2, [System.Drawing.Drawing2D.LinearGradientMode]::Vertical)
            $g.FillRectangle($grad, $rect)
            $grad.Dispose()
        }
        "rect" {
            if ($fillBrush) { $g.FillRectangle($fillBrush, [float]$s.x, [float]$s.y, [float]$s.w, [float]$s.h) }
            if ($strokePen) { $g.DrawRectangle($strokePen, [float]$s.x, [float]$s.y, [float]$s.w, [float]$s.h) }
        }
        "round_rect" {
            $r = if ($null -ne $s.r) { [float]$s.r } else { 18.0 }
            $path = New-RoundedRectPath ([float]$s.x) ([float]$s.y) ([float]$s.w) ([float]$s.h) $r
            if ($fillBrush) { $g.FillPath($fillBrush, $path) }
            if ($strokePen) { $g.DrawPath($strokePen, $path) }
            $path.Dispose()
        }
        "ellipse" {
            if ($fillBrush) { $g.FillEllipse($fillBrush, [float]$s.x, [float]$s.y, [float]$s.w, [float]$s.h) }
            if ($strokePen) { $g.DrawEllipse($strokePen, [float]$s.x, [float]$s.y, [float]$s.w, [float]$s.h) }
        }
        "polygon" {
            $pts = @()
            foreach ($pt in $s.points) {
                $pts += [System.Drawing.PointF]::new([float]$pt[0], [float]$pt[1])
            }
            if ($fillBrush) { $g.FillPolygon($fillBrush, $pts) }
            if ($strokePen) { $g.DrawPolygon($strokePen, $pts) }
        }
        "line" {
            if ($strokePen) {
                $g.DrawLine($strokePen, [float]$s.x1, [float]$s.y1, [float]$s.x2, [float]$s.y2)
            }
        }
        "arc" {
            if ($strokePen) {
                $g.DrawArc($strokePen, [float]$s.x, [float]$s.y, [float]$s.w, [float]$s.h, [float]$s.start, [float]$s.sweep)
            }
        }
    }

    if ($fillBrush) { $fillBrush.Dispose() }
    if ($strokePen) { $strokePen.Dispose() }
}

$outDir = Split-Path -Parent $OutPngPath
if ($outDir -and -not (Test-Path $outDir)) {
    New-Item -ItemType Directory -Force -Path $outDir | Out-Null
}
$bmp.Save($OutPngPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
