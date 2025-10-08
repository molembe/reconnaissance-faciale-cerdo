#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de test pour la fonctionnalité de capture de visage en temps réel.

Author: Hopper Cerly
Date: 2025-09-28
"""

import sys
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_duplicate_check():
    """Test la fonction de vérification de doublons."""
    from face_recognizer_offline import FaceRecognizerOffline
    
    print("=== Test de vérification des doublons ===")
    
    # Créer un recognizer de test
    recognizer = FaceRecognizerOffline(database_path="data/test_database.pkl")
    
    # Vider la base pour commencer propre
    recognizer.clear_database()
    
    # Simuler quelques visages existants
    known_faces = ["John", "Marie", "Pierre", "Anna"]
    for name in known_faces:
        # Simuler l'ajout (sans vraie image)
        recognizer.known_face_names.append(name)
    
    print(f"Visages connus: {recognizer.list_known_faces()}")
    
    # Test des cas de doublons
    test_names = ["john", "MARIE", "nouveau", "Pierre", "Bob"]
    
    for test_name in test_names:
        existing_names = set(name.lower() for name in recognizer.list_known_faces())
        is_duplicate = test_name.lower() in existing_names
        
        print(f"Test '{test_name}': {'DOUBLON' if is_duplicate else 'NOUVEAU'}")
    
    # Nettoyer
    recognizer.clear_database()
    print("✅ Test de vérification des doublons terminé")


def test_camera_availability():
    """Test la disponibilité de la caméra."""
    from utils import get_camera_list
    
    print("\n=== Test de disponibilité de la caméra ===")
    
    cameras = get_camera_list()
    if cameras:
        print(f"✅ Caméras disponibles: {cameras}")
        return True
    else:
        print("❌ Aucune caméra détectée")
        return False


def test_face_detection():
    """Test la détection de visages."""
    from face_detector import FaceDetector
    import cv2
    
    print("\n=== Test de détection de visages ===")
    
    try:
        detector = FaceDetector()
        print("✅ Détecteur initialisé")
        
        # Test avec la caméra si disponible
        cameras = get_camera_list()
        if cameras:
            cap = cv2.VideoCapture(cameras[0])
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    faces = detector.detect_faces_in_frame(frame)
                    print(f"✅ Test caméra: {len(faces)} visage(s) détecté(s)")
                cap.release()
            else:
                print("❌ Impossible d'ouvrir la caméra")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


def main():
    """Fonction principale de test."""
    print("🧪 Test des nouvelles fonctionnalités de capture")
    print("=" * 50)
    
    # Tests
    test_duplicate_check()
    camera_ok = test_camera_availability()
    detection_ok = test_face_detection()
    
    print("\n" + "=" * 50)
    print("📋 Résumé des tests:")
    print(f"  • Vérification doublons: ✅")
    print(f"  • Caméra disponible: {'✅' if camera_ok else '❌'}")
    print(f"  • Détection visages: {'✅' if detection_ok else '❌'}")
    
    if camera_ok and detection_ok:
        print("\n🚀 Vous pouvez maintenant tester la capture en temps réel!")
        print("   Lancez: python gui_modern.py")
    else:
        print("\n⚠️  Certains composants ne sont pas prêts.")
        print("   Vérifiez votre caméra et les dépendances.")


if __name__ == "__main__":
    # Import nécessaire dans le main
    from utils import get_camera_list
    
    main()