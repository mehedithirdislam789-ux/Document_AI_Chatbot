$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$Data = "D:\Document_AI_Chatbot_Data"

$BasePython = "D:\Python-Environments\cpython-3.12.14-windows-x86_64-none\python.exe"

$Folders = @(
    "Database",
    "Documents",
    "VectorDB",
    "Models",
    "Logs",
    "Temp",
    "Cache\pip",
    "Cache\huggingface",
    "Cache\torch"
)

foreach ($Folder in $Folders) {

    New-Item `
        -ItemType Directory `
        -Force `
        -Path "$Data\$Folder" | Out-Null
}

$env:TEMP = "$Data\Temp"

$env:TMP = "$Data\Temp"

$env:PIP_CACHE_DIR = "$Data\Cache\pip"

$env:HF_HOME = "$Data\Cache\huggingface"

$env:TORCH_HOME = "$Data\Cache\torch"

$env:OLLAMA_MODELS = "$Data\Models"

if (!(Test-Path ".venv\Scripts\python.exe")) {

    if (!(Test-Path $BasePython)) {

        throw "Python 3.12 executable not found."
    }

    & $BasePython -m venv .venv

    if ($LASTEXITCODE -ne 0) {

        throw "Virtual environment creation failed."
    }
}

$Python = ".\.venv\Scripts\python.exe"

Write-Host "INSTALLING DEPENDENCIES" -ForegroundColor Cyan

& $Python -m pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {

    throw "Dependency installation failed."
}

if (!(Test-Path ".env")) {

    Copy-Item ".env.example" ".env"
}

& $Python -m compileall -q backend frontend tests main.py

if ($LASTEXITCODE -ne 0) {

    throw "Compilation failed."
}

& $Python -m pytest -q

if ($LASTEXITCODE -ne 0) {

    throw "Project validation failed."
}

& $Python -c "from backend.database.connection import initialize; initialize()"

if ($LASTEXITCODE -ne 0) {

    throw "Database initialization failed."
}

Write-Host "PROJECT SETUP COMPLETED" -ForegroundColor Green