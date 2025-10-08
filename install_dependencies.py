#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script d'installation progressive des dépendances pour l'app de reconnaissance faciale.
Installe les modules par ordre de priorité avec gestion d'erreurs.

Author: Hopper Cerly
Date: 2025-10-08
"""

import subprocess
import sys
import time
from typing import List, Dict, Tuple
import importlib


class DependencyInstaller:
    """Gestionnaire d'installation des dépendances par priorité."""
    
    def __init__(self):
        self.installed_packages = []
        self.failed_packages = []
        
        # Définition des groupes par priorité
        self.priority_groups = {
            "CRITIQUE": [
                # Modules essentiels pour l'app de base
                ("customtkinter>=5.2.0", "Interface moderne"),
                ("schedule>=1.2.0", "Tâches programmées"),
                ("psutil>=5.9.0", "Monitoring système"),
                ("python-dotenv>=1.0.0", "Variables environnement"),
                ("tqdm>=4.65.0", "Barres de progression"),
            ],
            
            "RECOGNITION_AVANCEE": [
                # Reconnaissance faciale professionnelle
                ("dlib>=19.24.0", "Machine learning visages"),
                ("face-recognition>=1.3.0", "Recognition FaceNet/dlib"),
                ("mediapipe>=0.10.0", "ML temps réel Google"),
                ("scikit-learn>=1.3.0", "Algorithmes ML"),
                ("scipy>=1.10.0", "Calculs scientifiques"),
            ],
            
            "BASE_DONNEES": [
                # Base de données et persistance
                ("sqlalchemy>=2.0.0", "ORM professionnel"),
                ("pandas>=2.0.0", "Manipulation données"),
                ("redis>=4.6.0", "Cache mémoire"),
            ],
            
            "API_WEB": [
                # APIs et web services
                ("flask>=2.3.0", "API REST"),
                ("flask-cors>=4.0.0", "CORS pour API"),
                ("flask-jwt-extended>=4.5.0", "JWT auth"),
                ("requests>=2.31.0", "HTTP requests"),
                ("fastapi>=0.100.0", "API moderne"),
                ("uvicorn>=0.23.0", "ASGI server"),
            ],
            
            "SECURITE": [
                # Sécurité et cryptographie
                ("cryptography>=41.0.0", "Chiffrement"),
                ("passlib>=1.7.0", "Hash passwords"),
                ("bcrypt>=4.0.0", "Hash sécurisé"),
                ("pyjwt>=2.8.0", "JWT tokens"),
            ],
            
            "VISUALISATION": [
                # Graphiques et visualisations
                ("matplotlib>=3.7.0", "Graphiques"),
                ("seaborn>=0.12.0", "Visualisations stats"),
                ("rich>=13.4.0", "Terminal enrichi"),
                ("coloredlogs>=15.0.0", "Logs colorés"),
            ],
            
            "NOTIFICATIONS": [
                # Communications et notifications
                ("plyer>=2.1.0", "Notifications système"),
                ("win10toast>=0.9", "Notifications Windows"),
                ("tkinter-tooltip>=2.1.0", "Tooltips avancés"),
            ],
            
            "FORMATS": [
                # Formats de fichiers
                ("openpyxl>=3.1.0", "Excel"),
                ("python-docx>=0.8.0", "Word docs"),
                ("reportlab>=4.0.0", "PDF generation"),
                ("py7zr>=0.20.0", "7zip support"),
            ],
            
            "DEVELOPMENT": [
                # Outils de développement
                ("pytest>=7.4.0", "Tests unitaires"),
                ("black>=23.7.0", "Formatage code"),
                ("flake8>=6.0.0", "Linting"),
                ("loguru>=0.7.0", "Logging avancé"),
            ],
            
            "PERFORMANCE": [
                # Optimisation et performance
                ("numba>=0.57.0", "JIT compilation"),
                ("joblib>=1.3.0", "Parallélisme"),
                ("watchdog>=3.0.0", "Surveillance fichiers"),
            ]
        }
    
    def check_package_installed(self, package_name: str) -> bool:
        """Vérifie si un package est déjà installé."""
        try:
            # Extraire le nom du package (sans version)
            clean_name = package_name.split(">=")[0].split("==")[0]
            importlib.import_module(clean_name.replace("-", "_"))
            return True
        except ImportError:
            try:
                # Essayer avec le nom original
                importlib.import_module(clean_name)
                return True
            except ImportError:
                return False
    
    def install_package(self, package: str, description: str) -> Tuple[bool, str]:
        """Installe un package individuel."""
        print(f"  📦 Installation: {package} - {description}")
        
        # Vérifier si déjà installé
        if self.check_package_installed(package):
            print(f"  ✅ Déjà installé: {package}")
            return True, "Déjà installé"
        
        try:
            # Commande d'installation
            cmd = [sys.executable, "-m", "pip", "install", package, "--upgrade"]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes max par package
            )
            
            if result.returncode == 0:
                print(f"  ✅ Installé: {package}")
                self.installed_packages.append((package, description))
                return True, "Installé avec succès"
            else:
                error_msg = result.stderr.strip() or result.stdout.strip()
                print(f"  ❌ Échec: {package} - {error_msg[:100]}...")
                self.failed_packages.append((package, description, error_msg))
                return False, error_msg
                
        except subprocess.TimeoutExpired:
            error_msg = "Timeout (> 5 minutes)"
            print(f"  ⏰ Timeout: {package}")
            self.failed_packages.append((package, description, error_msg))
            return False, error_msg
            
        except Exception as e:
            error_msg = str(e)
            print(f"  💥 Erreur: {package} - {error_msg}")
            self.failed_packages.append((package, description, error_msg))
            return False, error_msg
    
    def install_group(self, group_name: str, packages: List[Tuple[str, str]]) -> Dict:
        """Installe un groupe de packages."""
        print(f"\n🔧 INSTALLATION GROUPE: {group_name}")
        print("=" * 50)
        
        results = {
            "group": group_name,
            "total": len(packages),
            "success": 0,
            "failed": 0,
            "skipped": 0
        }
        
        for package, description in packages:
            try:
                success, message = self.install_package(package, description)
                if success:
                    if "Déjà installé" in message:
                        results["skipped"] += 1
                    else:
                        results["success"] += 1
                else:
                    results["failed"] += 1
                
                # Petite pause entre les installations
                time.sleep(1)
                
            except KeyboardInterrupt:
                print(f"\n⚠️ Interruption utilisateur lors de l'installation de {package}")
                break
            except Exception as e:
                print(f"  💥 Erreur inattendue: {package} - {e}")
                results["failed"] += 1
        
        # Résumé du groupe
        print(f"\n📊 RÉSUMÉ {group_name}:")
        print(f"  ✅ Installés: {results['success']}")
        print(f"  ⚡ Déjà présents: {results['skipped']}")
        print(f"  ❌ Échecs: {results['failed']}")
        print(f"  📈 Taux de succès: {((results['success'] + results['skipped']) / results['total'] * 100):.1f}%")
        
        return results
    
    def interactive_install(self):
        """Installation interactive par groupes."""
        print("🚀 INSTALLATION DÉPENDANCES RECONNAISSANCE FACIALE PRO")
        print("=" * 60)
        print("Cette installation se fait par groupes de priorité.")
        print("Vous pouvez choisir quels groupes installer.\n")
        
        total_results = []
        
        for group_name, packages in self.priority_groups.items():
            # Demander confirmation pour chaque groupe
            print(f"\n📋 Groupe: {group_name}")
            print(f"   Contient {len(packages)} packages:")
            for pkg, desc in packages[:3]:  # Afficher les 3 premiers
                print(f"   • {pkg.split('>=')[0]} - {desc}")
            if len(packages) > 3:
                print(f"   • ... et {len(packages) - 3} autres")
            
            choice = input(f"\n❓ Installer le groupe {group_name}? (o/n/q pour quitter): ").lower().strip()
            
            if choice == 'q':
                print("⚠️ Installation interrompue par l'utilisateur.")
                break
            elif choice in ['o', 'oui', 'y', 'yes', '']:
                result = self.install_group(group_name, packages)
                total_results.append(result)
            else:
                print(f"⏭️ Groupe {group_name} ignoré.")
        
        return total_results
    
    def install_essentials_only(self):
        """Installation automatique des modules critiques seulement."""
        print("⚡ INSTALLATION RAPIDE - MODULES CRITIQUES SEULEMENT")
        print("=" * 55)
        
        essential_groups = ["CRITIQUE", "RECOGNITION_AVANCEE"]
        results = []
        
        for group_name in essential_groups:
            if group_name in self.priority_groups:
                result = self.install_group(group_name, self.priority_groups[group_name])
                results.append(result)
        
        return results
    
    def show_final_report(self, results: List[Dict]):
        """Affiche le rapport final d'installation."""
        print("\n" + "=" * 60)
        print("📊 RAPPORT FINAL D'INSTALLATION")
        print("=" * 60)
        
        total_packages = sum(r["total"] for r in results)
        total_success = sum(r["success"] for r in results)
        total_skipped = sum(r["skipped"] for r in results)
        total_failed = sum(r["failed"] for r in results)
        
        print(f"\n📈 STATISTIQUES GLOBALES:")
        print(f"  📦 Total packages traités: {total_packages}")
        print(f"  ✅ Nouveaux installés: {total_success}")
        print(f"  ⚡ Déjà présents: {total_skipped}")
        print(f"  ❌ Échecs: {total_failed}")
        print(f"  🎯 Taux de succès global: {((total_success + total_skipped) / total_packages * 100):.1f}%")
        
        if self.failed_packages:
            print(f"\n❌ PACKAGES EN ÉCHEC ({len(self.failed_packages)}):")
            for pkg, desc, error in self.failed_packages[-5:]:  # 5 derniers échecs
                print(f"  • {pkg} - {error[:60]}...")
        
        if total_failed == 0:
            print(f"\n🎉 INSTALLATION COMPLÈTE RÉUSSIE!")
            print(f"🚀 Votre app est maintenant prête avec toutes les fonctionnalités pro!")
        elif total_failed < total_packages * 0.2:  # Moins de 20% d'échecs
            print(f"\n✅ INSTALLATION MAJORITAIREMENT RÉUSSIE!")
            print(f"💡 {total_failed} packages ont échoué mais l'app devrait fonctionner.")
        else:
            print(f"\n⚠️ INSTALLATION PARTIELLE")
            print(f"🔧 Plusieurs packages ont échoué. Vérifiez votre environnement Python.")
        
        print(f"\n🏃 PROCHAINES ÉTAPES:")
        print(f"  1. Testez l'interface: python gui_multi_windows.py")
        print(f"  2. Ou l'interface classique: python gui_modern.py")
        print(f"  3. Consultez les logs pour les détails d'erreurs")


def main():
    """Point d'entrée principal."""
    print("Vérification de l'environnement Python...")
    print(f"Python: {sys.version}")
    print(f"Pip: ", end="")
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], capture_output=True, text=True)
        print(result.stdout.strip())
    except Exception as e:
        print(f"Erreur: {e}")
        return
    
    installer = DependencyInstaller()
    
    print(f"\n💡 Choisissez le mode d'installation:")
    print(f"  1. ⚡ RAPIDE - Modules critiques seulement (~5-10 packages)")
    print(f"  2. 🎛️ INTERACTIF - Choisir les groupes à installer")
    print(f"  3. ❌ ANNULER")
    
    choice = input(f"\n🔢 Votre choix (1/2/3): ").strip()
    
    if choice == "1":
        results = installer.install_essentials_only()
    elif choice == "2":
        results = installer.interactive_install()
    else:
        print("Installation annulée.")
        return
    
    installer.show_final_report(results)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n⚠️ Installation interrompue par l'utilisateur.")
    except Exception as e:
        print(f"\n💥 Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()