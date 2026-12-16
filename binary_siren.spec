from pathlib import Path

ROOT = Path(SPECPATH)

analysis = Analysis(
    ["src/binary_siren/__main__.py"],
    pathex=[str(ROOT / "src")],
    binaries=[
        (str(ROOT / "build" / "binary_siren_audio.dll"), "."),
    ],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

archive = PYZ(analysis.pure)

executable = EXE(
    archive,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="binary_siren",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
)

distribution = COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=True,
    name="binary_siren",
)
