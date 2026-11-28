# -*- mode: python ; coding: utf-8 -*-
# Build with: python -m PyInstaller --noconfirm --clean HsrCwPwCalculator.spec
# Output: dist/HsrCwPwCalculator.exe (single file, no console window)

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[("Icon.png", ".")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="HsrCwPwCalculator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="Icon.ico",
)
