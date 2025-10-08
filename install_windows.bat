@echo off
:: =====================================================================
:: INSTALLEUR WINDOWS - RECONNAISSANCE FACIALE CERDO v2.1
:: =====================================================================
:: Installation automatique pour Windows 10/11
:: Auteur: Hopper Cerly
:: =====================================================================

title Installation Reconnaissance Faciale CERDO v2.1
color 0A

echo.
echo ===============================================================
echo   🚀 RECONNAISSANCE FACIALE CERDO - INSTALLEUR WINDOWS v2.1
echo ===============================================================
echo   Installation automatique pour Windows 10/11
echo   Auteur: Hopper Cerly
echo ===============================================================
echo.

:: Vérification des privilèges
net session >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ Privilèges administrateur détectés
) else (
    echo ⚠️  Privilèges administrateur recommandés mais pas obligatoires
)
echo.

:: Vérification Python
echo 🔍 Vérification de Python...
python --version >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ Python détecté:
    python --version
) else (
    echo ❌ Python non trouvé!
    echo 📥 Téléchargement et installation automatique...
    
    :: Télécharger Python si absent
    powershell -Command "& {
        $url = 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe'
        $output = 'python-installer.exe'
        Write-Host '📥 Téléchargement Python 3.11.9...'
        Invoke-WebRequest -Uri $url -OutFile $output
        Write-Host '🚀 Installation Python...'
        Start-Process -FilePath $output -ArgumentList '/quiet InstallAllUsers=1 PrependPath=1 Include_test=0' -Wait
        Remove-Item $output
        Write-Host '✅ Python installé avec succès!'
    }"
    
    :: Actualiser les variables d'environnement
    call refreshenv
)

echo.
echo 🔍 Vérification de pip...
pip --version >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ pip détecté:
    pip --version
) else (
    echo 🔧 Installation de pip...
    python -m ensurepip --upgrade
)

echo.
echo 📦 Mise à jour de pip et outils...
python -m pip install --upgrade pip setuptools wheel
echo ✅ Outils à jour

echo.
echo 🏗️  Création de l'environnement virtuel...
if exist "venv" (
    echo ⚠️  Environnement virtuel existe déjà
    choice /C YN /M "Voulez-vous le recréer? (Y/N)"
    if errorlevel 2 goto skip_venv
    rmdir /s /q venv
)

python -m venv venv
if %errorLevel% == 0 (
    echo ✅ Environnement virtuel créé: venv/
) else (
    echo ❌ Erreur création environnement virtuel
    pause
    exit /b 1
)

:skip_venv
echo.
echo 🔄 Activation de l'environnement virtuel...
call venv\Scripts\activate.bat
echo ✅ Environnement virtuel activé

echo.
echo 📦 Installation des dépendances essentielles...
pip install --upgrade pip

echo.
echo 📋 Installation des packages principaux...
pip install -r requirements.txt

if %errorLevel% == 0 (
    echo ✅ Dépendances installées avec succès
) else (
    echo ⚠️  Certains packages ont échoué, installation alternative...
    
    :: Installation package par package
    pip install opencv-python>=4.8.0
    pip install numpy>=1.24.0
    pip install pillow>=10.0.0
    pip install customtkinter>=5.2.0
    pip install pygame>=2.5.0
    pip install matplotlib>=3.7.0
    pip install psutil>=5.9.0
    pip install pyyaml>=6.0.0
    pip install python-dateutil>=2.8.0
    pip install tqdm>=4.65.0
    pip install plyer>=2.1.0
    
    echo ✅ Installation alternative terminée
)

echo.
echo 🎯 Installation du projet en mode développement...
pip install -e .

echo.
echo 📁 Création des dossiers de données...
if not exist "data" mkdir data
if not exist "config" mkdir config
if not exist "logs" mkdir logs
if not exist "backups" mkdir backups
if not exist "exports" mkdir exports

echo.
echo 🔧 Configuration initiale...
if not exist "config\config_default.yaml" (
    echo 🔧 Copie de la configuration par défaut...
    copy "config\config_default.yaml" "config\config_user.yaml" >nul 2>&1
)

echo.
echo 🧪 Test rapide de l'installation...
python -c "
import sys
import cv2
import numpy
import customtkinter
import matplotlib
print('✅ OpenCV:', cv2.__version__)
print('✅ NumPy:', numpy.__version__)
print('✅ CustomTkinter:', customtkinter.__version__)
print('✅ Matplotlib:', matplotlib.__version__)
print('✅ Tous les modules principaux sont fonctionnels!')
"

if %errorLevel% == 0 (
    echo.
    echo 🎉 ===============================================
    echo    INSTALLATION TERMINÉE AVEC SUCCÈS! 
    echo ===============================================
    echo.
    echo 🚀 COMMANDES DISPONIBLES:
    echo    • python gui_multi_windows.py    - Interface principale
    echo    • python monitoring_optimized_fixed.py - Monitoring système  
    echo    • python api_rest.py              - API REST
    echo    • python demo_complete.py         - Démonstration complète
    echo.
    echo 📋 RACCOURCIS CRÉÉS:
    echo    • Double-cliquez sur start_app.bat pour lancer l'application
    echo.
    echo ⚙️  CONFIGURATION:
    echo    • Fichiers de config dans: config/
    echo    • Base de données: faces_database/
    echo    • Logs et exports: logs/ et exports/
    echo.
) else (
    echo.
    echo ❌ ===============================================
    echo    ERREUR LORS DES TESTS
    echo ===============================================
    echo    Consultez install_windows.log pour plus de détails
)

echo.
echo 📝 Création du lanceur d'application...
(
echo @echo off
echo title Reconnaissance Faciale CERDO
echo cd /d "%~dp0"
echo call venv\Scripts\activate.bat
echo python gui_multi_windows.py
echo pause
) > start_app.bat

echo ✅ Lanceur créé: start_app.bat

echo.
echo 📖 Création de la documentation d'utilisation rapide...
(
echo # 🚀 GUIDE DE DÉMARRAGE RAPIDE
echo.
echo ## Installation terminée!
echo L'application Reconnaissance Faciale CERDO v2.1 est maintenant installée.
echo.
echo ## Démarrage
echo 1. Double-cliquez sur `start_app.bat` OU
echo 2. Ouvrez un terminal et tapez: `python gui_multi_windows.py`
echo.
echo ## Fonctionnalités principales
echo - 🎯 Interface moderne avec surveillance vidéo temps réel
echo - 📊 Monitoring système ^(CPU, RAM, FPS^)
echo - 👥 Base de données de visages personnalisable  
echo - 🔊 Notifications sonores et visuelles
echo - 📁 Import/Export de données
echo.
echo ## Support
echo Consultez les fichiers .md du projet pour la documentation complète.
) > DEMARRAGE_RAPIDE.txt

echo ✅ Guide créé: DEMARRAGE_RAPIDE.txt

echo.
echo 🔔 Voulez-vous lancer l'application maintenant?
choice /C YN /M "Lancer Reconnaissance Faciale CERDO? (Y/N)"
if errorlevel 2 goto end

echo.
echo 🚀 Lancement de l'application...
python gui_multi_windows.py

:end
echo.
echo 👋 Installation terminée! 
echo    Vous pouvez fermer cette fenêtre.
pause