# Build and Release

## Requirements

- Windows 10/11 x64
- Python 3.13
- Dependencies from `requirements-dev.txt`

## Prepare

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

## Run

```powershell
$env:PYTHONPATH = "src"
python -m binary_siren
```

## Build

```powershell
python -m PyInstaller --clean --noconfirm binary_siren.spec
```

Output:

`dist/binary_siren/binary_siren.exe`

## Verify

Launch the packaged executable:

```powershell
& ".\dist\binary_siren\binary_siren.exe"
```

Confirm that the application opens without a Python interpreter or terminal session.

A release is not verified until the packaged application has been tested independently of the development launch.
