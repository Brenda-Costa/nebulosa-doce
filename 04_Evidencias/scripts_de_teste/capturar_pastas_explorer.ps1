# Captura real das pastas do projeto no Explorador de Arquivos do Windows.
# Usa PrintWindow: grava só a janela do Explorer, mesmo que outra janela esteja por cima.
# Uso: powershell -ExecutionPolicy Bypass -File capturar_pastas_explorer.ps1
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class Jan {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int hh, bool r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
}
"@
$raiz = Split-Path (Split-Path $PSScriptRoot)
$saida = Join-Path $raiz '04_Evidencias\estrutura_e_codigo'
$lista = @(
  @('', '01_estrutura_raiz.png'),
  @('01_Jogo_Final', '02_estrutura_jogo_final.png'),
  @('01_Jogo_Final\js', '03_estrutura_jogo_final_js.png'),
  @('02_Exercicios_das_Aulas', '04_estrutura_exercicios.png'),
  @('03_Materiais_Graficos', '05_estrutura_materiais.png')
)
$shell = New-Object -ComObject Shell.Application
foreach ($item in $lista) {
  $pasta = if ($item[0]) { Join-Path $raiz $item[0] } else { $raiz }
  $antes = @($shell.Windows() | ForEach-Object { $_.HWND })
  Start-Process explorer.exe $pasta
  $win = $null
  for ($i = 0; $i -lt 40 -and -not $win; $i++) {
    Start-Sleep -Milliseconds 250
    $win = $shell.Windows() | Where-Object { $antes -notcontains $_.HWND -and $_.LocationURL -like 'file:*' } | Select-Object -First 1
  }
  if (-not $win) { Write-Output "ERRO: janela nao encontrada para $pasta"; continue }
  $h = [IntPtr]$win.HWND
  [Jan]::ShowWindow($h, 9) | Out-Null
  [Jan]::MoveWindow($h, 40, 40, 1000, 640, $true) | Out-Null
  Start-Sleep -Milliseconds 1500
  $bmp = New-Object System.Drawing.Bitmap 1000, 640
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $hdc = $g.GetHdc()
  [Jan]::PrintWindow($h, $hdc, 2) | Out-Null
  $g.ReleaseHdc($hdc); $g.Dispose()
  $bmp.Save((Join-Path $saida $item[1]), [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp.Dispose()
  [Jan]::PostMessage($h, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero) | Out-Null  # fecha a janela
  Write-Output "$($item[1]) <- $pasta"
  Start-Sleep -Milliseconds 600
}
