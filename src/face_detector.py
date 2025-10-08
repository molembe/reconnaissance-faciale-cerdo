#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Module de détection de visages utilisant OpenCV.

Author: Hopper Cerly
Date: 2025-09-27
"""

import cv2
import numpy as np
import logging
from typing import List, Tuple, Optional
import os
from pathlib import Path


class FaceDetector:
    """
    Classe pour la détection de visages utilisant OpenCV.
    """
    
    def __init__(self, 
                 cascade_path: Optional[str] = None,
                 scale_factor: float = 1.1,
                 min_neighbors: int = 5,
                 min_size: Tuple[int, int] = (30, 30)):
        """
        Initialise le détecteur de visages.
        
        Args:
            cascade_path (str, optional): Chemin vers le fichier cascade Haar.
            scale_factor (float): Facteur d'échelle pour la détection.
            min_neighbors (int): Nombre minimum de voisins requis.
            min_size (tuple): Taille minimum des visages à détecter.
        """
        self.scale_factor = scale_factor
        self.min_neighbors = min_neighbors
        self.min_size = min_size
        
        # Charger le classificateur Haar cascade
        if cascade_path is None:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        
        if not os.path.exists(cascade_path):
            raise FileNotFoundError(f"Fichier cascade non trouvé: {cascade_path}")
        
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if self.face_cascade.empty():
            raise ValueError("Impossible de charger le classificateur cascade")
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Détecteur de visages initialisé")
    
    def detect_faces_in_image(self, image_path: str) -> List[Tuple[int, int, int, int]]:
        """
        Détecte les visages dans une image.
        
        Args:
            image_path (str): Chemin vers l'image.
            
        Returns:
            List[Tuple[int, int, int, int]]: Liste des rectangles (x, y, w, h) des visages détectés.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image non trouvée: {image_path}")
        
        # Charger l'image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Impossible de charger l'image: {image_path}")
        
        # Détecter les visages
        faces = self._detect_faces(image)
        
        self.logger.info(f"Détectés {len(faces)} visage(s) dans {image_path}")
        return faces
    
    def detect_faces_in_frame(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Détecte les visages dans une frame.
        
        Args:
            frame (np.ndarray): Frame d'image.
            
        Returns:
            List[Tuple[int, int, int, int]]: Liste des rectangles des visages détectés.
        """
        return self._detect_faces(frame)
    
    def _detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Méthode privée pour détecter les visages.
        
        Args:
            image (np.ndarray): Image à analyser.
            
        Returns:
            List[Tuple[int, int, int, int]]: Liste des rectangles des visages.
        """
        # Convertir en niveaux de gris
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Égalisation d'histogramme pour améliorer la détection
        gray = cv2.equalizeHist(gray)
        
        # Détecter les visages
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=self.scale_factor,
            minNeighbors=self.min_neighbors,
            minSize=self.min_size,
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        return [tuple(face) for face in faces]
    
    def draw_faces_on_image(self, image: np.ndarray, faces: List[Tuple[int, int, int, int]]) -> np.ndarray:
        """
        Dessine des rectangles autour des visages détectés.
        
        Args:
            image (np.ndarray): Image originale.
            faces (List[Tuple[int, int, int, int]]): Liste des visages détectés.
            
        Returns:
            np.ndarray: Image avec les rectangles dessinés.
        """
        result_image = image.copy()
        
        for (x, y, w, h) in faces:
            # Dessiner un rectangle vert autour du visage
            cv2.rectangle(result_image, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Ajouter un label
            cv2.putText(result_image, 'Visage', (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return result_image
    
    def start_real_time_detection(self, camera_index: int = 0) -> None:
        """
        Lance la détection de visages en temps réel.
        
        Args:
            camera_index (int): Index de la caméra à utiliser.
        """
        self.logger.info(f"Démarrage de la détection en temps réel (caméra {camera_index})")
        
        # Initialiser la capture vidéo
        cap = cv2.VideoCapture(camera_index)
        
        if not cap.isOpened():
            raise RuntimeError(f"Impossible d'ouvrir la caméra {camera_index}")
        
        # Configuration de la résolution (optionnel)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print("Détection en cours... Appuyez sur 'q' pour quitter, 's' pour sauvegarder")
        
        try:
            while True:
                # Capturer une frame
                ret, frame = cap.read()
                if not ret:
                    self.logger.error("Impossible de lire la frame")
                    break
                
                # Détecter les visages
                faces = self.detect_faces_in_frame(frame)
                
                # Dessiner les rectangles
                frame_with_faces = self.draw_faces_on_image(frame, faces)
                
                # Afficher le nombre de visages détectés
                cv2.putText(frame_with_faces, f'Visages: {len(faces)}', (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                
                # Afficher la frame
                cv2.imshow('Détection de Visages - Cerdo', frame_with_faces)
                
                # Gestion des touches
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    # Sauvegarder l'image actuelle
                    timestamp = int(cv2.getTickCount())
                    filename = f"detection_{timestamp}.jpg"
                    cv2.imwrite(filename, frame_with_faces)
                    print(f"Image sauvegardée: {filename}")
                    
        except Exception as e:
            self.logger.error(f"Erreur durant la détection: {e}")
            
        finally:
            # Libérer les ressources
            cap.release()
            cv2.destroyAllWindows()
            self.logger.info("Détection terminée")
    
    def extract_face_regions(self, image: np.ndarray, faces: List[Tuple[int, int, int, int]]) -> List[np.ndarray]:
        """
        Extrait les régions de visages d'une image.
        
        Args:
            image (np.ndarray): Image originale.
            faces (List[Tuple[int, int, int, int]]): Liste des visages détectés.
            
        Returns:
            List[np.ndarray]: Liste des images de visages extraites.
        """
        face_regions = []
        
        for (x, y, w, h) in faces:
            # Ajouter une marge autour du visage
            margin = 20
            x_start = max(0, x - margin)
            y_start = max(0, y - margin)
            x_end = min(image.shape[1], x + w + margin)
            y_end = min(image.shape[0], y + h + margin)
            
            # Extraire la région du visage
            face_region = image[y_start:y_end, x_start:x_end]
            face_regions.append(face_region)
        
        return face_regions
    
    def save_detected_faces(self, image_path: str, output_dir: str = "data/detected_faces") -> List[str]:
        """
        Sauvegarde les visages détectés dans un répertoire.
        
        Args:
            image_path (str): Chemin vers l'image source.
            output_dir (str): Répertoire de sortie.
            
        Returns:
            List[str]: Liste des chemins des images de visages sauvegardées.
        """
        # Créer le répertoire de sortie
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Charger l'image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Impossible de charger l'image: {image_path}")
        
        # Détecter les visages
        faces = self.detect_faces_in_frame(image)
        
        # Extraire et sauvegarder les visages
        face_regions = self.extract_face_regions(image, faces)
        saved_paths = []
        
        base_name = Path(image_path).stem
        
        for i, face_region in enumerate(face_regions):
            face_filename = f"{base_name}_face_{i:03d}.jpg"
            face_path = Path(output_dir) / face_filename
            
            cv2.imwrite(str(face_path), face_region)
            saved_paths.append(str(face_path))
            
            self.logger.info(f"Visage sauvegardé: {face_path}")
        
        return saved_paths