# =====================================================================
# INSTALLEUR POWERSHELL - RECONNAISSANCE FACIALE CERDO v2.1
# =====================================================================
# Installation moderne pour Windows 10/11 avec PowerShell
# Auteur: Hopper Cerly
# Usage: .\Install-CerdoApp.ps1
# =====================================================================

param(
    [switch]$SkipPython,
    [switch]$Force,
    [switch]$Quiet,
    [string]$InstallPath = (Get-Location).Path
)

# Configuration
$ErrorActionPreference = "Stop"
$ProgressPreference = "Continue"

# Couleurs pour la console
function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    Write-Host $Message -ForegroundColor $Color
}

function Write-Success { param([string]$Message) Write-ColorOutput "✅ $Message" "Green" }
function Write-Error { param([string]$Message) Write-ColorOutput "❌ $Message" "Red" }
function Write-Warning { param([string]$Message) Write-ColorOutput "⚠️ $Message" "Yellow" }
function Write-Info { param([string]$Message) Write-ColorOutput "ℹ️ $Message" "Cyan" }
function Write-Progress { param([string]$Message) Write-ColorOutput "🔄 $Message" "Blue" }

# Banner
Clear-Host
Write-ColorOutput @"
===============================================================
   🚀 RECONNAISSANCE FACIALE CERDO - INSTALLEUR v2.1
===============================================================
   Installation PowerShell pour Windows 10/11
   Auteur: Hopper Cerly
===============================================================
"@ "Magenta"

# Vérification des privilèges
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Warning "Privilèges administrateur recommandés"
    Write-Info "Relancez PowerShell en tant qu'administrateur pour une installation optimale"
    
    if (-not $Force) {
        $continue = Read-Host "Continuer sans privilèges admin? (y/N)"
        if ($continue -ne "y" -and $continue -ne "Y") {
            exit 1
        }
    }
} else {
    Write-Success "Privilèges administrateur détectés"
}

# Vérification de PowerShell version
if ($PSVersionTable.PSVersion.Major -lt 5) {
    Write-Error "PowerShell 5.0 ou supérieur requis. Version actuelle: $($PSVersionTable.PSVersion)"
    exit 1
}

Write-Success "PowerShell $($PSVersionTable.PSVersion) détecté"

try {
    # Vérification Python
    if (-not $SkipPython) {
        Write-Progress "Vérification de Python..."
        
        try {
            $pythonVersion = python --version 2>&1
            if ($LASTEXITCODE -eq 0) {
                Write-Success "Python détecté: $pythonVersion"
            } else {
                throw "Python non trouvé"
            }
        } catch {
            Write-Warning "Python non détecté"
            Write-Progress "Installation automatique de Python..."
            
            # Télécharger et installer Python
            $pythonUrl = "https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe"
            $pythonInstaller = Join-Path $env:TEMP "python-installer.exe"
            
            Write-Progress "Téléchargement Python 3.11.9..."
            Invoke-WebRequest -Uri $pythonUrl -OutFile $pythonInstaller -UseBasicParsing
            
            Write-Progress "Installation Python..."
            Start-Process -FilePath $pythonInstaller -ArgumentList "/quiet", "InstallAllUsers=1", "PrependPath=1", "Include_test=0" -Wait
            
            Remove-Item $pythonInstaller -Force
            
            # Actualiser les variables d'environnement
            $env:PATH = [System.Environment]::GetEnvironmentVariable("PATH", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH", "User")
            
            Write-Success "Python installé avec succès!"
        }
    }

    # Vérification pip
    Write-Progress "Vérification de pip..."
    try {
        $pipVersion = pip --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Success "pip détecté: $pipVersion"
        } else {
            throw "pip non trouvé"
        }
    } catch {
        Write-Progress "Installation de pip..."
        python -m ensurepip --upgrade
        Write-Success "pip installé"
    }

    # Mise à jour des outils
    Write-Progress "Mise à jour de pip et outils..."
    python -m pip install --upgrade pip setuptools wheel --quiet
    Write-Success "Outils mis à jour"

    # Environnement virtuel
    $venvPath = Join-Path $InstallPath "venv"
    
    if (Test-Path $venvPath) {
        Write-Warning "Environnement virtuel existe déjà: $venvPath"
        if (-not $Force) {
            $recreate = Read-Host "Recréer l'environnement virtuel? (y/N)"
            if ($recreate -eq "y" -or $recreate -eq "Y") {
                Remove-Item $venvPath -Recurse -Force
            }
        } else {
            Remove-Item $venvPath -Recurse -Force
        }
    }

    if (-not (Test-Path $venvPath)) {
        Write-Progress "Création de l'environnement virtuel..."
        python -m venv $venvPath
        Write-Success "Environnement virtuel créé: $venvPath"
    }

    # Activation environnement virtuel
    $activateScript = Join-Path $venvPath "Scripts\Activate.ps1"
    if (Test-Path $activateScript) {
        Write-Progress "Activation de l'environnement virtuel..."
        & $activateScript
        Write-Success "Environnement virtuel activé"
    }

    # Installation des dépendances
    $requirementsFile = Join-Path $InstallPath "requirements.txt"
    if (Test-Path $requirementsFile) {
        Write-Progress "Installation des dépendances depuis requirements.txt..."
        
        try {
            pip install -r $requirementsFile --quiet
            Write-Success "Dépendances installées avec succès"
        } catch {
            Write-Warning "Certains packages ont échoué, installation alternative..."
            
            # Installation package par package
            $essentialPackages = @(
                "opencv-python>=4.8.0",
                "numpy>=1.24.0", 
                "pillow>=10.0.0",
                "customtkinter>=5.2.0",
                "pygame>=2.5.0",
                "matplotlib>=3.7.0",
                "psutil>=5.9.0",
                "pyyaml>=6.0.0",
                "python-dateutil>=2.8.0",
                "tqdm>=4.65.0",
                "plyer>=2.1.0"
            )
            
            foreach ($package in $essentialPackages) {
                Write-Progress "Installation: $package"
                pip install $package --quiet
            }
            
            Write-Success "Installation alternative terminée"
        }
    } else {
        Write-Warning "Fichier requirements.txt non trouvé"
    }

    # Installation du projet
    Write-Progress "Installation du projet en mode développement..."
    pip install -e . --quiet
    Write-Success "Projet installé"

    # Création des dossiers
    Write-Progress "Création des dossiers de données..."
    $folders = @("data", "logs", "backups", "exports")
    foreach ($folder in $folders) {
        $folderPath = Join-Path $InstallPath $folder
        if (-not (Test-Path $folderPath)) {
            New-Item -ItemType Directory -Path $folderPath -Force | Out-Null
            Write-Success "Dossier créé: $folder/"
        }
    }

    # Configuration
    $configPath = Join-Path $InstallPath "config"
    $defaultConfig = Join-Path $configPath "config_default.yaml"
    $userConfig = Join-Path $configPath "config_user.yaml"
    
    if ((Test-Path $defaultConfig) -and (-not (Test-Path $userConfig))) {
        Write-Progress "Copie de la configuration par défaut..."
        Copy-Item $defaultConfig $userConfig
        Write-Success "Configuration utilisateur créée"
    }

    # Tests de l'installation
    Write-Progress "Tests de l'installation..."
    $testScript = @"
import sys
try:
    import cv2
    import numpy
    import customtkinter
    import matplotlib
    print('✅ OpenCV:', cv2.__version__)
    print('✅ NumPy:', numpy.__version__)
    print('✅ CustomTkinter:', customtkinter.__version__)
    print('✅ Matplotlib:', matplotlib.__version__)
    print('✅ Tous les modules principaux sont fonctionnels!')
    sys.exit(0)
except Exception as e:
    print('❌ Erreur:', str(e))
    sys.exit(1)
"@

    $testResult = python -c $testScript 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Tests réussis:"
        Write-Host $testResult
    } else {
        Write-Error "Erreur lors des tests:"
        Write-Host $testResult
        throw "Tests échoués"
    }

    # Création des raccourcis
    Write-Progress "Création des raccourcis de lancement..."
    
    # Script batch
    $startScript = @"
@echo off
title Reconnaissance Faciale CERDO
cd /d "%~dp0"
call venv\Scripts\activate.bat
python gui_multi_windows.py
pause
"@
    $startScript | Out-File -FilePath (Join-Path $InstallPath "start_app.bat") -Encoding ASCII
    
    # Script PowerShell
    $startPS = @"
# Lanceur PowerShell pour Reconnaissance Faciale CERDO
Set-Location -Path `$PSScriptRoot
& .\venv\Scripts\Activate.ps1
python gui_multi_windows.py
"@
    $startPS | Out-File -FilePath (Join-Path $InstallPath "Start-CerdoApp.ps1") -Encoding UTF8

    Write-Success "Raccourcis créés: start_app.bat & Start-CerdoApp.ps1"

    # Documentation rapide
    $quickGuide = @"
# 🚀 GUIDE DE DÉMARRAGE RAPIDE - RECONNAISSANCE FACIALE CERDO v2.1

## Installation terminée avec succès! ✅

### Démarrage rapide:
1. **Double-cliquez sur `start_app.bat`** (méthode recommandée)
2. **OU en PowerShell:** `.\Start-CerdoApp.ps1`  
3. **OU en ligne de commande:** `python gui_multi_windows.py`

### Fonctionnalités principales:
- 🎯 **Interface moderne** avec surveillance vidéo temps réel
- 📊 **Monitoring système** (CPU, RAM, FPS) 
- 👥 **Base de données** de visages personnalisable
- 🔊 **Notifications** sonores et visuelles système
- 📁 **Import/Export** de données et configurations
- 🚀 **API REST** pour intégrations externes

### Structure des dossiers:
- `config/` - Fichiers de configuration
- `faces_database/` - Base de données des visages
- `logs/` - Journaux d'activité  
- `backups/` - Sauvegardes automatiques
- `exports/` - Données exportées

### Commandes disponibles:
- `python gui_multi_windows.py` - Interface principale
- `python monitoring_optimized_fixed.py` - Monitoring système
- `python api_rest.py` - API REST
- `python demo_complete.py` - Démonstration complète

### Support technique:
Consultez la documentation complète dans les fichiers .md du projet.

---
Installation réalisée le: $(Get-Date)
Version: 2.1.0
Système: Windows $([Environment]::OSVersion.Version)
PowerShell: $($PSVersionTable.PSVersion)
"@

    $quickGuide | Out-File -FilePath (Join-Path $InstallPath "DEMARRAGE_RAPIDE.md") -Encoding UTF8
    Write-Success "Guide créé: DEMARRAGE_RAPIDE.md"

    # Succès final
    Write-ColorOutput @"

🎉 ===============================================
   INSTALLATION TERMINÉE AVEC SUCCÈS! 
===============================================

🚀 PRÊT À UTILISER:
   • Double-cliquez sur start_app.bat
   • OU: .\Start-CerdoApp.ps1

📋 FONCTIONNALITÉS ACTIVÉES:
   • Interface moderne CustomTkinter
   • Monitoring temps réel CPU/RAM/FPS  
   • Base de données des visages
   • Notifications système
   • API REST optionnelle

📁 DOSSIERS CRÉÉS:
   • config/ - Configurations
   • logs/ - Journaux
   • backups/ - Sauvegardes
   • exports/ - Exports

===============================================
"@ "Green"

    # Proposition de lancement
    if (-not $Quiet) {
        $launch = Read-Host "Voulez-vous lancer l'application maintenant? (Y/n)"
        if ($launch -ne "n" -and $launch -ne "N") {
            Write-Progress "Lancement de Reconnaissance Faciale CERDO..."
            python gui_multi_windows.py
        }
    }

} catch {
    Write-Error "Erreur lors de l'installation: $_"
    Write-Warning "Consultez les logs pour plus de détails"
    
    # Log de l'erreur
    $errorLog = Join-Path $InstallPath "install_error.log"
    $_ | Out-File -FilePath $errorLog -Append -Encoding UTF8
    
    exit 1
} finally {
    Write-Info "Installation terminée. Vous pouvez fermer PowerShell."
}