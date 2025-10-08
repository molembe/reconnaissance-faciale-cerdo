# 🚀 Reconnaissance Faciale CERDO v2.1

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-green.svg)](https://opencv.org)
[![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.2%2B-orange.svg)](https://github.com/TomSchimansky/CustomTkinter)
[![Windows](https://img.shields.io/badge/Windows-10%2F11-blue.svg)](https://microsoft.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)](README.md)

**Application professionnelle de reconnaissance faciale avec interface moderne et monitoring temps réel des performances système.**

![Interface Principale](https://img.shields.io/badge/Interface-Modern%20GUI-orange.svg)

---

## 🎯 Fonctionnalités principales

### 👁️ **Reconnaissance Faciale Avancée**
- ✅ **Détection temps réel** avec OpenCV optimisé
- ✅ **Reconnaissance offline** - Aucune connexion internet nécessaire
- ✅ **Base de données locale** personnalisable
- ✅ **Multi-visages** - Détection simultanée
- ✅ **Modes multiples** - Détection, reconnaissance, émotions

### 📊 **Interface Moderne Multi-Fenêtres**
- ✅ **CustomTkinter** - Design moderne et professionnel
- ✅ **Thèmes personnalisables** - Sombre/Clair
- ✅ **Animations fluides** et transitions
- ✅ **Interface multi-fenêtres** spécialisées
- ✅ **Notifications système** intégrées

### 📊 **Monitoring Temps Réel**
- ✅ **Surveillance CPU/RAM** en temps réel
- ✅ **Graphiques FPS** avec matplotlib optimisé
- ✅ **Statistiques détections** avancées
- ✅ **Export JSON** des données
- ✅ **Interface sans warnings** matplotlib

### 🚀 **API REST Intégrée**
- ✅ **Serveur Flask** pour intégrations externes
- ✅ **Endpoints RESTful** pour reconnaissance
- ✅ **CORS configuré** pour développement web
- ✅ **Documentation API** intégrée

---

## 📊 Captures d'écran

### Interface Principale
![Interface](https://via.placeholder.com/800x400/1e1e1e/00ff88?text=Interface+Multi-Fenêtres)

### Monitoring Temps Réel
![Monitoring](https://via.placeholder.com/800x400/2e3440/88c0d0?text=Monitoring+CPU%2FRAM%2FFPS)

---

## 🔧 Technologies utilisées

| Technologie | Version | Usage |
|-------------|---------|-------|
| **Python** | 3.8+ | Langage principal |
| **OpenCV** | 4.8+ | Vision par ordinateur |
| **CustomTkinter** | 5.2+ | Interface moderne |
| **Matplotlib** | 3.7+ | Graphiques monitoring |
| **Psutil** | 5.9+ | Monitoring système |
| **Flask** | 2.3+ | API REST |
| **NumPy** | 1.24+ | Calculs matriciels |
| **Pygame** | 2.5+ | Sons et notifications |

## ⚡ Installation rapide

### 🚀 Option 1: Installation automatique (recommandée)
```bash
# Clonez le repository
git clone https://github.com/HopperCerly/reconnaissance-faciale-cerdo.git
cd reconnaissance-faciale-cerdo

# Lancez l'installeur automatique Windows
install_windows.bat

# OU en PowerShell
.\Install-CerdoApp.ps1
```

### 🔧 Option 2: Installation manuelle
```bash
# 1. Créez un environnement virtuel
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 2. Installez les dépendances
pip install -r requirements.txt

# 3. Lancez l'application
python gui_multi_windows.py
```

### 📍 Prérequis système
- **Python** 3.8 ou supérieur
- **Windows** 10/11 (64-bit) - Principale plateforme
- **RAM** 4 GB minimum (8 GB recommandé)
- **Espace disque** 2 GB libre
- **Webcam** USB ou intégrée (optionnelle)

## 🚀 Démarrage rapide

### Interface Principale (Recommandée)
```bash
# Lancez l'interface multi-fenêtres complète
python gui_multi_windows.py
```

### Monitoring Seul
```bash
# Surveillance système temps réel
python monitoring_optimized_fixed.py
```

### API REST
```bash
# Serveur API pour intégrations
python api_rest.py
# Accès: http://localhost:5000
```

### Démonstration Complète
```bash
# Tests de toutes les fonctionnalités
python demo_complete.py
```

### 🔧 Vérification Installation
```bash
# Diagnostic complet de l'installation
python check_installation.py
```

---

## 📁 Structure du projet

```
reconnaissance_faciale_cerdo/
├── 📁 src/                          # Modules principaux
│   ├── face_detector.py             # Détection visages OpenCV
│   ├── face_recognizer_offline.py   # Reconnaissance offline
│   ├── alert_system.py              # Système d'alertes
│   ├── emotion_detector.py          # Détection émotions
│   ├── config_manager.py            # Gestion configuration
│   └── backup_manager.py            # Sauvegardes auto
│
├── 📁 config/                      # Configuration
│   ├── config_default.yaml          # Config par défaut
│   └── profiles.json                # Profils utilisateur
│
├── 📁 faces_database/              # Base de données visages
│   ├── Gracerdo/                    # Exemple personne
│   └── database_info.json           # Métadonnées
│
├── 🐍 gui_multi_windows.py          # Interface principale
├── 🐍 monitoring_optimized_fixed.py # Monitoring optimisé
├── 🐍 api_rest.py                   # API REST Flask
├── 🐍 check_installation.py         # Diagnostic installation
├── 📍 requirements.txt              # Dépendances
├── 🔧 setup.py                      # Installation PyPI
├── 🚀 install_windows.bat           # Installeur Windows
└── 📚 README.md                     # Ce fichier
```

---

## 🔧 Dépannage

### Problèmes fréquents

**❌ "Python non trouvé"**
```bash
# Vérifiez l'installation
python --version
# Ou utilisez: py -3 --version
```

**❌ "Module non trouvé"**
```bash
# Activez l'environnement virtuel
venv\Scripts\activate
# Réinstallez les dépendances
pip install -r requirements.txt --force-reinstall
```

**❌ "Caméra non détectée"**
- Vérifiez qu'aucune autre app n'utilise la caméra
- Testez avec différents ID (0, 1, 2...)
- Redémarrez le système si nécessaire

### 🔍 Diagnostic complet
```bash
python check_installation.py  # Rapport détaillé
```

---

## 🎉 Remerciements

Développé avec passion en Python 🐍

**Librairies principales:**
- [OpenCV](https://opencv.org/) - Computer vision
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Interface moderne  
- [Matplotlib](https://matplotlib.org/) - Graphiques
- [Psutil](https://psutil.readthedocs.io/) - Monitoring système

---

## 📎 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## 📧 Auteur & Support

**Créé par:** Hopper Cerly  
**Version:** 2.1.0  
**Statut:** Production Ready ✅

### 🆘 Besoin d'aide ?
1. Consultez la [documentation](INSTALLATION_GUIDE.md)
2. Vérifiez les [issues existantes](https://github.com/HopperCerly/reconnaissance-faciale-cerdo/issues)
3. Créez une nouvelle issue si nécessaire
4. Exécutez le diagnostic: `python check_installation.py`

---

**⭐ Si ce projet vous plaît, n'hésitez pas à lui donner une étoile !**

[![GitHub stars](https://img.shields.io/github/stars/HopperCerly/reconnaissance-faciale-cerdo.svg?style=social&label=Star)](https://github.com/HopperCerly/reconnaissance-faciale-cerdo)
[![GitHub forks](https://img.shields.io/github/forks/HopperCerly/reconnaissance-faciale-cerdo.svg?style=social&label=Fork)](https://github.com/HopperCerly/reconnaissance-faciale-cerdo/fork)
