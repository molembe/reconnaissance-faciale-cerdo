#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Démo rapide de l'application de reconnaissance faciale OFFLINE.
Ce script fonctionne sans internet avec uniquement OpenCV.

Author: Hopper Cerly
Date: 2025-09-27
"""

import sys
import os
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    import cv2
    print(f"✓ OpenCV version: {cv2.__version__}")
except ImportError:
    print("❌ OpenCV non trouvé. Installez-le avec: pip install opencv-python")
    sys.exit(1)

try:
    import numpy as np
    print(f"✓ NumPy version: {np.__version__}")
except ImportError:
    print("❌ NumPy non trouvé. Installez-le avec: pip install numpy")
    sys.exit(1)

from face_detector import FaceDetector
from face_recognizer_offline import FaceRecognizerOffline
from utils import get_camera_list, print_system_info, create_directories


def main():
    """Fonction principale de démonstration."""
    print("=" * 60)
    print("    RECONNAISSANCE FACIALE CERDO - VERSION OFFLINE")
    print("=" * 60)
    print()
    
    # Afficher les informations système
    print_system_info()
    print()
    
    # Créer les répertoires nécessaires
    create_directories("data")
    
    # Initialiser les composants
    print("Initialisation des composants...")
    
    try:
        detector = FaceDetector()
        print("✓ Détecteur de visages initialisé")
        
        recognizer = FaceRecognizerOffline()
        print("✓ Système de reconnaissance offline initialisé")
        print(f"  Détecteur de caractéristiques: {recognizer.detector_type}")
        print(f"  Visages connus: {len(recognizer.list_known_faces())}")
        
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        return
    
    # Menu principal
    while True:
        print("\n" + "=" * 40)
        print("MENU PRINCIPAL")
        print("=" * 40)
        print("1. Tester la détection de visages (caméra)")
        print("2. Ajouter un visage à la base de données")
        print("3. Lister les visages connus")
        print("4. Reconnaissance en temps réel")
        print("5. Entraîner à partir d'un dossier")
        print("6. Vider la base de données")
        print("7. Test caméra")
        print("0. Quitter")
        print()
        
        choice = input("Votre choix: ").strip()
        
        if choice == "0":
            break
        elif choice == "1":
            test_detection(detector)
        elif choice == "2":
            add_face_to_database(recognizer)
        elif choice == "3":
            list_known_faces(recognizer)
        elif choice == "4":
            real_time_recognition(recognizer)
        elif choice == "5":
            train_from_folder(recognizer)
        elif choice == "6":
            clear_database(recognizer)
        elif choice == "7":
            test_camera()
        else:
            print("Choix invalide!")
    
    print("\nAu revoir!")


def test_detection(detector):
    """Test la détection de visages en temps réel."""
    cameras = get_camera_list()
    
    if not cameras:
        print("❌ Aucune caméra détectée!")
        return
    
    print(f"Caméras disponibles: {cameras}")
    camera_index = cameras[0]
    
    try:
        print(f"Démarrage de la détection avec la caméra {camera_index}...")
        print("Appuyez sur 'q' pour quitter, 's' pour sauvegarder une image")
        detector.start_real_time_detection(camera_index)
    except Exception as e:
        print(f"❌ Erreur: {e}")


def add_face_to_database(recognizer):
    """Ajoute un visage à la base de données."""
    image_path = input("Chemin vers l'image (ou vide pour annuler): ").strip()
    
    if not image_path:
        return
    
    if not os.path.exists(image_path):
        print(f"❌ Fichier non trouvé: {image_path}")
        return
    
    name = input("Nom de la personne: ").strip()
    
    if not name:
        print("❌ Nom requis!")
        return
    
    print("Ajout en cours...")
    success = recognizer.add_face_to_database(image_path, name)
    
    if success:
        print(f"✓ Visage ajouté: {name}")
    else:
        print("❌ Échec de l'ajout")


def list_known_faces(recognizer):
    """Affiche la liste des visages connus."""
    faces = recognizer.list_known_faces()
    
    if not faces:
        print("Aucun visage dans la base de données")
        return
    
    print(f"\nVisages connus ({len(faces)}):")
    for i, face in enumerate(faces, 1):
        print(f"  {i}. {face}")
    
    stats = recognizer.get_recognition_stats()
    if stats:
        print("\nStatistiques de reconnaissance:")
        for name, count in stats.items():
            print(f"  {name}: {count} détections")


def real_time_recognition(recognizer):
    """Lance la reconnaissance en temps réel."""
    if len(recognizer.list_known_faces()) == 0:
        print("❌ Aucun visage dans la base de données!")
        print("Ajoutez d'abord des visages avec l'option 2 ou 5")
        return
    
    cameras = get_camera_list()
    
    if not cameras:
        print("❌ Aucune caméra détectée!")
        return
    
    camera_index = cameras[0]
    
    try:
        print(f"Démarrage de la reconnaissance avec la caméra {camera_index}...")
        print("Appuyez sur 'q' pour quitter")
        recognizer.start_real_time_recognition(camera_index)
    except Exception as e:
        print(f"❌ Erreur: {e}")


def train_from_folder(recognizer):
    """Entraîne le modèle à partir d'un dossier."""
    folder_path = input("Chemin vers le dossier de training (ou vide pour annuler): ").strip()
    
    if not folder_path:
        return
    
    if not os.path.exists(folder_path):
        print(f"❌ Dossier non trouvé: {folder_path}")
        return
    
    print("Structure attendue:")
    print("  dossier/")
    print("    personne1/")
    print("      photo1.jpg")
    print("      photo2.jpg")
    print("    personne2/")
    print("      photo1.jpg")
    print("      ...")
    print()
    
    confirm = input("Continuer? (o/N): ").strip().lower()
    if confirm != 'o':
        return
    
    try:
        recognizer.train_model(folder_path)
        print("✓ Entraînement terminé!")
    except Exception as e:
        print(f"❌ Erreur: {e}")


def clear_database(recognizer):
    """Vide la base de données."""
    confirm = input("⚠️  Êtes-vous sûr de vouloir vider la base de données? (o/N): ").strip().lower()
    
    if confirm == 'o':
        recognizer.clear_database()
        print("✓ Base de données vidée")
    else:
        print("Annulé")


def test_camera():
    """Teste les caméras disponibles."""
    cameras = get_camera_list()
    
    print(f"Caméras détectées: {cameras}")
    
    for camera_index in cameras:
        print(f"\nTest caméra {camera_index}...")
        
        cap = cv2.VideoCapture(camera_index)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                height, width = frame.shape[:2]
                print(f"  ✓ Résolution: {width}x{height}")
                
                # Afficher quelques frames
                print("  Appuyez sur une touche pour arrêter le test...")
                cv2.imshow(f'Test Caméra {camera_index}', frame)
                cv2.waitKey(2000)  # 2 secondes
                cv2.destroyAllWindows()
            else:
                print("  ❌ Impossible de lire les frames")
        else:
            print("  ❌ Impossible d'ouvrir")
        
        cap.release()


if __name__ == "__main__":
    main()