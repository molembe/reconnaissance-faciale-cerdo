#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Créateur de Setup Simple - Wabata.exe
=====================================

Crée un setup.exe simple qui installe l'application complète existante
Nom final: wabata.exe (setup) avec icône MG

Usage: python create_simple_setup.py
Auteur: Hopper Cerly
"""

import os
import sys
import shutil
import zipfile
from pathlib import Path

def create_portable_setup():
    """Crée un setup portable avec l'application complète"""
    
    print("🎯 Création du setup portable Wabata...")
    print("=" * 50)
    
    # Dossier de setup
    setup_dir = Path("wabata_setup_portable")
    if setup_dir.exists():
        shutil.rmtree(setup_dir)
    setup_dir.mkdir()
    
    print(f"📁 Dossier créé: {setup_dir}")
    
    # Copier l'application complète
    print("📋 Copie de l'application complète...")
    
    # Fichiers essentiels à inclure
    files_to_copy = [
        "gui_multi_windows.py",
        "monitoring_optimized_fixed.py",
        "api_rest.py", 
        "requirements.txt",
        "wabata_icon.ico"
    ]
    
    dirs_to_copy = [
        "src",
        "config", 
        "faces_database",
        "sounds"
    ]
    
    # Copier fichiers
    for file in files_to_copy:
        if Path(file).exists():
            shutil.copy2(file, setup_dir)
            print(f"   ✅ {file}")
        else:
            print(f"   ⚠️ {file} non trouvé")
    
    # Copier dossiers
    for dir_name in dirs_to_copy:
        if Path(dir_name).exists():
            shutil.copytree(dir_name, setup_dir / dir_name)
            print(f"   ✅ {dir_name}/")
        else:
            print(f"   ⚠️ {dir_name}/ non trouvé")
    
    # Créer setup.bat dans le dossier
    setup_script = setup_dir / "setup_wabata.bat"
    
    setup_content = '''@echo off
:: =====================================================================
:: WABATA SETUP - Installation Reconnaissance Faciale MG v2.1
:: =====================================================================

title Installation Wabata - MG
color 0E

echo.
echo ===============================================================
echo   🚀 INSTALLATION WABATA - RECONNAISSANCE FACIALE MG v2.1
echo ===============================================================
echo   Setup complet avec Python + Application
echo   Icône MG personnalisé inclus
echo ===============================================================
echo.

:: Vérifier Python
echo 🔍 Vérification de Python...
python --version >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ Python détecté
    python --version
    goto install_deps
) else (
    echo ❌ Python non trouvé!
    echo.
    echo 📥 Voulez-vous installer Python automatiquement?
    choice /C YN /M "Installer Python 3.11? (Y/N)"
    if errorlevel 2 goto manual_python
    
    echo 📦 Téléchargement et installation de Python...
    powershell -Command "& {
        $url = 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe'
        $output = 'python-installer.exe'
        Write-Host '📥 Téléchargement Python 3.11.9...'
        Invoke-WebRequest -Uri $url -OutFile $output
        Write-Host '🚀 Installation Python...'
        Start-Process -FilePath $output -ArgumentList '/quiet InstallAllUsers=1 PrependPath=1' -Wait
        Remove-Item $output
        Write-Host '✅ Python installé!'
    }"
    
    echo.
    echo ✅ Python installé! Redémarrage nécessaire...
    echo 🔄 Relancez ce setup après redémarrage.
    pause
    exit /b 0
)

:manual_python
echo.
echo 📖 Installation manuelle de Python:
echo    1. Allez sur https://python.org
echo    2. Téléchargez Python 3.11+
echo    3. Installez avec "Add to PATH" 
echo    4. Relancez ce setup
pause
exit /b 1

:install_deps
echo.
echo 📦 Installation des dépendances Python...
pip install --upgrade pip
pip install -r requirements.txt

if %errorLevel% == 0 (
    echo ✅ Dépendances installées
) else (
    echo ⚠️ Erreur dépendances, installation alternative...
    pip install opencv-python numpy pillow customtkinter pygame matplotlib psutil pyyaml
)

:: Installation dans Program Files
echo.
echo 📁 Installation de Wabata...
set "install_dir=%PROGRAMFILES%\\Wabata"

if not exist "%install_dir%" mkdir "%install_dir%"

:: Copier tous les fichiers
xcopy /E /I /H /Y . "%install_dir%" >nul
echo ✅ Application copiée

:: Créer raccourcis avec icône MG
echo.
echo 🖥️ Création des raccourcis...

:: Raccourci Bureau
powershell -Command "
$WshShell = New-Object -ComObject WScript.Shell;
$Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\Wabata.lnk');
$Shortcut.TargetPath = 'python';
$Shortcut.Arguments = '\"%install_dir%\\gui_multi_windows.py\"';
$Shortcut.WorkingDirectory = '%install_dir%';
$Shortcut.Description = 'Wabata - Reconnaissance Faciale MG v2.1';
$Shortcut.IconLocation = '%install_dir%\\wabata_icon.ico';
$Shortcut.Save()
"

:: Raccourci Menu Démarrer
powershell -Command "
$WshShell = New-Object -ComObject WScript.Shell;
$Shortcut = $WshShell.CreateShortcut('%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Wabata.lnk');
$Shortcut.TargetPath = 'python';
$Shortcut.Arguments = '\"%install_dir%\\gui_multi_windows.py\"';
$Shortcut.WorkingDirectory = '%install_dir%';
$Shortcut.Description = 'Wabata - Reconnaissance Faciale MG v2.1';
$Shortcut.IconLocation = '%install_dir%\\wabata_icon.ico';
$Shortcut.Save()
"

echo ✅ Raccourcis créés avec icône MG

:: Script de lancement direct
echo.
echo 🚀 Création du lanceur...
(
echo @echo off
echo cd /d "%install_dir%"
echo python gui_multi_windows.py
echo pause
) > "%install_dir%\\lancer_wabata.bat"

echo.
echo ===============================================================
echo   🎉 INSTALLATION TERMINÉE!
echo ===============================================================
echo.
echo ✅ WABATA installé avec succès!
echo.
echo 📁 EMPLACEMENT: %install_dir%
echo 🖥️ RACCOURCIS: Bureau et Menu Démarrer (avec icône MG)
echo.
echo 🚀 UTILISATION:
echo    • Double-clic sur icône Bureau "Wabata"
echo    • Menu Démarrer > Wabata
echo    • OU: %install_dir%\\lancer_wabata.bat
echo.
echo 💡 FONCTIONNALITÉS COMPLÈTES:
echo    • Interface multi-fenêtres moderne
echo    • Reconnaissance faciale temps réel
echo    • Monitoring système avancé
echo    • Base de données personnalisable
echo    • API REST intégrée
echo    • Toutes les fonctionnalités originales!
echo.
echo 🎯 Voulez-vous lancer Wabata maintenant?
choice /C YN /M "Lancer l'application? (Y/N)"
if errorlevel 2 goto end

echo.
echo 🚀 Lancement de Wabata...
cd /d "%install_dir%"
python gui_multi_windows.py

:end
echo.
echo ✨ Installation terminée! Profitez de Wabata MG v2.1
pause
'''
    
    with open(setup_script, 'w', encoding='utf-8') as f:
        f.write(setup_content)
    
    print(f"✅ Script d'installation créé: {setup_script}")
    
    # Documentation
    readme_content = """# WABATA - RECONNAISSANCE FACIALE MG v2.1
# Setup Complet avec Application Complète
# =======================================

📦 CONTENU:
- Application complète (interface multi-fenêtres)
- Toutes les fonctionnalités originales
- Icône MG personnalisé
- Installation automatique Python si nécessaire

🚀 INSTALLATION:
1. Double-cliquez sur setup_wabata.bat
2. Suivez les instructions
3. Lancez depuis le Bureau ou Menu Démarrer

✨ FONCTIONNALITÉS:
- Interface moderne multi-fenêtres
- Reconnaissance faciale temps réel  
- Monitoring système CPU/RAM/FPS
- Base de données visages
- API REST
- Configuration avancée
- Et tout le reste de votre app!

🎯 L'application COMPLÈTE est conservée!
"""
    
    with open(setup_dir / "README.txt", 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✅ README.txt créé")
    
    return setup_dir

def create_zip_setup(setup_dir):
    """Crée un ZIP du setup complet"""
    print("\n📦 Création du ZIP de distribution...")
    
    zip_name = "Wabata_Setup_Complet_MG_v2.1.zip"
    
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(setup_dir):
            for file in files:
                file_path = Path(root) / file
                arc_name = file_path.relative_to(setup_dir)
                zipf.write(file_path, arc_name)
                
        # Ajouter quelques docs du projet principal
        for doc in ["README.md", "AMELIORATIONS_FINALES.md"]:
            if Path(doc).exists():
                zipf.write(doc, doc)
    
    print(f"✅ ZIP créé: {zip_name}")
    return zip_name

def main():
    """Fonction principale"""
    print("🎯 CREATION SETUP WABATA - APPLICATION COMPLÈTE")
    print("=" * 55)
    print("Conserve votre application complète + icône MG")
    print("=" * 55)
    
    # Vérifier les fichiers essentiels
    required = ["gui_multi_windows.py", "src", "wabata_icon.ico"]
    missing = [f for f in required if not Path(f).exists()]
    
    if missing:
        print(f"❌ Fichiers manquants: {missing}")
        return False
    
    # Créer setup
    setup_dir = create_portable_setup()
    zip_file = create_zip_setup(setup_dir)
    
    # Résumé
    print("\n" + "=" * 55)
    print("🎉 SETUP COMPLET CRÉÉ AVEC SUCCÈS!")
    print("=" * 55)
    print(f"📁 Dossier: {setup_dir}")
    print(f"📦 Archive: {zip_file}")
    print("\n🎯 VOTRE APPLICATION COMPLÈTE EST CONSERVÉE!")
    print("✅ Interface multi-fenêtres")
    print("✅ Toutes les fonctionnalités")
    print("✅ Icône MG personnalisé")
    print("✅ Installation automatique Python")
    print("\n📤 DISTRIBUTION:")
    print("   Envoyez le ZIP aux utilisateurs")
    print("   Ils extraient et lancent setup_wabata.bat")
    print("\n✨ Setup de votre app complète prêt!")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)