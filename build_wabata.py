#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Build Script pour Wabata.exe - Reconnaissance Faciale CERDO
==========================================================

Crée un exécutable Windows autonome avec PyInstaller
Nom final: wabata.exe avec icône personnalisé MG

Usage: python build_wabata.py
Auteur: Hopper Cerly
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

# Configuration build
APP_NAME = "wabata"
MAIN_SCRIPT = "gui_multi_windows.py"
ICON_FILE = "wabata_icon.ico"
OUTPUT_DIR = "dist"
BUILD_DIR = "build"

def install_pyinstaller():
    """Installe PyInstaller si nécessaire"""
    try:
        import PyInstaller
        print("✅ PyInstaller déjà installé")
        return True
    except ImportError:
        print("📦 Installation de PyInstaller...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                         check=True, capture_output=True)
            print("✅ PyInstaller installé avec succès")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Erreur installation PyInstaller: {e}")
            return False

def clean_build():
    """Nettoie les dossiers de build précédents"""
    print("🧹 Nettoyage des builds précédents...")
    
    dirs_to_clean = [BUILD_DIR, OUTPUT_DIR, f"{APP_NAME}.spec"]
    
    for item in dirs_to_clean:
        if os.path.exists(item):
            if os.path.isdir(item):
                shutil.rmtree(item)
                print(f"   🗑️  Dossier supprimé: {item}")
            else:
                os.remove(item)
                print(f"   🗑️  Fichier supprimé: {item}")

def verify_files():
    """Vérifie que tous les fichiers nécessaires existent"""
    print("🔍 Vérification des fichiers requis...")
    
    required_files = [
        MAIN_SCRIPT,
        ICON_FILE,
        "requirements.txt",
        "src"  # Dossier
    ]
    
    missing_files = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
            print(f"   ❌ Manquant: {file}")
        else:
            print(f"   ✅ Trouvé: {file}")
    
    if missing_files:
        print(f"\n❌ Fichiers manquants: {missing_files}")
        return False
    
    return True

def create_spec_file():
    """Crée un fichier .spec personnalisé pour PyInstaller"""
    print("📄 Création du fichier spec personnalisé...")
    
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

# Configuration paths
src_path = Path.cwd() / "src"
config_path = Path.cwd() / "config"
faces_db_path = Path.cwd() / "faces_database"

# Analyse des dépendances
a = Analysis(
    ['{MAIN_SCRIPT}'],
    pathex=[str(Path.cwd())],
    binaries=[],
    datas=[
        ('src', 'src'),
        ('config', 'config'),
        ('faces_database', 'faces_database'),
        ('sounds', 'sounds'),
        ('requirements.txt', '.'),
        ('wabata_icon.ico', '.'),
    ],
    hiddenimports=[
        'customtkinter',
        'PIL._tkinter_finder',
        'cv2',
        'numpy',
        'matplotlib',
        'psutil',
        'pygame',
        'yaml',
        'plyer',
        'win32api',
        'win32gui',
        'pywintypes',
        'pkg_resources.py2_warn'
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[
        'tkinter.test',
        'test',
        'tests',
        'distutils',
    ],
    noarchive=False,
)

# Filtrer les binaires Windows inutiles
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='{APP_NAME}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Interface graphique, pas de console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='{ICON_FILE}',
    version_info=None,
)

# Configuration collection pour onedir (optionnel)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='{APP_NAME}_bundle',
)
'''
    
    spec_filename = f"{APP_NAME}.spec"
    with open(spec_filename, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print(f"✅ Fichier spec créé: {spec_filename}")
    return spec_filename

def build_executable():
    """Construit l'exécutable avec PyInstaller"""
    print("🏗️  Construction de wabata.exe...")
    
    # Options PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", APP_NAME,
        "--onefile",  # Un seul fichier exécutable
        "--windowed",  # Pas de console
        "--icon", ICON_FILE,
        # Inclusions de données
        "--add-data", "src;src",
        "--add-data", "config;config", 
        "--add-data", "faces_database;faces_database",
        "--add-data", "sounds;sounds",
        "--add-data", "wabata_icon.ico;.",
        # Modules cachés
        "--hidden-import", "customtkinter",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "cv2",
        "--hidden-import", "numpy",
        "--hidden-import", "matplotlib",
        "--hidden-import", "psutil", 
        "--hidden-import", "pygame",
        "--hidden-import", "yaml",
        "--hidden-import", "plyer",
        "--hidden-import", "pkg_resources.py2_warn",
        # Exclusions
        "--exclude-module", "tkinter.test",
        "--exclude-module", "test",
        "--exclude-module", "tests",
        # Optimisations
        "--optimize", "2",
        "--strip",
        # Script principal
        MAIN_SCRIPT
    ]
    
    try:
        print("⏳ Lancement de PyInstaller...")
        print(f"📁 Commande: {' '.join(cmd[:5])}... [+{len(cmd)-5} arguments]")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✅ Build terminé avec succès!")
            return True
        else:
            print(f"❌ Erreur lors du build:")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Build interrompu (timeout 5min)")
        return False
    except Exception as e:
        print(f"❌ Erreur build: {e}")
        return False

def create_installer_script():
    """Crée un script d'installation NSIS simple"""
    print("📜 Création du script d'installation...")
    
    nsis_script = f'''# Wabata Setup Script
# Reconnaissance Faciale CERDO v2.1

!define APPNAME "Wabata"
!define COMPANYNAME "MG"
!define DESCRIPTION "Reconnaissance Faciale Professionnelle"
!define VERSIONMAJOR 2
!define VERSIONMINOR 1
!define VERSIONBUILD 0

# Propriétés
Name "${{APPNAME}}"
OutFile "wabata_setup.exe"
InstallDir "$PROGRAMFILES\\${{APPNAME}}"
RequestExecutionLevel admin
Icon "wabata_icon.ico"

# Pages
Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

# Installation
Section "install"
    SetOutPath $INSTDIR
    
    # Copier les fichiers
    File "dist\\wabata.exe"
    File "wabata_icon.ico"
    File "README.md"
    
    # Créer raccourcis
    CreateDirectory "$SMPROGRAMS\\${{APPNAME}}"
    CreateShortCut "$SMPROGRAMS\\${{APPNAME}}\\${{APPNAME}}.lnk" "$INSTDIR\\wabata.exe" "" "$INSTDIR\\wabata_icon.ico"
    CreateShortCut "$DESKTOP\\${{APPNAME}}.lnk" "$INSTDIR\\wabata.exe" "" "$INSTDIR\\wabata_icon.ico"
    
    # Registre pour désinstallation
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "DisplayName" "${{APPNAME}}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "UninstallString" "$INSTDIR\\uninstall.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "DisplayIcon" "$INSTDIR\\wabata_icon.ico"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "Publisher" "${{COMPANYNAME}}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "DisplayVersion" "${{VERSIONMAJOR}}.${{VERSIONMINOR}}.${{VERSIONBUILD}}"
    
    WriteUninstaller "$INSTDIR\\uninstall.exe"
SectionEnd

# Désinstallation
Section "uninstall"
    Delete "$INSTDIR\\wabata.exe"
    Delete "$INSTDIR\\wabata_icon.ico"
    Delete "$INSTDIR\\README.md"
    Delete "$INSTDIR\\uninstall.exe"
    
    Delete "$SMPROGRAMS\\${{APPNAME}}\\${{APPNAME}}.lnk"
    RMDir "$SMPROGRAMS\\${{APPNAME}}"
    Delete "$DESKTOP\\${{APPNAME}}.lnk"
    
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}"
    
    RMDir $INSTDIR
SectionEnd
'''
    
    nsis_filename = "wabata_setup.nsi"
    with open(nsis_filename, 'w', encoding='utf-8') as f:
        f.write(nsis_script)
    
    print(f"✅ Script NSIS créé: {nsis_filename}")
    return nsis_filename

def post_build_tasks():
    """Tâches post-build"""
    print("🔧 Tâches post-build...")
    
    exe_path = Path(OUTPUT_DIR) / f"{APP_NAME}.exe"
    
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"✅ Exécutable créé: {exe_path}")
        print(f"📏 Taille: {size_mb:.1f} MB")
        
        # Créer dossier de distribution
        dist_folder = Path("wabata_distribution")
        if dist_folder.exists():
            shutil.rmtree(dist_folder)
        
        dist_folder.mkdir()
        
        # Copier les fichiers essentiels
        files_to_copy = [
            (exe_path, dist_folder / f"{APP_NAME}.exe"),
            (Path(ICON_FILE), dist_folder / ICON_FILE),
            (Path("README.md"), dist_folder / "README.md"),
            (Path("INSTALLATION_GUIDE.md"), dist_folder / "INSTALLATION_GUIDE.md")
        ]
        
        for src, dst in files_to_copy:
            if src.exists():
                shutil.copy2(src, dst)
                print(f"   📋 Copié: {src.name}")
        
        print(f"📦 Package de distribution créé: {dist_folder}")
        
        return True
    else:
        print("❌ Exécutable non trouvé après build")
        return False

def main():
    """Fonction principale"""
    print("=" * 60)
    print("🚀 BUILD WABATA.EXE - RECONNAISSANCE FACIALE CERDO v2.1")
    print("=" * 60)
    print(f"📁 Dossier: {os.getcwd()}")
    print(f"🎯 Target: {APP_NAME}.exe avec icône MG")
    print("=" * 60)
    
    # Étapes de build
    steps = [
        ("Installation PyInstaller", install_pyinstaller),
        ("Vérification fichiers", verify_files),  
        ("Nettoyage build", lambda: (clean_build(), True)[1]),
        ("Construction exécutable", build_executable),
        ("Tâches post-build", post_build_tasks),
        ("Script installeur", lambda: (create_installer_script(), True)[1])
    ]
    
    for step_name, step_func in steps:
        print(f"\n🔄 {step_name}...")
        if not step_func():
            print(f"❌ Échec: {step_name}")
            sys.exit(1)
        print(f"✅ Terminé: {step_name}")
    
    print("\n" + "=" * 60)
    print("🎉 BUILD TERMINÉ AVEC SUCCÈS!")
    print("=" * 60)
    print("📁 Fichiers créés:")
    print(f"   • dist/{APP_NAME}.exe - Exécutable principal")
    print(f"   • wabata_distribution/ - Package complet")
    print(f"   • wabata_setup.nsi - Script installeur NSIS")
    print("\n🎯 PROCHAINES ÉTAPES:")
    print("   1. Testez wabata.exe dans le dossier dist/")
    print("   2. Utilisez NSIS pour créer wabata_setup.exe")
    print("   3. Distribuez le setup.exe final!")
    print("\n✨ Votre application est prête pour distribution!")

if __name__ == "__main__":
    main()