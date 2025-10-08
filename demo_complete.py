"""
Démonstration complète du système de reconnaissance faciale
===========================================================

Script de démonstration qui présente toutes les fonctionnalités :
- Interface graphique multi-fenêtres
- API REST complète 
- Tests automatisés
- Monitoring temps réel

Usage: python demo_complete.py

Auteur: Assistant IA
Date: 2025-01-08
"""

import os
import sys
import time
import threading
import subprocess
import webbrowser
from datetime import datetime

def print_banner():
    """Affiche la bannière de démonstration"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║               SYSTÈME DE RECONNAISSANCE FACIALE              ║
║                    DÉMONSTRATION COMPLÈTE                   ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)
    print("🚀 Développé avec Intelligence Artificielle")
    print("📅 Version: 1.0.0 - Janvier 2025")
    print("=" * 66)

def check_dependencies():
    """Vérifie les dépendances nécessaires"""
    print("\n🔍 Vérification des dépendances...")
    
    required_modules = [
        'tkinter',
        'customtkinter', 
        'cv2',
        'PIL',
        'numpy',
        'fastapi',
        'uvicorn',
        'requests',
        'matplotlib'
    ]
    
    missing = []
    for module in required_modules:
        try:
            if module == 'cv2':
                import cv2
            elif module == 'PIL':
                from PIL import Image
            elif module == 'customtkinter':
                import customtkinter as ctk
            else:
                __import__(module)
            print(f"   ✅ {module}")
        except ImportError:
            missing.append(module)
            print(f"   ❌ {module}")
    
    if missing:
        print(f"\n⚠️  Modules manquants: {', '.join(missing)}")
        print("💡 Installez avec: pip install " + " ".join(missing))
        return False
    
    print("\n✅ Toutes les dépendances sont disponibles")
    return True

def show_features():
    """Affiche les fonctionnalités disponibles"""
    print("\n📋 FONCTIONNALITÉS DÉVELOPPÉES")
    print("=" * 40)
    
    features = [
        ("🎯 Reconnaissance faciale", "Détection et identification en temps réel"),
        ("😊 Détection d'émotions", "7 émotions reconnues avec confiance"),
        ("🖥️  Interface graphique", "Multi-fenêtres avec CustomTkinter"),
        ("📊 Monitoring avancé", "Graphiques temps réel avec matplotlib"),
        ("🔔 Système d'alertes", "Audio et visuel avec notifications"),
        ("💾 Gestion des données", "CRUD complet avec interface"),
        ("🔧 Configuration", "Paramètres persistants et flexibles"),
        ("🌐 API REST", "Endpoints complets avec FastAPI"),
        ("📚 Documentation", "Guide complet et exemples"),
        ("🧪 Tests automatisés", "Suite de tests complète"),
        ("📸 Capture avancée", "Zone spécifique et batch"),
        ("📁 Gestion de dossiers", "Organisation automatique"),
    ]
    
    for title, description in features:
        print(f"   {title:<25} - {description}")

def demo_menu():
    """Menu principal de démonstration"""
    print("\n🎮 MENU DÉMONSTRATION")
    print("=" * 30)
    print("1. 🖥️  Lancer l'interface graphique complète")
    print("2. 🌐 Démarrer l'API REST")
    print("3. 🧪 Exécuter les tests API")
    print("4. 📊 Voir la documentation API")
    print("5. 🎯 Test de reconnaissance rapide")
    print("6. 📋 Afficher les statistiques")
    print("7. ❓ Guide d'utilisation")
    print("0. ❌ Quitter")
    print("=" * 30)

def launch_gui():
    """Lance l'interface graphique"""
    print("\n🖥️  Lancement de l'interface graphique...")
    print("💡 Toutes les fonctionnalités sont disponibles :")
    print("   • Reconnaissance en temps réel")
    print("   • Ajout de visages avec dialog complet")
    print("   • Monitoring avec graphiques")
    print("   • Gestion des données")
    print("   • Configuration avancée")
    
    try:
        subprocess.Popen([sys.executable, "gui_multi_windows.py"])
        print("✅ Interface lancée avec succès")
        time.sleep(2)
    except Exception as e:
        print(f"❌ Erreur lancement interface: {e}")

def launch_api():
    """Lance l'API REST"""
    print("\n🌐 Démarrage de l'API REST...")
    print("📍 L'API sera disponible sur: http://localhost:8000")
    print("📚 Documentation: http://localhost:8000/docs")
    
    try:
        # Lancer l'API en arrière-plan
        process = subprocess.Popen([sys.executable, "start_api.py"])
        time.sleep(3)
        
        # Vérifier si l'API répond
        import requests
        try:
            response = requests.get("http://localhost:8000/", timeout=2)
            if response.status_code == 200:
                print("✅ API démarrée avec succès")
                print("🌐 Ouverture de la documentation...")
                webbrowser.open("http://localhost:8000/docs")
            else:
                print("⚠️  API démarrée mais ne répond pas correctement")
        except requests.RequestException:
            print("⚠️  API en cours de démarrage...")
            
    except Exception as e:
        print(f"❌ Erreur lancement API: {e}")

def run_api_tests():
    """Exécute les tests de l'API"""
    print("\n🧪 Exécution des tests API...")
    print("⏳ Vérification de la disponibilité de l'API...")
    
    try:
        import requests
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200:
            print("✅ API accessible, lancement des tests...")
            subprocess.run([sys.executable, "test_api_client.py"])
        else:
            print("❌ API non accessible")
            print("💡 Démarrez d'abord l'API avec l'option 2")
    except requests.RequestException:
        print("❌ Impossible de se connecter à l'API")
        print("💡 Démarrez d'abord l'API avec l'option 2")
    except Exception as e:
        print(f"❌ Erreur tests: {e}")

def show_documentation():
    """Affiche la documentation"""
    print("\n📚 Documentation API")
    print("=" * 25)
    
    if os.path.exists("README_API.md"):
        try:
            with open("README_API.md", 'r', encoding='utf-8') as f:
                content = f.read()
                # Afficher les 30 premières lignes
                lines = content.split('\n')[:30]
                for line in lines:
                    print(line)
                
                print("\n...")
                print(f"📄 Documentation complète dans: README_API.md")
                print("🌐 Documentation interactive: http://localhost:8000/docs")
        except Exception as e:
            print(f"❌ Erreur lecture documentation: {e}")
    else:
        print("❌ Fichier README_API.md introuvable")

def quick_recognition_test():
    """Test rapide de reconnaissance"""
    print("\n🎯 Test de reconnaissance rapide...")
    
    try:
        # Import des modules nécessaires
        from src.face_detector import FaceDetector
        from src.face_recognizer_offline import FaceRecognizerOffline
        
        print("🔧 Initialisation des composants...")
        detector = FaceDetector()
        recognizer = FaceRecognizerOffline()
        
        print(f"✅ Système initialisé")
        print(f"📊 Base de données: {len(recognizer.known_faces)} personnes")
        
        for name, faces in recognizer.known_faces.items():
            print(f"   👤 {name}: {len(faces)} images")
            
        print("🎯 Système prêt pour la reconnaissance !")
        
    except Exception as e:
        print(f"❌ Erreur test: {e}")

def show_statistics():
    """Affiche les statistiques du système"""
    print("\n📊 Statistiques du système")
    print("=" * 30)
    
    try:
        # Vérifier les fichiers présents
        files = {
            "Interface principale": "gui_multi_windows.py",
            "API REST": "api_rest.py",
            "Client de test": "test_api_client.py",
            "Monitoring": "monitoring_window_pro.py",
            "Dialog ajout": "face_add_dialog.py",
            "Gestion données": "data_management_window.py",
            "Configuration": "config_window.py"
        }
        
        print("📁 Fichiers du système:")
        total_size = 0
        for name, filename in files.items():
            if os.path.exists(filename):
                size = os.path.getsize(filename) / 1024  # KB
                total_size += size
                print(f"   ✅ {name:<20}: {size:.1f} KB")
            else:
                print(f"   ❌ {name:<20}: Manquant")
        
        print(f"\n💾 Taille totale: {total_size:.1f} KB")
        
        # Base de données
        if os.path.exists("faces_database"):
            persons = [d for d in os.listdir("faces_database") if os.path.isdir(os.path.join("faces_database", d))]
            total_images = 0
            for person in persons:
                person_path = os.path.join("faces_database", person)
                images = [f for f in os.listdir(person_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                total_images += len(images)
            
            print(f"👥 Base de données: {len(persons)} personnes, {total_images} images")
        
    except Exception as e:
        print(f"❌ Erreur statistiques: {e}")

def show_usage_guide():
    """Guide d'utilisation"""
    print("\n❓ GUIDE D'UTILISATION")
    print("=" * 35)
    
    guide = """
🚀 DÉMARRAGE RAPIDE:

1. Interface Graphique:
   • Lancez avec l'option 1
   • Utilisez la caméra pour la reconnaissance temps réel
   • Ajoutez des visages avec le bouton "Ajouter Visage"
   • Consultez le monitoring en temps réel

2. API REST:
   • Démarrez avec l'option 2  
   • Consultez http://localhost:8000/docs
   • Testez avec l'option 3

3. Fonctionnalités Principales:
   • Reconnaissance: Détection automatique des visages
   • Émotions: 7 émotions reconnues (joie, tristesse, etc.)
   • Alertes: Sons et notifications visuelles
   • Données: Gestion complète de la base

🔧 CONFIGURATION:
   • Seuils de confiance ajustables
   • Paramètres de caméra
   • Options d'affichage
   • Sauvegarde automatique

💡 CONSEILS:
   • Utilisez des images de bonne qualité
   • Assurez-vous d'un bon éclairage
   • Ajoutez plusieurs photos par personne
   • Consultez les logs en cas de problème
    """
    print(guide)

def main():
    """Fonction principale"""
    print_banner()
    
    # Vérification des dépendances
    if not check_dependencies():
        print("\n❌ Impossible de continuer sans les dépendances requises")
        return
    
    # Affichage des fonctionnalités
    show_features()
    
    # Boucle principale
    while True:
        demo_menu()
        
        try:
            choice = input("\n🎮 Votre choix: ").strip()
            
            if choice == "0":
                print("\n👋 Merci d'avoir utilisé la démonstration !")
                print("🌟 Système de reconnaissance faciale développé avec IA")
                break
            
            elif choice == "1":
                launch_gui()
            
            elif choice == "2":
                launch_api()
            
            elif choice == "3":
                run_api_tests()
            
            elif choice == "4":
                show_documentation()
            
            elif choice == "5":
                quick_recognition_test()
            
            elif choice == "6":
                show_statistics()
            
            elif choice == "7":
                show_usage_guide()
            
            else:
                print("❌ Choix invalide, veuillez réessayer")
            
            input("\n⏸️  Appuyez sur Entrée pour continuer...")
            print("\n" + "="*66)
            
        except KeyboardInterrupt:
            print("\n\n👋 Démonstration interrompue")
            break
        except Exception as e:
            print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main()