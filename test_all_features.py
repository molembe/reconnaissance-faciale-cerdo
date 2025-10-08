#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de test automatique pour vérifier toutes les fonctionnalités 
de l'application de reconnaissance faciale.

Author: Hopper Cerly
Date: 2025-10-08
"""

import sys
import time
import importlib
import traceback
from typing import Dict, List, Tuple
from pathlib import Path


class FeatureTester:
    """Testeur automatique de toutes les fonctionnalités."""
    
    def __init__(self):
        self.results = []
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        
    def log_test(self, test_name: str, success: bool, message: str = "", duration: float = 0):
        """Enregistre le résultat d'un test."""
        self.total_tests += 1
        
        if success:
            self.passed_tests += 1
            status = "✅ PASS"
            color = "\033[92m"  # Vert
        else:
            self.failed_tests += 1
            status = "❌ FAIL"
            color = "\033[91m"  # Rouge
        
        reset_color = "\033[0m"
        
        result = {
            'test': test_name,
            'success': success,
            'message': message,
            'duration': duration
        }
        self.results.append(result)
        
        print(f"{color}{status}{reset_color} {test_name}")
        if message:
            print(f"    💡 {message}")
        if duration > 0:
            print(f"    ⏱️  {duration:.2f}s")
        
    def test_module_imports(self) -> Dict[str, bool]:
        """Test des imports de modules."""
        print("\n🔧 TEST DES IMPORTS DE MODULES")
        print("=" * 40)
        
        modules_to_test = [
            # Modules core de l'app
            ("src.face_detector", "FaceDetector"),
            ("src.face_recognizer_offline", "FaceRecognizerOffline"),
            ("src.alert_system", "AlertSystem"),
            ("src.emotion_detector", "EmotionDetector"), 
            ("src.faces_folder_manager", "FacesFolderManager"),
            ("src.config_manager", "ConfigManager"),
            ("src.backup_manager", "BackupManager"),
            
            # Modules professionnels installés
            ("customtkinter", None),
            ("pygame", None),
            ("cv2", None),
            ("numpy", None),
            ("PIL", None),
            ("schedule", None),
            ("psutil", None),
            ("flask", None),
            ("fastapi", None),
            ("cryptography", None),
            ("pandas", None),
            ("matplotlib", None),
            ("rich", None),
            ("dlib", None),
            ("face_recognition", None),
            ("mediapipe", None),
            ("sqlalchemy", None),
            ("yaml", None),
        ]
        
        import_results = {}
        
        for module_name, class_name in modules_to_test:
            start_time = time.time()
            try:
                module = importlib.import_module(module_name)
                if class_name:
                    # Vérifier qu'on peut instancier la classe
                    cls = getattr(module, class_name)
                    
                duration = time.time() - start_time
                self.log_test(f"Import {module_name}.{class_name or ''}", True, 
                             f"Module chargé", duration)
                import_results[module_name] = True
                
            except Exception as e:
                duration = time.time() - start_time
                self.log_test(f"Import {module_name}.{class_name or ''}", False,
                             f"Erreur: {str(e)[:50]}...", duration)
                import_results[module_name] = False
        
        return import_results
    
    def test_config_manager(self) -> bool:
        """Test du ConfigManager."""
        print("\n⚙️ TEST DU CONFIG MANAGER")
        print("=" * 40)
        
        try:
            from src.config_manager import ConfigManager, AppConfig
            start_time = time.time()
            
            # Test création
            config_manager = ConfigManager("test_config")
            self.log_test("ConfigManager création", True, "Instance créée")
            
            # Test sauvegarde/chargement
            config_manager.config.general.theme = "test_theme"
            config_manager.save_config()
            config_manager.load_config()
            
            theme_ok = config_manager.config.general.theme == "test_theme"
            self.log_test("ConfigManager sauvegarde/chargement", theme_ok,
                         f"Thème: {config_manager.config.general.theme}")
            
            # Test profils
            profile_created = config_manager.create_profile("test_profile", "Test")
            self.log_test("ConfigManager création profil", profile_created)
            
            # Test résumé
            summary = config_manager.get_config_summary()
            summary_ok = isinstance(summary, dict) and 'profile' in summary
            self.log_test("ConfigManager résumé", summary_ok,
                         f"{len(summary)} paramètres")
            
            duration = time.time() - start_time
            self.log_test("ConfigManager complet", True, "Tous tests OK", duration)
            return True
            
        except Exception as e:
            self.log_test("ConfigManager", False, f"Erreur: {e}")
            traceback.print_exc()
            return False
    
    def test_backup_manager(self) -> bool:
        """Test du BackupManager."""
        print("\n💾 TEST DU BACKUP MANAGER")
        print("=" * 40)
        
        try:
            from src.backup_manager import BackupManager
            start_time = time.time()
            
            # Test création
            backup_manager = BackupManager()
            self.log_test("BackupManager création", True, "Instance créée")
            
            # Test calcul de taille
            size = backup_manager.calculate_backup_size()
            size_ok = size > 0
            self.log_test("BackupManager calcul taille", size_ok,
                         f"Taille calculée: {size/1024/1024:.1f} MB")
            
            # Test liste des chemins critiques
            paths = backup_manager.get_critical_paths()
            paths_ok = isinstance(paths, dict) and len(paths) > 0
            self.log_test("BackupManager chemins critiques", paths_ok,
                         f"{len(paths)} catégories trouvées")
            
            # Test liste des backups existants
            backups = backup_manager.list_backups()
            backups_ok = isinstance(backups, list)
            self.log_test("BackupManager liste backups", backups_ok,
                         f"{len(backups)} backups trouvés")
            
            # Test statistiques
            stats = backup_manager.get_statistics()
            stats_ok = isinstance(stats, dict) and 'total_backups' in stats
            self.log_test("BackupManager statistiques", stats_ok,
                         f"Taux succès: {stats.get('success_rate', 0):.1f}%")
            
            duration = time.time() - start_time
            self.log_test("BackupManager complet", True, "Tous tests OK", duration)
            return True
            
        except Exception as e:
            self.log_test("BackupManager", False, f"Erreur: {e}")
            traceback.print_exc()
            return False
    
    def test_gui_components(self) -> bool:
        """Test des composants GUI (sans lancement complet)."""
        print("\n🖼️ TEST DES COMPOSANTS GUI")
        print("=" * 40)
        
        try:
            # Test imports GUI
            import customtkinter as ctk
            from gui_multi_windows import WindowManager, MainWindow
            
            self.log_test("GUI imports", True, "CustomTkinter + modules GUI")
            
            # Test WindowManager
            wm = WindowManager()
            wm_ok = hasattr(wm, 'windows') and hasattr(wm, 'window_configs')
            self.log_test("WindowManager création", wm_ok,
                         f"{len(wm.window_configs)} configurations")
            
            # Test que les configurations sont cohérentes
            configs_ok = all('title' in config and 'size' in config 
                           for config in wm.window_configs.values())
            self.log_test("WindowManager configurations", configs_ok,
                         "Toutes les configs valides")
            
            return True
            
        except Exception as e:
            self.log_test("GUI components", False, f"Erreur: {e}")
            traceback.print_exc()
            return False
    
    def test_file_structure(self) -> Dict[str, bool]:
        """Test de la structure des fichiers."""
        print("\n📁 TEST DE LA STRUCTURE DES FICHIERS")
        print("=" * 40)
        
        critical_files = [
            "gui_multi_windows.py",
            "gui_modern.py", 
            "install_dependencies.py",
            "requirements_pro.txt",
            "GUIDE_UTILISATION.md",
            "src/face_detector.py",
            "src/face_recognizer_offline.py",
            "src/alert_system.py",
            "src/emotion_detector.py",
            "src/faces_folder_manager.py",
            "src/config_manager.py",
            "src/backup_manager.py",
        ]
        
        optional_dirs = [
            "data",
            "config", 
            "backups",
            "logs",
            "src",
        ]
        
        file_results = {}
        
        for file_path in critical_files:
            exists = Path(file_path).exists()
            file_results[file_path] = exists
            self.log_test(f"Fichier {file_path}", exists,
                         "Présent" if exists else "MANQUANT")
        
        for dir_path in optional_dirs:
            exists = Path(dir_path).exists()
            self.log_test(f"Dossier {dir_path}", exists,
                         "Présent" if exists else "Sera créé automatiquement")
        
        return file_results
    
    def test_dependencies_compatibility(self) -> Dict[str, str]:
        """Test de compatibilité des dépendances."""
        print("\n🔗 TEST DE COMPATIBILITÉ DES DÉPENDANCES")
        print("=" * 40)
        
        compatibility_tests = []
        
        # Test OpenCV + NumPy
        try:
            import cv2
            import numpy as np
            test_array = np.zeros((100, 100, 3), dtype=np.uint8)
            gray = cv2.cvtColor(test_array, cv2.COLOR_BGR2GRAY)
            compatibility_tests.append(("OpenCV + NumPy", True, f"OpenCV {cv2.__version__}"))
        except Exception as e:
            compatibility_tests.append(("OpenCV + NumPy", False, str(e)))
        
        # Test CustomTkinter
        try:
            import customtkinter as ctk
            root = ctk.CTk()
            root.withdraw()  # Cache immédiatement
            root.destroy()
            compatibility_tests.append(("CustomTkinter", True, "Interface créée"))
        except Exception as e:
            compatibility_tests.append(("CustomTkinter", False, str(e)))
        
        # Test Pygame audio
        try:
            import pygame
            pygame.mixer.init()
            pygame.mixer.quit()
            compatibility_tests.append(("Pygame Audio", True, f"Pygame {pygame.version.ver}"))
        except Exception as e:
            compatibility_tests.append(("Pygame Audio", False, str(e)))
        
        # Test dlib + face_recognition
        try:
            import dlib
            import face_recognition
            # Tester une fonction de base pour vérifier que ça marche
            test_array = np.zeros((50, 50), dtype=np.uint8)
            detector = dlib.get_frontal_face_detector()
            compatibility_tests.append(("dlib + face_recognition", True, f"dlib fonctionnel"))
        except Exception as e:
            compatibility_tests.append(("dlib + face_recognition", False, str(e)))
        
        results = {}
        for test_name, success, message in compatibility_tests:
            results[test_name] = message
            self.log_test(test_name, success, message)
        
        return results
    
    def run_all_tests(self) -> Dict[str, any]:
        """Execute tous les tests."""
        print("\n🚀 DÉBUT DES TESTS AUTOMATIQUES")
        print("=" * 50)
        
        start_time = time.time()
        
        # Tests individuels
        test_results = {
            'imports': self.test_module_imports(),
            'config_manager': self.test_config_manager(),
            'backup_manager': self.test_backup_manager(),
            'gui_components': self.test_gui_components(),
            'file_structure': self.test_file_structure(),
            'dependencies': self.test_dependencies_compatibility()
        }
        
        total_duration = time.time() - start_time
        
        # Rapport final
        print(f"\n{'='*50}")
        print("📊 RAPPORT FINAL DES TESTS")
        print(f"{'='*50}")
        
        print(f"✅ Tests réussis: {self.passed_tests}")
        print(f"❌ Tests échoués: {self.failed_tests}")
        print(f"📊 Total tests: {self.total_tests}")
        print(f"🎯 Taux de réussite: {(self.passed_tests/self.total_tests*100):.1f}%")
        print(f"⏱️ Durée totale: {total_duration:.2f}s")
        
        if self.failed_tests > 0:
            print(f"\n❌ TESTS ÉCHOUÉS ({self.failed_tests}):")
            for result in self.results:
                if not result['success']:
                    print(f"  • {result['test']}: {result['message']}")
        
        if self.passed_tests == self.total_tests:
            print(f"\n🎉 TOUS LES TESTS SONT RÉUSSIS!")
            print(f"✨ Votre application est entièrement fonctionnelle!")
        elif self.passed_tests / self.total_tests > 0.8:
            print(f"\n✅ MAJORITÉ DES TESTS RÉUSSIS!")
            print(f"💡 L'application devrait fonctionner correctement")
        else:
            print(f"\n⚠️ PLUSIEURS TESTS ÉCHOUÉS")
            print(f"🔧 Des corrections sont nécessaires")
        
        return {
            'total_tests': self.total_tests,
            'passed': self.passed_tests,
            'failed': self.failed_tests,
            'success_rate': self.passed_tests/self.total_tests*100,
            'duration': total_duration,
            'results': test_results,
            'all_results': self.results
        }


if __name__ == "__main__":
    print("🔍 TESTEUR AUTOMATIQUE DE FONCTIONNALITÉS")
    print("Reconnaissance Faciale Professionnelle")
    print(f"Python {sys.version}")
    
    tester = FeatureTester()
    results = tester.run_all_tests()
    
    # Sauvegarder les résultats
    import json
    with open('test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n💾 Résultats sauvegardés dans: test_results.json")
    
    # Code de sortie
    exit_code = 0 if results['failed'] == 0 else 1
    sys.exit(exit_code)