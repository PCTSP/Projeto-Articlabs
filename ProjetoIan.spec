# PyInstaller spec for Projeto Ian desktop build

from pathlib import Path


project_root = Path.cwd()
theme_file = project_root / "app" / "ui" / "theme" / "styles.qss"
logo_file = project_root / "app" / "assets" / "artic_labs_logo.svg"
logo_png_file = project_root / "app" / "assets" / "artic_labs_logo.png"

a = Analysis(
    ["main.py"],
    pathex=[str(project_root)],
    binaries=[],
    datas=[
        (str(theme_file), "app/ui/theme"),
        (str(logo_file), "app/assets"),
        (str(logo_png_file), "app/assets"),
    ],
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
    [],
    exclude_binaries=True,
    name="ProjetoIan",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="ProjetoIan",
)
