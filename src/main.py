#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Application de Reconnaissance Faciale Cerdo
Point d'entrée principal de l'application.

Author: Hopper Cerly
Date: 2025-09-27
"""

import sys
import os
import argparse
from pathlib import Path

# Ajouter le répertoire src au path Python
sys.path.append(str(Path(__file__).parent))

try:
    from face_detector import FaceDetector
    from face_recognizer_offline import FaceRecognizerOffline as FaceRecognizer
    from utils import setup_logging, create_directories
except ImportError as e:
    print(f"Erreur d'importation: {e}")
    print("Assurez-vous que toutes les dépendances sont installées:")
    print("pip install opencv-python numpy pillow")
    sys.exit(1)


def main():
    """
    Fonction principale de l'application.
    """
    # Configuration de l'argument parser
    parser = argparse.ArgumentParser(
        description="Application de Reconnaissance Faciale Cerdo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python main.py --mode detect          # Détection en temps réel
  python main.py --mode recognize       # Reconnaissance en temps réel
  python main.py --mode train          # Entraîner le modèle
  python main.py --image chemin.jpg     # Analyser une image
        """
    )
    
    parser.add_argument(
        "--mode", 
        choices=["detect", "recognize", "train"],
        default="detect",
        help="Mode de fonctionnement (défaut: detect)"
    )
    
    parser.add_argument(
        "--image",
        type=str,
        help="Chemin vers une image à analyser"
    )
    
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Index de la caméra (défaut: 0)"
    )
    
    parser.add_argument(
        "--output-dir",
        type=str,
        default="data",
        help="Répertoire de sortie pour les données (défaut: data)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Mode verbose"
    )
    
    args = parser.parse_args()
    
    # Configuration du logging
    setup_logging(verbose=args.verbose)
    
    # Création des répertoires nécessaires
    create_directories(args.output_dir)
    
    print("=== Application de Reconnaissance Faciale Cerdo ===")
    print(f"Mode: {args.mode}")
    
    try:
        if args.image:
            # Mode analyse d'image
            print(f"Analyse de l'image: {args.image}")
            analyze_image(args.image, args.mode)
        else:
            # Mode caméra en temps réel
            if args.mode == "detect":
                print("Démarrage de la détection de visages en temps réel...")
                real_time_detection(args.camera)
            elif args.mode == "recognize":
                print("Démarrage de la reconnaissance de visages en temps réel...")
                real_time_recognition(args.camera)
            elif args.mode == "train":
                print("Entraînement du modèle de reconnaissance...")
                train_model(args.output_dir)
                
    except KeyboardInterrupt:
        print("\\nArrêt de l'application par l'utilisateur.")
    except Exception as e:
        print(f"Erreur: {e}")
        return 1
    
    print("Application terminée.")
    return 0


def analyze_image(image_path, mode):
    """
    Analyse une image unique.
    
    Args:
        image_path (str): Chemin vers l'image
        mode (str): Mode d'analyse
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image non trouvée: {image_path}")
    
    detector = FaceDetector()
    
    if mode == "detect":
        faces = detector.detect_faces_in_image(image_path)
        print(f"Nombre de visages détectés: {len(faces)}")
    elif mode == "recognize":
        recognizer = FaceRecognizer()
        results = recognizer.recognize_faces_in_image(image_path)
        print(f"Résultats de reconnaissance: {results}")


def real_time_detection(camera_index):
    """
    Détection de visages en temps réel.
    
    Args:
        camera_index (int): Index de la caméra
    """
    detector = FaceDetector()
    detector.start_real_time_detection(camera_index)


def real_time_recognition(camera_index):
    """
    Reconnaissance de visages en temps réel.
    
    Args:
        camera_index (int): Index de la caméra
    """
    recognizer = FaceRecognizer()
    recognizer.start_real_time_recognition(camera_index)


def train_model(data_dir):
    """
    Entraîne le modèle de reconnaissance.
    
    Args:
        data_dir (str): Répertoire contenant les données d'entraînement
    """
    recognizer = FaceRecognizer()
    recognizer.train_model(data_dir)


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)