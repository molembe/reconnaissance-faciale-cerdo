#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de vérification d'installation - Reconnaissance Faciale CERDO v2.1
========================================================================

Ce script vérifie que tous les composants sont correctement installés
et fonctionnels pour l'application de reconnaissance faciale.

Usage: python check_installation.py
Auteur: Hopper Cerly
"""

import sys
import os
import platform
import subprocess
from pathlib import Path
from datetime import datetime

# Couleurs pour la console
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

    @staticmethod
    def success(text): return f"{Colors.GREEN}✅ {text}{Colors.END}"
    @staticmethod
    def warning(text): return f"{Colors.YELLOW}⚠️ {text}{Colors.END}"
    @staticmethod
    def error(text): return f"{Colors.RED}❌ {text}{Colors.END}"
    @staticmethod
    def info(text): return f"{Colors.CYAN}ℹ️ {text}{Colors.END}"
    @staticmethod
    def progress(text): return f"{Colors.BLUE}🔄 {text}{Colors.END}"

def print_header():
    """Affiche l'en-tête du script"""
    print(f"{Colors.BOLD}{Colors.CYAN}")
    print("=" * 70)
    print("   🚀 VÉRIFICATION INSTALLATION - RECONNAISSANCE FACIALE CERDO")
    print("=" * 70)
    print(f"   Version: 2.1.0")
    print(f"   Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Système: {platform.system()} {platform.release()}")
    print("=" * 70)
    print(f"{Colors.END}")

def check_python():
    """Vérifie l'installation Python"""
    print(Colors.progress("Vérification de Python..."))
    
    try:
        version = sys.version_info
        version_str = f"{version.major}.{version.minor}.{version.micro}"
        
        if version >= (3, 8):
            print(Colors.success(f"Python {version_str} détecté"))
            return True
        else:
            print(Colors.error(f"Python {version_str} trop ancien (3.8+ requis)"))
            return False
    except Exception as e:
        print(Colors.error(f"Erreur Python: {e}"))
        return False

def check_pip():
    """Vérifie pip"""
    print(Colors.progress("Vérification de pip..."))
    
    try:
        result = subprocess.run([sys.executable, '-m', 'pip', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            pip_version = result.stdout.strip().split()[1]
            print(Colors.success(f"pip {pip_version} détecté"))
            return True
        else:
            print(Colors.error("pip non trouvé"))
            return False
    except Exception as e:
        print(Colors.error(f"Erreur pip: {e}"))
        return False

def check_virtual_env():
    """Vérifie l'environnement virtuel"""
    print(Colors.progress("Vérification de l'environnement virtuel..."))
    
    venv_path = Path("venv")
    if venv_path.exists():
        if (venv_path / "Scripts" / "activate.bat").exists():
            print(Colors.success("Environnement virtuel Windows détecté"))
            return True
        elif (venv_path / "bin" / "activate").exists():
            print(Colors.success("Environnement virtuel Unix/Linux détecté"))
            return True
        else:
            print(Colors.warning("Dossier venv existe mais semble incomplet"))
            return False
    else:
        print(Colors.warning("Environnement virtuel non trouvé (optionnel)"))
        return False

def check_required_modules():
    """Vérifie les modules Python requis"""
    print(Colors.progress("Vérification des modules Python..."))
    
    required_modules = {
        'cv2': 'opencv-python',
        'numpy': 'numpy', 
        'customtkinter': 'customtkinter',
        'matplotlib': 'matplotlib',
        'psutil': 'psutil',
        'yaml': 'pyyaml',
        'PIL': 'pillow',
        'pygame': 'pygame'
    }
    
    missing_modules = []
    success_count = 0
    
    for module, package in required_modules.items():
        try:
            __import__(module)
            print(Colors.success(f"Module {module} importé"))
            success_count += 1
        except ImportError:
            print(Colors.error(f"Module {module} manquant (package: {package})"))
            missing_modules.append(package)
    
    print(f"\n📊 Modules: {success_count}/{len(required_modules)} importés avec succès")
    
    if missing_modules:
        print(Colors.warning("Modules manquants à installer:"))
        for package in missing_modules:
            print(f"   pip install {package}")
        return False
    
    return True

def check_optional_modules():
    """Vérifie les modules optionnels"""
    print(Colors.progress("Vérification des modules optionnels..."))
    
    optional_modules = {
        'flask': 'flask (API REST)',
        'requests': 'requests (HTTP client)',
        'plyer': 'plyer (notifications)',
        'dateutil': 'python-dateutil (dates)',
        'tqdm': 'tqdm (barres de progression)'
    }
    
    for module, description in optional_modules.items():
        try:
            __import__(module)
            print(Colors.success(f"Module optionnel {module} disponible"))
        except ImportError:
            print(Colors.warning(f"Module optionnel {module} manquant ({description})"))

def check_camera():
    """Test de la caméra"""
    print(Colors.progress("Test de la caméra..."))
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                height, width = frame.shape[:2]
                print(Colors.success(f"Caméra fonctionnelle ({width}x{height})"))
                cap.release()
                return True
            else:
                print(Colors.warning("Caméra détectée mais échec de lecture"))
                cap.release()
                return False
        else:
            print(Colors.warning("Aucune caméra détectée (fonctionnement possible sans)"))
            return False
    except Exception as e:
        print(Colors.error(f"Erreur test caméra: {e}"))
        return False

def check_project_structure():
    """Vérifie la structure du projet"""
    print(Colors.progress("Vérification de la structure du projet..."))
    
    required_files = [
        "gui_multi_windows.py",
        "monitoring_optimized_fixed.py", 
        "requirements.txt",
        "setup.py"
    ]
    
    required_dirs = [
        "src",
        "config",
        "faces_database"
    ]
    
    optional_dirs = [
        "logs",
        "backups", 
        "exports",
        "data"
    ]
    
    missing_files = []
    missing_dirs = []
    
    # Vérification des fichiers
    for file_name in required_files:
        if Path(file_name).exists():
            print(Colors.success(f"Fichier {file_name} présent"))
        else:
            print(Colors.error(f"Fichier {file_name} manquant"))
            missing_files.append(file_name)
    
    # Vérification des dossiers obligatoires
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(Colors.success(f"Dossier {dir_name}/ présent"))
        else:
            print(Colors.error(f"Dossier {dir_name}/ manquant"))
            missing_dirs.append(dir_name)
    
    # Vérification des dossiers optionnels
    for dir_name in optional_dirs:
        if Path(dir_name).exists():
            print(Colors.success(f"Dossier optionnel {dir_name}/ présent"))
        else:
            print(Colors.warning(f"Dossier optionnel {dir_name}/ absent (sera créé au besoin)"))
    
    return len(missing_files) == 0 and len(missing_dirs) == 0

def check_config_files():
    """Vérifie les fichiers de configuration"""
    print(Colors.progress("Vérification des configurations..."))
    
    config_dir = Path("config")
    if not config_dir.exists():
        print(Colors.error("Dossier config/ manquant"))
        return False
    
    default_config = config_dir / "config_default.yaml"
    user_config = config_dir / "config_user.yaml"
    
    if default_config.exists():
        print(Colors.success("Configuration par défaut présente"))
        
        if not user_config.exists():
            print(Colors.warning("Configuration utilisateur manquante"))
            print(Colors.info("Suggestion: copiez config_default.yaml vers config_user.yaml"))
        else:
            print(Colors.success("Configuration utilisateur présente"))
            
        return True
    else:
        print(Colors.error("Configuration par défaut manquante"))
        return False

def test_imports():
    """Test d'import des modules principaux"""
    print(Colors.progress("Test d'importation des modules principaux..."))
    
    tests = [
        ("OpenCV", "import cv2; print(f'OpenCV {cv2.__version__}')"),
        ("NumPy", "import numpy as np; print(f'NumPy {np.__version__}')"),
        ("CustomTkinter", "import customtkinter as ctk; print(f'CustomTkinter {ctk.__version__}')"),
        ("Matplotlib", "import matplotlib; print(f'Matplotlib {matplotlib.__version__}')"),
        ("Psutil", "import psutil; print(f'Psutil {psutil.__version__}')"),
    ]
    
    success_count = 0
    
    for name, test_code in tests:
        try:
            exec(test_code)
            print(Colors.success(f"{name} importé et version affichée"))
            success_count += 1
        except Exception as e:
            print(Colors.error(f"Erreur {name}: {e}"))
    
    return success_count == len(tests)

def performance_test():
    """Test de performance basique"""
    print(Colors.progress("Test de performance..."))
    
    try:
        import time
        import numpy as np
        
        # Test CPU
        start_time = time.time()
        _ = np.random.random((1000, 1000)).dot(np.random.random((1000, 1000)))
        cpu_time = time.time() - start_time
        
        if cpu_time < 1.0:
            print(Colors.success(f"Performance CPU correcte ({cpu_time:.3f}s)"))
        elif cpu_time < 3.0:
            print(Colors.warning(f"Performance CPU acceptable ({cpu_time:.3f}s)"))
        else:
            print(Colors.warning(f"Performance CPU lente ({cpu_time:.3f}s)"))
        
        # Test mémoire
        import psutil
        memory = psutil.virtual_memory()
        available_gb = memory.available / (1024**3)
        
        if available_gb >= 2:
            print(Colors.success(f"Mémoire disponible suffisante ({available_gb:.1f} GB)"))
        else:
            print(Colors.warning(f"Mémoire disponible limitée ({available_gb:.1f} GB)"))
        
        return True
    except Exception as e:
        print(Colors.error(f"Erreur test performance: {e}"))
        return False

def generate_report(results):
    """Génère un rapport de diagnostic"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}📋 RAPPORT DE DIAGNOSTIC{Colors.END}")
    print("=" * 50)
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    success_rate = (passed_tests / total_tests) * 100
    
    # Statut global
    if success_rate >= 90:
        status = Colors.success("EXCELLENT - Installation complète")
    elif success_rate >= 70:
        status = Colors.warning("BON - Installation fonctionnelle avec quelques manques")
    elif success_rate >= 50:
        status = Colors.warning("MOYEN - Installation partielle, corrections nécessaires")
    else:
        status = Colors.error("CRITIQUE - Installation incomplète")
    
    print(f"Statut global: {status}")
    print(f"Tests réussis: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
    print()
    
    # Détail des tests
    for test_name, result in results.items():
        icon = "✅" if result else "❌"
        print(f"{icon} {test_name}")
    
    print("\n" + "=" * 50)
    
    # Recommandations
    if success_rate < 100:
        print(f"\n{Colors.BOLD}📝 RECOMMANDATIONS:{Colors.END}")
        
        if not results.get("Modules Python", True):
            print("• Installez les modules manquants: pip install -r requirements.txt")
        
        if not results.get("Structure projet", True):
            print("• Vérifiez que tous les fichiers du projet sont présents")
        
        if not results.get("Configuration", True):
            print("• Copiez config_default.yaml vers config_user.yaml")
        
        if not results.get("Environnement virtuel", True):
            print("• Créez un environnement virtuel: python -m venv venv")
        
        print("• Consultez INSTALLATION_GUIDE.md pour plus de détails")
    
    # Sauvegarde du rapport
    try:
        report_file = f"diagnostic_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"Rapport de diagnostic - {datetime.now()}\n")
            f.write("=" * 50 + "\n")
            f.write(f"Tests réussis: {passed_tests}/{total_tests} ({success_rate:.1f}%)\n\n")
            for test_name, result in results.items():
                f.write(f"{'✅' if result else '❌'} {test_name}\n")
        
        print(f"\n💾 Rapport sauvegardé: {report_file}")
    except:
        pass

def main():
    """Fonction principale"""
    print_header()
    
    # Exécution des tests
    tests = {
        "Python": check_python(),
        "Pip": check_pip(),
        "Environnement virtuel": check_virtual_env(),
        "Modules Python": check_required_modules(),
        "Caméra": check_camera(),
        "Structure projet": check_project_structure(),
        "Configuration": check_config_files(),
        "Import modules": test_imports(),
        "Performance": performance_test()
    }
    
    # Vérification des modules optionnels (informatif seulement)
    check_optional_modules()
    
    # Génération du rapport
    generate_report(tests)
    
    # Code de sortie
    success_rate = sum(tests.values()) / len(tests)
    if success_rate >= 0.8:
        print(f"\n{Colors.success('🎉 Installation vérifiée avec succès!')}")
        sys.exit(0)
    else:
        print(f"\n{Colors.error('❌ Installation incomplète - Consultez les recommandations')}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        msg = "⏹️ Vérification interrompue par l'utilisateur"
        print(f"\n{Colors.warning(msg)}")
        sys.exit(130)
    except Exception as e:
        msg = f"❌ Erreur critique: {e}"
        print(f"\n{Colors.error(msg)}")
        sys.exit(1)
