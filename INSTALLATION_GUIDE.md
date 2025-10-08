# 🚀 GUIDE D'INSTALLATION COMPLET
# Reconnaissance Faciale CERDO v2.1

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![Windows](https://img.shields.io/badge/Windows-10%2F11-green.svg)](https://windows.microsoft.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table des matières

1. [Prérequis système](#prérequis-système)
2. [Installation automatique (recommandée)](#installation-automatique)
3. [Installation manuelle](#installation-manuelle)
4. [Vérification de l'installation](#vérification)
5. [Configuration](#configuration)
6. [Dépannage](#dépannage)
7. [Désinstallation](#désinstallation)

---

## 🖥️ Prérequis système

### ✅ Configuration minimale
- **Système d'exploitation:** Windows 10/11 (64-bit) 
- **Processeur:** Intel i3 / AMD Ryzen 3 ou équivalent
- **Mémoire vive:** 4 GB RAM minimum (8 GB recommandé)
- **Espace disque:** 2 GB d'espace libre
- **Caméra:** Webcam USB ou intégrée (optionnelle)
- **Résolution:** 1280x720 minimum

### 🎯 Configuration recommandée
- **Processeur:** Intel i5 / AMD Ryzen 5 ou supérieur  
- **Mémoire vive:** 8 GB RAM ou plus
- **Carte graphique:** Dédiée recommandée pour meilleures performances
- **Connexion:** Internet pour installation des dépendances

---

## 🚀 Installation automatique (recommandée)

### Option 1: Script Batch (Simple)
```batch
# Téléchargez le projet
# Double-cliquez sur install_windows.bat
# Suivez les instructions à l'écran
```

### Option 2: PowerShell (Avancé)
```powershell
# Ouvrez PowerShell en tant qu'administrateur
# Naviguez vers le dossier du projet
cd "C:\chemin\vers\reconnaissance_faciale_cerdo"

# Autorisez l'exécution des scripts (une fois)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Lancez l'installation
.\Install-CerdoApp.ps1

# Options avancées:
.\Install-CerdoApp.ps1 -Force          # Force la réinstallation
.\Install-CerdoApp.ps1 -Quiet          # Installation silencieuse
.\Install-CerdoApp.ps1 -SkipPython     # Skip vérification Python
```

### 🎯 Processus automatique
L'installeur automatique effectue les opérations suivantes :

1. **Vérification système** - Python, pip, privilèges
2. **Installation Python** - Téléchargement automatique si absent
3. **Environnement virtuel** - Création isolée
4. **Dépendances** - Installation depuis requirements.txt
5. **Configuration** - Création des dossiers et fichiers
6. **Tests** - Vérification du bon fonctionnement
7. **Raccourcis** - Création des lanceurs

---

## 🛠️ Installation manuelle

Si vous préférez contrôler chaque étape :

### Étape 1: Installation de Python
```batch
# Téléchargez Python 3.8+ depuis python.org
# Installation avec options:
# ✅ Add Python to PATH
# ✅ Install for all users (recommandé)
# ✅ Install pip
```

### Étape 2: Vérification
```batch
python --version    # Doit afficher 3.8+ 
pip --version       # Doit afficher la version pip
```

### Étape 3: Environnement virtuel
```batch
# Dans le dossier du projet
python -m venv venv
venv\Scripts\activate.bat
```

### Étape 4: Installation des dépendances
```batch
# Mise à jour des outils
python -m pip install --upgrade pip setuptools wheel

# Installation des packages
pip install -r requirements.txt

# Vérification
pip list
```

### Étape 5: Installation du projet
```batch
# En mode développement
pip install -e .

# Ou installation classique
python setup.py install
```

### Étape 6: Configuration des dossiers
```batch
mkdir data logs backups exports
copy config\config_default.yaml config\config_user.yaml
```

---

## ✅ Vérification de l'installation

### Test rapide automatique
```batch
python check_installation.py
```

### Tests manuels
```python
# Test des imports principaux
python -c "
import cv2
import numpy as np
import customtkinter as ctk
import matplotlib.pyplot as plt
import psutil
print('✅ Tous les modules importés avec succès!')
"

# Test de la caméra
python -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print('✅ Caméra détectée et fonctionnelle')
    cap.release()
else:
    print('⚠️ Aucune caméra détectée (optionnel)')
"
```

### Test de l'interface
```batch
# Lancement de l'interface principale
python gui_multi_windows.py

# Test du monitoring
python monitoring_optimized_fixed.py

# Test de l'API (optionnel)
python api_rest.py
```

---

## ⚙️ Configuration

### Configuration de base
Le fichier `config/config_user.yaml` contient les paramètres principaux :

```yaml
# Configuration Reconnaissance Faciale CERDO
app:
  name: "Reconnaissance Faciale CERDO"
  version: "2.1.0"
  debug: false

camera:
  device_id: 0              # ID de la caméra (0 = première)
  resolution: [640, 480]    # Résolution par défaut
  fps: 30                   # Images par seconde

detection:
  confidence_threshold: 0.5  # Seuil de confiance
  max_faces: 10             # Nombre max de visages
  save_detections: true     # Sauvegarde automatique

interface:
  theme: "dark"             # dark/light
  language: "fr"            # Langue de l'interface
  notifications: true       # Notifications système
  
monitoring:
  update_interval: 1000     # Intervalle mise à jour (ms)
  max_data_points: 75       # Points de données max
  auto_cleanup: true        # Nettoyage automatique

paths:
  faces_db: "faces_database"
  logs: "logs" 
  backups: "backups"
  exports: "exports"
```

### Configuration avancée

#### Base de données des visages
```
faces_database/
├── PersonneA/
│   ├── photo1.jpg
│   ├── photo2.jpg
│   └── ...
├── PersonneB/
│   └── photo1.jpg
└── database_info.json
```

#### Fichiers de logs
```
logs/
├── app_YYYYMMDD.log          # Logs application
├── monitoring_YYYYMMDD.log   # Logs monitoring
├── api_YYYYMMDD.log          # Logs API
└── errors.log                # Erreurs critiques
```

---

## 🔧 Dépannage

### Problèmes fréquents

#### ❌ "Python non trouvé"
```batch
# Vérifiez l'installation Python
python --version
# Si échec, réinstallez Python avec "Add to PATH"

# Ou utilisez py launcher
py -3 --version
```

#### ❌ "Module non trouvé"
```batch
# Activez l'environnement virtuel
venv\Scripts\activate.bat

# Réinstallez les dépendances
pip install -r requirements.txt --force-reinstall
```

#### ❌ "Erreur OpenCV"
```batch
# Réinstallation OpenCV
pip uninstall opencv-python opencv-contrib-python
pip install opencv-python>=4.8.0
```

#### ❌ "Erreur customtkinter"
```batch
# Mise à jour customtkinter  
pip install --upgrade customtkinter
```

#### ❌ "Caméra non détectée"
- Vérifiez que la caméra n'est pas utilisée par une autre application
- Testez avec l'ID de caméra différent (1, 2...)
- Redémarrez le système si nécessaire

#### ❌ "Erreur de permissions"
```batch
# Lancez en tant qu'administrateur
# Ou modifiez les permissions du dossier
icacls "C:\chemin\vers\projet" /grant Everyone:F
```

### Logs de diagnostic
```batch
# Activer le mode debug
set CERDO_DEBUG=1
python gui_multi_windows.py

# Consulter les logs
type logs\app_%date%.log
```

### Nettoyage et réparation
```batch
# Nettoyage complet
rmdir /s /q venv
rmdir /s /q __pycache__
del *.pyc /s

# Réinstallation propre
.\install_windows.bat
```

---

## 🚀 Utilisation

### Démarrage rapide
```batch
# Méthode 1: Double-clic
start_app.bat

# Méthode 2: Ligne de commande
python gui_multi_windows.py

# Méthode 3: PowerShell  
.\Start-CerdoApp.ps1
```

### Commandes disponibles
```batch
# Interface principale
python gui_multi_windows.py

# Monitoring système
python monitoring_optimized_fixed.py

# API REST
python api_rest.py

# Démonstration complète
python demo_complete.py
```

### Points d'entrée (après installation)
```batch
# Si installé avec setup.py
cerdo-gui           # Interface principale
cerdo-monitoring    # Monitoring système  
cerdo-api           # API REST
cerdo-demo          # Démonstration
```

---

## 📦 Structure du projet installé

```
reconnaissance_faciale_cerdo/
├── 📁 config/                    # Configuration
│   ├── config_default.yaml       # Config par défaut
│   └── config_user.yaml          # Config utilisateur
├── 📁 faces_database/            # Base de données visages
│   ├── PersonneA/
│   └── database_info.json
├── 📁 logs/                      # Journaux
├── 📁 backups/                   # Sauvegardes
├── 📁 exports/                   # Exports
├── 📁 src/                       # Code source modules
├── 📁 venv/                      # Environnement virtuel
├── 🐍 gui_multi_windows.py       # Interface principale
├── 🐍 monitoring_optimized_fixed.py # Monitoring
├── 🐍 api_rest.py                # API REST
├── 📋 requirements.txt           # Dépendances
├── 🔧 setup.py                   # Installation
├── 🚀 install_windows.bat        # Installeur Batch
├── 🚀 Install-CerdoApp.ps1       # Installeur PowerShell
├── 🚀 start_app.bat              # Lanceur
└── 📖 *.md                       # Documentation
```

---

## 🗑️ Désinstallation

### Désinstallation propre
```batch
# Suppression de l'environnement virtuel
rmdir /s /q venv

# Désinstallation pip (si installé)
pip uninstall reconnaissance-faciale-cerdo

# Suppression complète du dossier
cd ..
rmdir /s /q reconnaissance_faciale_cerdo
```

### Nettoyage registre Windows (optionnel)
```batch
# Variables d'environnement Python si installé automatiquement
# Raccourcis bureau si créés
```

---

## 📞 Support technique

### 🆘 Besoin d'aide ?

1. **Documentation:** Consultez les fichiers `.md` du projet
2. **Logs:** Vérifiez `logs/errors.log` pour les erreurs
3. **Tests:** Exécutez `python check_installation.py`
4. **Configuration:** Vérifiez `config/config_user.yaml`

### 📧 Contact
- **Auteur:** Hopper Cerly
- **Version:** 2.1.0
- **Dernière mise à jour:** 2024

---

## 🎉 Félicitations !

Si vous voyez cette section, votre installation de **Reconnaissance Faciale CERDO v2.1** est probablement réussie ! 

🎯 **Prochaines étapes :**
1. Lancez l'application avec `start_app.bat`
2. Configurez votre caméra et base de données
3. Explorez les fonctionnalités de monitoring
4. Consultez les guides d'utilisation détaillés

**Bonne utilisation ! 🚀**