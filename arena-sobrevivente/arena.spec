# -*- mode: python ; coding: utf-8 -*-
#
# Arquivo de configuracao do PyInstaller para gerar UM unico .exe
# (modo --onefile) do jogo Arena Sobrevivente.
#
# Como os graficos sao desenhados por codigo (sem imagens externas), nao ha
# pasta de assets para empacotar: o jogo inteiro fica dentro do .exe.
#
# Para compilar (no Windows):  pyinstaller --noconfirm --clean arena.spec

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['pygame', 'numpy'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ArenaSobrevivente',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # True -> mostra um console preto (util para depurar erros)
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
