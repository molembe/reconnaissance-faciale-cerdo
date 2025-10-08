#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Module de reconnaissance faciale OFFLINE utilisant uniquement OpenCV.
Cette version fonctionne sans internet et sans dépendances complexes.

Author: Hopper Cerly
Date: 2025-09-27
"""

import cv2
import numpy as np
import pickle
import logging
from typing import List, Dict, Tuple, Optional
import os
from pathlib import Path
from collections import defaultdict


class FaceRecognizerOffline:
    """
    Classe pour la reconnaissance faciale simple utilisant uniquement OpenCV.
    Utilise la comparaison d'histogrammes et de caractéristiques pour la reconnaissance.
    """
    
    def __init__(self, database_path: str = "data/face_database_offline.pkl"):
        """
        Initialise le système de reconnaissance faciale offline.
        
        Args:
            database_path (str): Chemin vers la base de données des visages.
        """
        self.database_path = database_path
        
        # Base de données des visages connus (histogrammes et caractéristiques)
        self.known_face_data = []  # Liste de dictionnaires avec 'name', 'histogram', 'features'
        self.known_face_names = []
        
        # Statistiques
        self.recognition_stats = defaultdict(int)
        
        # Détecteur de visages pour l'extraction
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Détecteur de caractéristiques SIFT (si disponible) ou ORB
        try:
            self.feature_detector = cv2.SIFT_create()
            self.detector_type = "SIFT"
        except AttributeError:
            try:
                self.feature_detector = cv2.ORB_create()
                self.detector_type = "ORB"
            except:
                self.feature_detector = None
                self.detector_type = "None"
        
        self.logger = logging.getLogger(__name__)
        
        # Charger la base de données existante
        self.load_database()
        
        self.logger.info(f"Système de reconnaissance offline initialisé avec {len(self.known_face_names)} visages")
        self.logger.info(f"Détecteur de caractéristiques: {self.detector_type}")
    
    def extract_face_features(self, face_image: np.ndarray) -> Dict:
        """
        Extrait les caractéristiques d'un visage (histogramme + descripteurs).
        
        Args:
            face_image (np.ndarray): Image du visage (déjà découpée).
            
        Returns:
            Dict: Dictionnaire avec les caractéristiques extraites.
        """
        # Redimensionner l'image du visage à une taille standard
        face_resized = cv2.resize(face_image, (100, 100))
        
        # Convertir en niveaux de gris
        if len(face_resized.shape) == 3:
            gray_face = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
        else:
            gray_face = face_resized
        
        features = {}
        
        # 1. Histogramme des niveaux de gris
        hist = cv2.calcHist([gray_face], [0], None, [256], [0, 256])
        features['histogram'] = hist.flatten()
        
        # 2. Histogramme LBP (Local Binary Pattern) simplifié
        lbp = self._calculate_simple_lbp(gray_face)
        lbp_hist = cv2.calcHist([lbp], [0], None, [256], [0, 256])
        features['lbp_histogram'] = lbp_hist.flatten()
        
        # 3. Caractéristiques géométriques simples
        features['mean_intensity'] = np.mean(gray_face)
        features['std_intensity'] = np.std(gray_face)
        
        # 4. Descripteurs de points-clés (si détecteur disponible)
        if self.feature_detector:
            keypoints, descriptors = self.feature_detector.detectAndCompute(gray_face, None)
            if descriptors is not None:
                # Prendre la moyenne des descripteurs pour avoir une signature fixe
                features['descriptors_mean'] = np.mean(descriptors, axis=0)
            else:
                features['descriptors_mean'] = np.zeros(128 if self.detector_type == "SIFT" else 32)
        
        return features
    
    def _calculate_simple_lbp(self, image: np.ndarray) -> np.ndarray:
        """
        Calcule un LBP (Local Binary Pattern) simplifié.
        
        Args:
            image (np.ndarray): Image en niveaux de gris.
            
        Returns:
            np.ndarray: Image LBP.
        """
        rows, cols = image.shape
        lbp = np.zeros_like(image, dtype=np.uint8)
        
        for i in range(1, rows - 1):
            for j in range(1, cols - 1):
                center = image[i, j]
                binary_string = ""
                
                # Parcourir les 8 voisins
                neighbors = [
                    image[i-1, j-1], image[i-1, j], image[i-1, j+1],
                    image[i, j+1], image[i+1, j+1], image[i+1, j],
                    image[i+1, j-1], image[i, j-1]
                ]
                
                for neighbor in neighbors:
                    binary_string += '1' if neighbor >= center else '0'
                
                lbp[i, j] = int(binary_string, 2)
        
        return lbp
    
    def compare_faces(self, features1: Dict, features2: Dict) -> float:
        """
        Compare deux ensembles de caractéristiques faciales.
        
        Args:
            features1 (Dict): Premières caractéristiques.
            features2 (Dict): Secondes caractéristiques.
            
        Returns:
            float: Score de similarité (plus bas = plus similaire).
        """
        total_distance = 0.0
        comparisons = 0
        
        # Comparaison des histogrammes
        if 'histogram' in features1 and 'histogram' in features2:
            hist_distance = cv2.compareHist(features1['histogram'], features2['histogram'], cv2.HISTCMP_CHISQR)
            total_distance += hist_distance * 0.3  # Poids 30%
            comparisons += 1
        
        # Comparaison des histogrammes LBP
        if 'lbp_histogram' in features1 and 'lbp_histogram' in features2:
            lbp_distance = cv2.compareHist(features1['lbp_histogram'], features2['lbp_histogram'], cv2.HISTCMP_CHISQR)
            total_distance += lbp_distance * 0.4  # Poids 40%
            comparisons += 1
        
        # Comparaison des caractéristiques géométriques
        if 'mean_intensity' in features1 and 'mean_intensity' in features2:
            intensity_diff = abs(features1['mean_intensity'] - features2['mean_intensity']) / 255.0
            total_distance += intensity_diff * 0.1  # Poids 10%
            comparisons += 1
        
        # Comparaison des descripteurs
        if ('descriptors_mean' in features1 and 'descriptors_mean' in features2 and
            features1['descriptors_mean'] is not None and features2['descriptors_mean'] is not None):
            desc_distance = np.linalg.norm(features1['descriptors_mean'] - features2['descriptors_mean'])
            total_distance += desc_distance * 0.2  # Poids 20%
            comparisons += 1
        
        return total_distance / max(comparisons, 1)
    
    def add_face_to_database(self, image_path: str, name: str) -> bool:
        """
        Ajoute un nouveau visage à la base de données.
        
        Args:
            image_path (str): Chemin vers l'image du visage.
            name (str): Nom de la personne.
            
        Returns:
            bool: True si ajouté avec succès, False sinon.
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Image non trouvée: {image_path}")
                return False
            
            # Charger l'image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error(f"Impossible de charger l'image: {image_path}")
                return False
            
            # Détecter les visages
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) == 0:
                self.logger.warning(f"Aucun visage détecté dans {image_path}")
                return False
            
            # Prendre le premier visage (le plus grand)
            if len(faces) > 1:
                # Trier par taille (aire) décroissante
                faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)
            
            x, y, w, h = faces[0]
            face_image = image[y:y+h, x:x+w]
            
            # Extraire les caractéristiques
            features = self.extract_face_features(face_image)
            
            # Créer l'entrée de base de données
            face_data = {
                'name': name,
                'features': features,
                'image_path': image_path
            }
            
            # Ajouter à la base de données
            self.known_face_data.append(face_data)
            self.known_face_names.append(name)
            
            # Sauvegarder
            self.save_database()
            
            self.logger.info(f"Visage ajouté: {name} ({image_path})")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout du visage: {e}")
            return False
    
    def recognize_face(self, face_image: np.ndarray, threshold: float = 100.0) -> Tuple[str, float]:
        """
        Reconnaît un visage.
        
        Args:
            face_image (np.ndarray): Image du visage à reconnaître.
            threshold (float): Seuil de reconnaissance.
            
        Returns:
            Tuple[str, float]: Nom de la personne et score de confiance.
        """
        if len(self.known_face_data) == 0:
            return "Inconnu", 0.0
        
        # Extraire les caractéristiques du visage à reconnaître
        test_features = self.extract_face_features(face_image)
        
        best_match = "Inconnu"
        best_distance = float('inf')
        
        # Comparer avec tous les visages connus
        for face_data in self.known_face_data:
            distance = self.compare_faces(test_features, face_data['features'])
            
            if distance < best_distance:
                best_distance = distance
                best_match = face_data['name']
        
        # Appliquer le seuil
        if best_distance > threshold:
            best_match = "Inconnu"
            confidence = 0.0
        else:
            # Convertir la distance en score de confiance (0-1)
            confidence = max(0.0, 1.0 - (best_distance / threshold))
        
        self.recognition_stats[best_match] += 1
        return best_match, confidence
    
    def recognize_faces_in_image(self, image_path: str) -> List[Dict]:
        """
        Reconnaît tous les visages dans une image.
        
        Args:
            image_path (str): Chemin vers l'image.
            
        Returns:
            List[Dict]: Liste des résultats de reconnaissance.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image non trouvée: {image_path}")
        
        # Charger l'image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Impossible de charger l'image: {image_path}")
        
        # Détecter les visages
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        results = []
        
        for (x, y, w, h) in faces:
            # Extraire le visage
            face_image = image[y:y+h, x:x+w]
            
            # Reconnaître
            name, confidence = self.recognize_face(face_image)
            
            result = {
                'name': name,
                'confidence': confidence,
                'location': (x, y, w, h)
            }
            
            results.append(result)
        
        self.logger.info(f"Reconnus {len(results)} visage(s) dans {image_path}")
        return results
    
    def start_real_time_recognition(self, camera_index: int = 0) -> None:
        """
        Lance la reconnaissance de visages en temps réel.
        
        Args:
            camera_index (int): Index de la caméra à utiliser.
        """
        if len(self.known_face_data) == 0:
            print("Aucun visage dans la base de données. Ajoutez des visages d'abord.")
            return
        
        self.logger.info(f"Démarrage de la reconnaissance en temps réel (caméra {camera_index})")
        
        # Initialiser la capture vidéo
        cap = cv2.VideoCapture(camera_index)
        
        if not cap.isOpened():
            raise RuntimeError(f"Impossible d'ouvrir la caméra {camera_index}")
        
        print("Reconnaissance en cours... Appuyez sur 'q' pour quitter")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Détecter les visages
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
                
                # Traiter chaque visage
                for (x, y, w, h) in faces:
                    face_image = frame[y:y+h, x:x+w]
                    name, confidence = self.recognize_face(face_image)
                    
                    # Choisir la couleur
                    color = (0, 255, 0) if name != "Inconnu" else (0, 0, 255)
                    
                    # Dessiner le rectangle
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    
                    # Ajouter le label
                    label = f"{name} ({confidence:.2f})"
                    cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                # Afficher les statistiques
                y_offset = 30
                for name, count in self.recognition_stats.items():
                    if count > 0:
                        text = f"{name}: {count}"
                        cv2.putText(frame, text, (10, y_offset), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                        y_offset += 20
                
                # Afficher la frame
                cv2.imshow('Reconnaissance Faciale Offline - Cerdo', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                    
        finally:
            cap.release()
            cv2.destroyAllWindows()
            self.logger.info("Reconnaissance terminée")
    
    def train_model(self, data_dir: str) -> None:
        """
        Entraîne le modèle avec les images dans un répertoire.
        
        Args:
            data_dir (str): Répertoire contenant les sous-dossiers avec images.
        """
        data_path = Path(data_dir)
        
        if not data_path.exists():
            raise FileNotFoundError(f"Répertoire non trouvé: {data_dir}")
        
        print(f"Entraînement offline à partir de {data_dir}...")
        
        # Parcourir les sous-répertoires
        for person_dir in data_path.iterdir():
            if not person_dir.is_dir():
                continue
            
            person_name = person_dir.name
            print(f"Traitement des images pour: {person_name}")
            
            # Traiter toutes les images
            image_files = list(person_dir.glob("*.jpg")) + list(person_dir.glob("*.jpeg")) + list(person_dir.glob("*.png"))
            
            for image_file in image_files:
                print(f"  Ajout de {image_file.name}...")
                success = self.add_face_to_database(str(image_file), person_name)
                if not success:
                    print(f"    Échec pour {image_file.name}")
        
        print(f"Entraînement terminé. Base de données: {len(self.known_face_names)} visages")
    
    def save_database(self) -> None:
        """Sauvegarde la base de données."""
        try:
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.database_path, 'wb') as f:
                pickle.dump({
                    'face_data': self.known_face_data,
                    'names': self.known_face_names,
                    'detector_type': self.detector_type
                }, f)
            
            self.logger.info(f"Base de données sauvegardée: {self.database_path}")
        except Exception as e:
            self.logger.error(f"Erreur lors de la sauvegarde: {e}")
    
    def load_database(self) -> None:
        """Charge la base de données."""
        try:
            if os.path.exists(self.database_path):
                with open(self.database_path, 'rb') as f:
                    data = pickle.load(f)
                
                self.known_face_data = data.get('face_data', [])
                self.known_face_names = data.get('names', [])
                
                self.logger.info(f"Base de données chargée: {len(self.known_face_names)} visages")
            else:
                self.logger.info("Aucune base de données existante")
        except Exception as e:
            self.logger.error(f"Erreur lors du chargement: {e}")
            self.known_face_data = []
            self.known_face_names = []
    
    def clear_database(self) -> None:
        """Vide la base de données."""
        self.known_face_data = []
        self.known_face_names = []
        self.recognition_stats.clear()
        self.save_database()
        self.logger.info("Base de données vidée")
    
    def list_known_faces(self) -> List[str]:
        """Retourne la liste des visages connus."""
        return list(set(self.known_face_names))
    
    def get_recognition_stats(self) -> Dict[str, int]:
        """Retourne les statistiques de reconnaissance."""
        return dict(self.recognition_stats)