# LLM Council - Windows start script (local addition, 2026-10-07)
# Backend on http://127.0.0.1:8001, frontend on http://localhost:5173. Ctrl+C stops both.

$root = $PSScriptRoot
$backend = Start-Process -FilePath "$root\.venv\Scripts\python.exe" -ArgumentList '-m', 'backend.main' `
    -WorkingDirectory $root -PassThru -NoNewWindow
Write-Host "Backend:  http://127.0.0.1:8001 (pid $($backend.Id))"
Write-Host "Frontend: http://localhost:5173"
try {
    Push-Location "$root\frontend"
    npm run dev
}
finally {
    Pop-Location
    Stop-Process -Id $backend.Id -ErrorAction SilentlyContinue
}
