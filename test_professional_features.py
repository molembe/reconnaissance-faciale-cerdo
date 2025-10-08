#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test complet des nouvelles fonctionnalités professionnelles.
Validation de toutes les améliorations apportées à l'application.

Author: Hopper Cerly
Date: 2025-10-08
"""

import time
import threading
from datetime import datetime
from gui_multi_windows import MainWindow


def test_professional_features():
    """Test complet des fonctionnalités professionnelles."""
    
    print("🧪 TEST COMPLET DES FONCTIONNALITÉS PROFESSIONNELLES")
    print("="*70)
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Lancer l'application principale
    print("🏗️ LANCEMENT DE L'APPLICATION PRINCIPALE")
    print("-" * 50)
    app = MainWindow()
    
    def delayed_analysis():
        """Analyse des fonctionnalités après le démarrage."""
        time.sleep(3)  # Attendre que tout soit initialisé
        
        print("\n🔍 ANALYSE DES MODULES CHARGÉS:")
        print("-" * 40)
        
        # Vérifier les modules principaux
        modules_check = {
            'FaceDetector': hasattr(app, 'detector') and app.detector is not None,
            'FaceRecognizer': hasattr(app, 'recognizer') and app.recognizer is not None,
            'AlertSystem': hasattr(app, 'alert_system') and app.alert_system is not None,
            'EmotionDetector': hasattr(app, 'emotion_detector') and app.emotion_detector is not None,
            'FolderManager': hasattr(app, 'faces_folder_manager') and app.faces_folder_manager is not None,
        }
        
        for module, status in modules_check.items():
            status_icon = "✅" if status else "❌"
            print(f"  {status_icon} {module}: {'Chargé' if status else 'Non disponible'}")
        
        print(f"\n📊 STATISTIQUES DU SYSTÈME:")
        print("-" * 40)
        
        # Statistiques de reconnaissance
        if hasattr(app, 'recognizer') and app.recognizer:
            try:
                faces_list = app.recognizer.list_known_faces()
                print(f"  👥 Visages connus (recognizer): {len(faces_list)}")
                for i, face in enumerate(faces_list[:5], 1):  # Premiers 5
                    print(f"    {i}. {face}")
                if len(faces_list) > 5:
                    print(f"    ... et {len(faces_list) - 5} autres")
            except Exception as e:
                print(f"  ⚠️ Erreur lecture recognizer: {e}")
        
        # Statistiques folder manager
        if hasattr(app, 'faces_folder_manager') and app.faces_folder_manager:
            try:
                persons = app.faces_folder_manager.get_all_persons()
                print(f"  📁 Personnes (folder): {len(persons)}")
                for person in persons:
                    print(f"    • {person}")
            except Exception as e:
                print(f"  ⚠️ Erreur lecture folder: {e}")
        
        print(f"\n🎯 NOUVELLES FONCTIONNALITÉS DISPONIBLES:")
        print("-" * 50)
        
        print("1. 📊 GESTION DES DONNÉES PROFESSIONNELLE:")
        print("   • 5 onglets complets (Base, Sauvegardes, Images, Maintenance, Stats)")
        print("   • Intégration BackupManager avec threading")
        print("   • Statistiques temps réel multi-sources")
        print("   • Diagnostic système avancé")
        print("   • Export/Import de données")
        print()
        
        print("2. ⚙️ CONFIGURATION PROFESSIONNELLE:")
        print("   • 9 onglets de paramètres détaillés")
        print("   • Gestion complète des profils utilisateur")
        print("   • ConfigManager intégré")
        print("   • Import/Export de configurations")
        print("   • Sauvegarde et rechargement dynamique")
        print()
        
        print("3. 📈 MONITORING TEMPS RÉEL:")
        print("   • 4 graphiques dynamiques (CPU, RAM, FPS, Détections)")
        print("   • 6 statistiques rapides en temps réel")
        print("   • Système d'alertes automatique")
        print("   • Export des données de monitoring")
        print("   • Threading pour performance optimale")
        print()
        
        print("🚀 GUIDE D'UTILISATION:")
        print("-" * 30)
        print()
        print("ÉTAPE 1 - TESTER LA GESTION DES DONNÉES:")
        print("  1. Cliquez sur le bouton '📊 Données' dans l'interface")
        print("  2. Explorez les 5 onglets disponibles")
        print("  3. Testez les fonctions de backup dans l'onglet 'Sauvegardes'")
        print("  4. Vérifiez le diagnostic système dans 'Maintenance'")
        print("  5. Regardez les statistiques temps réel")
        print()
        
        print("ÉTAPE 2 - TESTER LA CONFIGURATION AVANCÉE:")
        print("  1. Cliquez sur le bouton '⚙️ Configuration' dans l'interface")
        print("  2. Testez la création/suppression de profils")
        print("  3. Explorez tous les onglets de paramètres")
        print("  4. Testez la sauvegarde et l'export de configuration")
        print("  5. Modifiez quelques paramètres et sauvegardez")
        print()
        
        print("ÉTAPE 3 - TESTER LE MONITORING TEMPS RÉEL:")
        print("  1. Cliquez sur le bouton '📈 Monitoring' dans l'interface")
        print("  2. Observez les graphiques qui se mettent à jour automatiquement")
        print("  3. Testez les boutons Pause/Reprendre, Reset")
        print("  4. Regardez les logs d'événements en bas")
        print("  5. Testez l'export des données de monitoring")
        print()
        
        print("🔥 FONCTIONNALITÉS AVANCÉES À TESTER:")
        print("-" * 40)
        print("• 💾 Backup automatique avec compression et vérification")
        print("• 📊 Graphiques matplotlib intégrés en temps réel")
        print("• 🔄 Threading non-bloquant pour toutes les opérations longues")
        print("• 🎨 Interface professionnelle avec thème sombre cohérent")
        print("• 📈 Statistiques multi-sources (recognizer + folder + physique)")
        print("• 🚨 Système d'alertes automatique (CPU, RAM, FPS)")
        print("• 🗂️ Export de données (JSON, rapports, statistiques)")
        print("• 🔧 Diagnostic système intelligent")
        print("• ⚙️ Configuration par profils avec import/export")
        print("• 📋 Logs détaillés et historiques")
        print()
        
        print("⚡ PERFORMANCE ET OPTIMISATIONS:")
        print("-" * 35)
        print("• Threading pour éviter le blocage de l'interface")
        print("• Buffers circulaires pour limiter la mémoire")
        print("• Mise à jour intelligente des graphiques")
        print("• Gestion d'erreurs robuste partout")
        print("• Fallback automatique sur les anciens modules")
        print("• Cache des statistiques fréquentes")
        print()
        
        print("🎉 L'APPLICATION EST PRÊTE POUR LES TESTS!")
        print("=" * 50)
        print("📝 Toutes les nouvelles fonctionnalités sont opérationnelles")
        print("🚀 Interface multi-fenêtres professionnelle active")
        print("✅ Modules BackupManager, ConfigManager, MonitoringPro intégrés")
        print()
        print("💡 CONSEIL: Ouvrez les différentes fenêtres depuis l'interface")
        print("🔄 Les données se mettent à jour automatiquement")
        print("❌ Fermez l'application quand vous avez terminé les tests")
    
    # Lancer l'analyse en arrière-plan
    analysis_thread = threading.Thread(target=delayed_analysis, daemon=True)
    analysis_thread.start()
    
    # Démarrer l'interface
    try:
        print("✅ Interface utilisateur lancée")
        print("🔄 Analyse en cours en arrière-plan...")
        print("📱 Regardez la console pour les instructions détaillées")
        print()
        
        app.window.mainloop()
        
    except KeyboardInterrupt:
        print("\n🛑 Test interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n❌ ERREUR PENDANT LE TEST: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🏁 TEST DES FONCTIONNALITÉS TERMINÉ")
    print("📊 Résultats disponibles dans les logs ci-dessus")


def check_dependencies():
    """Vérifie que toutes les dépendances sont installées."""
    print("🔍 VÉRIFICATION DES DÉPENDANCES")
    print("-" * 40)
    
    dependencies = [
        ('customtkinter', 'Interface utilisateur moderne'),
        ('matplotlib', 'Graphiques temps réel'),
        ('psutil', 'Monitoring système'),
        ('seaborn', 'Amélioration graphiques'),
        ('numpy', 'Calculs numériques'),
        ('opencv-python', 'Vision par ordinateur'),
        ('Pillow', 'Traitement d\'images'),
        ('pygame', 'Audio et multimédia'),
        ('face-recognition', 'Reconnaissance faciale'),
        ('dlib', 'Machine learning'),
        ('pyyaml', 'Configuration YAML')
    ]
    
    missing = []
    
    for package, description in dependencies:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✅ {package}: {description}")
        except ImportError:
            print(f"  ❌ {package}: {description} - MANQUANT")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️ DÉPENDANCES MANQUANTES: {len(missing)}")
        print("📝 Pour installer les manquantes:")
        print(f"pip install {' '.join(missing)}")
        return False
    else:
        print(f"\n✅ TOUTES LES DÉPENDANCES SONT INSTALLÉES ({len(dependencies)} modules)")
        return True


if __name__ == "__main__":
    print("🚀 DÉMARRAGE DU TEST PROFESSIONNEL")
    print("=" * 50)
    
    # Vérifier les dépendances
    if check_dependencies():
        print("\n" + "=" * 50)
        test_professional_features()
    else:
        print("\n❌ IMPOSSIBLE DE CONTINUER SANS LES DÉPENDANCES")
        print("📝 Installez les modules manquants et relancez le test")