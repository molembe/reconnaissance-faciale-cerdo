@echo off
:: =====================================================================
:: BUILD WABATA.EXE - Script Simple
:: =====================================================================
:: Crée un exécutable wabata.exe avec icône MG personnalisé
:: Utilise PyInstaller pour empaqueter l'application
:: =====================================================================

title Build Wabata.exe - Reconnaissance Faciale CERDO
color 0B

echo.
echo ===============================================================
echo   🚀 BUILD WABATA.EXE - RECONNAISSANCE FACIALE CERDO v2.1
echo ===============================================================
echo   Création d'un exécutable Windows avec icône MG
echo   Auteur: Hopper Cerly
echo ===============================================================
echo.

:: Vérification Python
echo 🔍 Vérification de Python...
python --version >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ Python détecté
    python --version
) else (
    echo ❌ Python non trouvé! Installez Python d'abord.
    pause
    exit /b 1
)

:: Vérification des fichiers requis
echo.
echo 🔍 Vérification des fichiers requis...
set "missing_files="

if not exist "gui_multi_windows.py" (
    echo ❌ Fichier manquant: gui_multi_windows.py
    set "missing_files=1"
) else (
    echo ✅ gui_multi_windows.py trouvé
)

if not exist "wabata_icon.ico" (
    echo ❌ Icône manquant: wabata_icon.ico
    echo 🎨 Création de l'icône...
    python create_icon.py
) else (
    echo ✅ wabata_icon.ico trouvé
)

if not exist "src" (
    echo ❌ Dossier manquant: src/
    set "missing_files=1"
) else (
    echo ✅ Dossier src/ trouvé
)

if defined missing_files (
    echo.
    echo ❌ Fichiers manquants! Vérifiez votre installation.
    pause
    exit /b 1
)

:: Installation PyInstaller
echo.
echo 📦 Vérification de PyInstaller...
python -c "import PyInstaller" >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ PyInstaller déjà installé
) else (
    echo 📦 Installation de PyInstaller...
    pip install pyinstaller
    if %errorLevel% == 0 (
        echo ✅ PyInstaller installé avec succès
    ) else (
        echo ❌ Erreur installation PyInstaller
        pause
        exit /b 1
    )
)

:: Nettoyage builds précédents
echo.
echo 🧹 Nettoyage des builds précédents...
if exist "dist" (
    rmdir /s /q "dist"
    echo   🗑️ Dossier dist/ supprimé
)
if exist "build" (
    rmdir /s /q "build"
    echo   🗑️ Dossier build/ supprimé  
)
if exist "wabata.spec" (
    del "wabata.spec"
    echo   🗑️ Fichier wabata.spec supprimé
)

:: Build avec PyInstaller
echo.
echo 🏗️ Construction de wabata.exe...
echo ⏳ Cette opération peut prendre plusieurs minutes...

python -m PyInstaller ^
    --name wabata ^
    --onefile ^
    --windowed ^
    --icon wabata_icon.ico ^
    --add-data "src;src" ^
    --add-data "config;config" ^
    --add-data "faces_database;faces_database" ^
    --add-data "sounds;sounds" ^
    --add-data "wabata_icon.ico;." ^
    --hidden-import customtkinter ^
    --hidden-import PIL._tkinter_finder ^
    --hidden-import cv2 ^
    --hidden-import numpy ^
    --hidden-import matplotlib ^
    --hidden-import psutil ^
    --hidden-import pygame ^
    --hidden-import yaml ^
    --hidden-import plyer ^
    --exclude-module tkinter.test ^
    --exclude-module test ^
    --exclude-module tests ^
    --optimize 2 ^
    gui_multi_windows.py

if %errorLevel% == 0 (
    echo ✅ Build terminé avec succès!
) else (
    echo ❌ Erreur lors du build
    pause
    exit /b 1
)

:: Vérification du résultat
echo.
echo 🔍 Vérification du résultat...
if exist "dist\wabata.exe" (
    echo ✅ wabata.exe créé avec succès!
    
    :: Afficher la taille
    for /f %%i in ('powershell "(Get-Item 'dist\wabata.exe').Length / 1MB"') do set "size=%%i"
    echo 📏 Taille: %size% MB
    
    :: Créer dossier de distribution
    echo.
    echo 📦 Création du package de distribution...
    if exist "wabata_final" rmdir /s /q "wabata_final"
    mkdir "wabata_final"
    
    copy "dist\wabata.exe" "wabata_final\"
    copy "wabata_icon.ico" "wabata_final\"
    copy "README.md" "wabata_final\" 2>nul
    copy "INSTALLATION_GUIDE.md" "wabata_final\" 2>nul
    
    echo ✅ Package créé dans wabata_final\
    
) else (
    echo ❌ wabata.exe non trouvé après build
    pause
    exit /b 1
)

:: Création du script de setup simple
echo.
echo 📜 Création du script de setup...
(
echo @echo off
echo title Installation Wabata - Reconnaissance Faciale
echo echo.
echo echo ===============================================
echo echo   INSTALLATION WABATA - RECONNAISSANCE FACIALE  
echo echo ===============================================
echo echo.
echo echo 📁 Copie des fichiers...
echo.
echo set "install_dir=%%USERPROFILE%%\Desktop\Wabata"
echo if not exist "%%install_dir%%" mkdir "%%install_dir%%"
echo.
echo copy "wabata.exe" "%%install_dir%%\"
echo copy "wabata_icon.ico" "%%install_dir%%\"
echo copy "*.md" "%%install_dir%%\" 2^>nul
echo.
echo echo ✅ Installation terminée dans: %%install_dir%%
echo echo.
echo echo 🚀 Vous pouvez maintenant lancer wabata.exe
echo echo    Emplacement: %%install_dir%%\wabata.exe
echo echo.
echo pause
) > "wabata_final\install_wabata.bat"

echo ✅ Script d'installation créé: wabata_final\install_wabata.bat

:: Résumé final
echo.
echo ===============================================================
echo   🎉 BUILD TERMINÉ AVEC SUCCÈS!
echo ===============================================================
echo.
echo 📁 FICHIERS CRÉÉS:
echo    • dist\wabata.exe           - Exécutable principal
echo    • wabata_final\             - Package complet
echo    • wabata_final\wabata.exe   - Exécutable final
echo    • wabata_final\install_wabata.bat - Installeur simple
echo.
echo 🎯 UTILISATION:
echo    1. Testez wabata.exe dans dist\
echo    2. Distribuez le dossier wabata_final\
echo    3. Les utilisateurs lancent install_wabata.bat
echo.
echo 💡 REMARQUE:
echo    L'exécutable contient TOUTE l'application avec l'icône MG
echo    Aucune installation Python requise sur l'ordinateur cible!
echo.
echo ✨ Votre application WABATA est prête pour distribution!
echo ===============================================================

echo.
echo 🔔 Voulez-vous tester wabata.exe maintenant?
choice /C YN /M "Lancer le test (Y/N)"
if errorlevel 2 goto end

echo.
echo 🚀 Test de wabata.exe...
cd dist
start wabata.exe
cd ..

:end
echo.
echo 👋 Build terminé! Vous pouvez fermer cette fenêtre.
pause