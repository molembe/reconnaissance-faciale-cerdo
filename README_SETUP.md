# 🚀 Reconnaissance Faciale CERDO v2.1 - SETUP COMPLET

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![Windows](https://img.shields.io/badge/Windows-10%2F11-green.svg)](https://windows.microsoft.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)](README.md)

**Application professionnelle de reconnaissance faciale avec interface moderne et monitoring temps réel des performances système.**

---

## 📦 SETUP & INSTALLATION AUTOMATIQUE

### 🚀 Installation Express (1-Click)

#### Option 1: Script Batch Windows
```batch
# 1. Téléchargez le projet
# 2. Double-cliquez sur:
install_windows.bat
```

#### Option 2: PowerShell Moderne
```powershell
# Lancez PowerShell en tant qu'administrateur
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
.\Install-CerdoApp.ps1

# Options avancées:
.\Install-CerdoApp.ps1 -Force     # Réinstallation complète
.\Install-CerdoApp.ps1 -Quiet     # Installation silencieuse  
.\Install-CerdoApp.ps1 -SkipPython # Skip vérification Python
```

---

## 🎯 Processus d'Installation Automatique

L'installeur effectue automatiquement :

1. ✅ **Vérification système** - Python, pip, privilèges Windows
2. ⬇️ **Installation Python** - Téléchargement automatique si absent (Python 3.11)
3. 📦 **Environnement virtuel** - Création isolée dans `/venv`
4. 📋 **Dépendances** - Installation depuis `requirements.txt`
5. 📁 **Structure projet** - Création dossiers `/config`, `/logs`, `/exports`
6. ⚙️ **Configuration** - Copie fichiers YAML par défaut
7. 🧪 **Tests** - Vérification import modules et caméra
8. 🚀 **Raccourcis** - Création `start_app.bat` et lanceurs

---

## 📋 Fichiers du Setup

### 📄 **Fichiers d'Installation**
- `setup.py` - Configuration PyPI/setuptools standard
- `requirements.txt` - Dépendances optimisées essentielles
- `install_windows.bat` - Installeur Batch automatique
- `Install-CerdoApp.ps1` - Installeur PowerShell avancé

### 📖 **Documentation**
- `INSTALLATION_GUIDE.md` - Guide complet d'installation
- `README_SETUP.md` - Ce fichier (setup spécialisé)
- `check_installation.py` - Script diagnostic complet

### 🚀 **Lanceurs**
- `start_app.bat` - Lanceur principal (créé après install)
- `Start-CerdoApp.ps1` - Lanceur PowerShell (créé après install)

---

## 🎛️ Installation Développeur

### Setup environnement développement
```bash
# Clone projet
git clone https://github.com/HopperCerly/reconnaissance-faciale-cerdo.git
cd reconnaissance-faciale-cerdo

# Environnement Python
python -m venv venv
venv\Scripts\activate

# Installation développeur avec outils
pip install -e .[dev]

# Installation dépendances avancées
pip install -r requirements_pro.txt
```

### Tests et développement
```bash
# Vérification installation
python check_installation.py

# Tests unitaires
python -m pytest tests/ -v

# Qualité code
black --check .
flake8 .
mypy src/

# Build package
python setup.py sdist bdist_wheel
```

---

## 🔧 Configuration Points d'Entrée

### Scripts disponibles après installation
```bash
# Via setup.py entry points
cerdo-gui           # Interface principale (gui_multi_windows.py)
cerdo-monitoring    # Monitoring système (monitoring_optimized_fixed.py)
cerdo-api           # API REST (api_rest.py)  
cerdo-demo          # Démonstration (demo_complete.py)
```

### Commandes directes
```batch
# Interface complète
python gui_multi_windows.py

# Monitoring seul  
python monitoring_optimized_fixed.py

# API REST
python api_rest.py --host 0.0.0.0 --port 5000

# Tests complets
python demo_complete.py
```

---

## 📊 Structure Post-Installation

```
reconnaissance_faciale_cerdo/
├── 📦 venv/                          # Environnement virtuel Python
├── 📁 config/                        # Configurations YAML
│   ├── config_default.yaml           # Config par défaut
│   └── config_user.yaml              # Config utilisateur  
├── 📁 faces_database/                # Base de données visages
├── 📁 logs/                          # Journaux application
├── 📁 backups/                       # Sauvegardes auto
├── 📁 exports/                       # Exports données
├── 📁 src/                           # Modules source
├── 🐍 gui_multi_windows.py           # Interface principale
├── 🐍 monitoring_optimized_fixed.py  # Monitoring optimisé
├── 🐍 api_rest.py                    # API REST
├── 🚀 start_app.bat                  # Lanceur créé après install
├── 🚀 Start-CerdoApp.ps1             # Lanceur PS créé après install
├── 📋 requirements.txt               # Dépendances
├── 🔧 setup.py                       # Configuration installation
├── 📖 INSTALLATION_GUIDE.md          # Guide complet
└── 📖 DEMARRAGE_RAPIDE.md            # Guide express
```

---

## ✅ Vérification Post-Installation

### Test automatique complet
```batch
python check_installation.py
```

Le script vérifie :
- ✅ Python 3.8+ installé
- ✅ Pip fonctionnel
- ✅ Environnement virtuel actif
- ✅ Tous les modules importables
- ✅ Structure de fichiers correcte
- ✅ Configuration valide
- ✅ Caméra détectée (optionnel)
- ✅ Performance système acceptable

### Tests manuels rapides
```python
# Test imports essentiels
python -c "
import cv2, numpy, customtkinter, matplotlib, psutil
print('✅ Tous les modules OK!')
print(f'OpenCV: {cv2.__version__}')
print(f'CustomTkinter: {customtkinter.__version__}')
"

# Test caméra
python -c "
import cv2
cap = cv2.VideoCapture(0)
print('✅ Caméra OK!' if cap.isOpened() else '⚠️ Pas de caméra')
cap.release()
"
```

---

## 🚀 Démarrage Post-Installation

### Méthode 1: Raccourcis créés
```batch
start_app.bat              # Double-clic pour lancer
```

### Méthode 2: PowerShell
```powershell
.\Start-CerdoApp.ps1        # Lanceur PowerShell
```

### Méthode 3: Ligne de commande
```batch
# Activez l'environnement virtuel
venv\Scripts\activate

# Lancez l'application
python gui_multi_windows.py
```

---

## 🔧 Dépannage Setup

### ❌ Erreur "Python non trouvé"
```batch
# L'installeur télécharge automatiquement Python
# Ou installez manuellement: python.org
# Assurez-vous "Add to PATH" est coché
```

### ❌ Erreur privilèges Windows
```batch
# Clic droit sur install_windows.bat → "Exécuter en tant qu'administrateur"
# Ou lancez PowerShell en admin
```

### ❌ Erreur modules manquants
```batch
# Réactivez environnement virtuel
venv\Scripts\activate
pip install -r requirements.txt --force-reinstall
```

### ❌ Erreur setup.py
```batch
# Mise à jour outils
pip install --upgrade pip setuptools wheel
pip install -e . --force-reinstall
```

---

## 📦 Distribution & Packaging

### Création package distributable
```bash
# Build wheel
python setup.py bdist_wheel

# Upload PyPI (si configuré)
twine upload dist/*

# Archive complète
python -c "
import shutil
shutil.make_archive('reconnaissance-faciale-cerdo-v2.1', 'zip', '.')
"
```

### Package Windows autonome
```batch
# PyInstaller (si installé)
pip install pyinstaller
pyinstaller --onedir --windowed gui_multi_windows.py

# Ou utiliser l'installeur pour distribution
copy install_windows.bat dist/
copy requirements.txt dist/
```

---

## 📞 Support Setup

### 🆘 Problème d'installation ?

1. **Logs détaillés** : Consultez `install_error.log` si créé
2. **Diagnostic** : `python check_installation.py`
3. **Documentation** : [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)
4. **Reset complet** : Supprimez `/venv` et relancez installeur

### 📧 Contact Support
- **Développeur** : Hopper Cerly
- **Version Setup** : 2.1.0
- **Compatibilité** : Windows 10/11, Python 3.8+

---

## 🎉 Installation Terminée !

Si vous voyez cette section, votre setup est prêt ! 

### 🎯 Prochaines étapes :
1. ✅ **Lancez** l'app avec `start_app.bat`
2. 🔧 **Configurez** votre caméra et préférences  
3. 👥 **Ajoutez** des visages à la base de données
4. 📊 **Explorez** le monitoring système temps réel
5. 📖 **Consultez** les guides d'utilisation

**Bonne utilisation de Reconnaissance Faciale CERDO v2.1 ! 🚀**