#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Tests de base pour l'application de reconnaissance faciale.

Author: Hopper Cerly
Date: 2025-09-27
"""

import unittest
import sys
import os
from pathlib import Path

# Ajouter le répertoire src au path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from face_detector import FaceDetector
from face_recognizer import FaceRecognizer
from utils import validate_image_file, get_system_info


class TestBasicFunctionality(unittest.TestCase):
    """Tests de base pour les fonctionnalités principales."""
    
    def test_face_detector_initialization(self):
        """Test l'initialisation du détecteur de visages."""
        try:
            detector = FaceDetector()
            self.assertIsNotNone(detector)
            self.assertIsNotNone(detector.face_cascade)
        except Exception as e:
            self.fail(f"Échec de l'initialisation du détecteur: {e}")
    
    def test_face_recognizer_initialization(self):
        """Test l'initialisation du système de reconnaissance."""
        try:
            recognizer = FaceRecognizer()
            self.assertIsNotNone(recognizer)
            self.assertEqual(len(recognizer.known_face_names), 0)  # Base de données vide au début
        except Exception as e:
            self.fail(f"Échec de l'initialisation du reconnaisseur: {e}")
    
    def test_validate_image_file_with_nonexistent_file(self):
        """Test la validation avec un fichier inexistant."""
        result = validate_image_file("fichier_inexistant.jpg")
        self.assertFalse(result)
    
    def test_get_system_info(self):
        """Test la récupération des informations système."""
        try:
            info = get_system_info()
            self.assertIsInstance(info, dict)
            self.assertIn('platform', info)
            self.assertIn('python_version', info)
            self.assertIn('opencv_version', info)
        except Exception as e:
            self.fail(f"Échec de la récupération des infos système: {e}")
    
    def test_face_recognizer_database_operations(self):
        """Test les opérations de base de données du reconnaisseur."""
        recognizer = FaceRecognizer(database_path="test_database.pkl")
        
        # Test liste des visages connus (doit être vide)
        known_faces = recognizer.list_known_faces()
        self.assertIsInstance(known_faces, list)
        
        # Test nettoyage de la base de données
        recognizer.clear_database()
        self.assertEqual(len(recognizer.known_face_names), 0)
        
        # Nettoyer le fichier de test
        if os.path.exists("test_database.pkl"):
            os.remove("test_database.pkl")


class TestUtilities(unittest.TestCase):
    """Tests pour les fonctions utilitaires."""
    
    def test_validate_image_file_extensions(self):
        """Test la validation des extensions d'images."""
        # Extensions valides
        valid_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
        
        for ext in valid_extensions:
            # Créer un fichier temporaire (vide) avec l'extension
            temp_file = f"temp_test{ext}"
            with open(temp_file, 'w') as f:
                f.write("")  # Fichier vide
            
            # La fonction devrait retourner False car le fichier n'est pas une vraie image
            # mais elle ne devrait pas planter sur l'extension
            try:
                validate_image_file(temp_file)
                # Nettoyer
                os.remove(temp_file)
            except Exception as e:
                # Nettoyer même en cas d'erreur
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                self.fail(f"Erreur avec l'extension {ext}: {e}")


if __name__ == '__main__':
    print("=== Tests de l'Application de Reconnaissance Faciale Cerdo ===")
    
    # Afficher les informations système
    try:
        from utils import print_system_info
        print_system_info()
        print()
    except Exception as e:
        print(f"Impossible d'afficher les infos système: {e}")
    
    # Exécuter les tests
    unittest.main(verbosity=2)