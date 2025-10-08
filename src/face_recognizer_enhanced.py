#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Module de reconnaissance faciale amélioré avec base de données SQLite et système d'alertes.

Author: Hopper Cerly
Date: 2025-09-28
"""

import cv2
import numpy as np
import logging
from typing import List, Dict, Tuple, Optional
import os
from pathlib import Path
from collections import defaultdict
from datetime import datetime

from database_manager import DatabaseManager
from alert_system import AlertSystem


class FaceRecognizerEnhanced:
    """
    Classe de reconnaissance faciale améliorée avec SQLite et alertes.
    """
    
    def __init__(self, 
                 tolerance: float = 100.0,
                 model: str = "hog",
                 database_path: str = "data/face_recognition.db"):
        """
        Initialise le système de reconnaissance faciale amélioré.
        
        Args:
            tolerance (float): Seuil de tolérance pour la reconnaissance.
            model (str): Modèle à utiliser ('hog' ou 'cnn').
            database_path (str): Chemin vers la base de données SQLite.
        """
        self.tolerance = tolerance
        self.model = model
        
        # Initialiser la base de données SQLite
        self.db = DatabaseManager(database_path)
        
        # Initialiser le système d'alertes
        self.alert_system = AlertSystem()
        
        # Cache des encodages pour améliorer les performances
        self.encodings_cache = []
        self.cache_loaded = False
        
        # Détecteur de visages
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Détecteur de caractéristiques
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
        
        # Session de reconnaissance courante
        self.current_session_id = None
        
        # Statistiques
        self.session_stats = {
            'detections': 0,
            'unknown_faces': 0,
            'known_faces': 0,
            'start_time': datetime.now()
        }
        
        self.logger = logging.getLogger(__name__)
        
        # Charger le cache des encodages
        self._load_encodings_cache()
        
        self.logger.info(f"Système de reconnaissance amélioré initialisé")
        self.logger.info(f"Détecteur: {self.detector_type}, Visages en cache: {len(self.encodings_cache)}")
    
    def _load_encodings_cache(self):
        """Charge tous les encodages en mémoire pour améliorer les performances."""
        try:
            self.encodings_cache = self.db.get_face_encodings()
            self.cache_loaded = True
            self.logger.info(f"Cache des encodages chargé: {len(self.encodings_cache)} encodages")
        except Exception as e:
            self.logger.error(f"Erreur lors du chargement du cache: {e}")
            self.encodings_cache = []
            self.cache_loaded = False
    
    def _refresh_cache(self):
        """Actualise le cache des encodages."""
        self._load_encodings_cache()
    
    def extract_face_features(self, face_image: np.ndarray) -> Dict:
        """
        Extrait les caractéristiques d'un visage.
        
        Args:
            face_image (np.ndarray): Image du visage.
            
        Returns:
            Dict: Caractéristiques extraites.
        """
        # Redimensionner l'image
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
        
        # 2. Histogramme LBP simplifié
        lbp = self._calculate_simple_lbp(gray_face)
        lbp_hist = cv2.calcHist([lbp], [0], None, [256], [0, 256])
        features['lbp_histogram'] = lbp_hist.flatten()
        
        # 3. Caractéristiques géométriques
        features['mean_intensity'] = np.mean(gray_face)
        features['std_intensity'] = np.std(gray_face)
        
        # 4. Descripteurs de points-clés
        if self.feature_detector:
            keypoints, descriptors = self.feature_detector.detectAndCompute(gray_face, None)
            if descriptors is not None:
                features['descriptors_mean'] = np.mean(descriptors, axis=0)
            else:
                features['descriptors_mean'] = np.zeros(128 if self.detector_type == "SIFT" else 32)
        
        return features
    
    def _calculate_simple_lbp(self, image: np.ndarray) -> np.ndarray:
        """Calcule un LBP simplifié."""
        rows, cols = image.shape
        lbp = np.zeros_like(image, dtype=np.uint8)
        
        for i in range(1, rows - 1):
            for j in range(1, cols - 1):
                center = image[i, j]
                binary_string = ""
                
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
            total_distance += hist_distance * 0.3
            comparisons += 1
        
        # Comparaison des histogrammes LBP
        if 'lbp_histogram' in features1 and 'lbp_histogram' in features2:
            lbp_distance = cv2.compareHist(features1['lbp_histogram'], features2['lbp_histogram'], cv2.HISTCMP_CHISQR)
            total_distance += lbp_distance * 0.4
            comparisons += 1
        
        # Comparaison des caractéristiques géométriques
        if 'mean_intensity' in features1 and 'mean_intensity' in features2:
            intensity_diff = abs(features1['mean_intensity'] - features2['mean_intensity']) / 255.0
            total_distance += intensity_diff * 0.1
            comparisons += 1
        
        # Comparaison des descripteurs
        if ('descriptors_mean' in features1 and 'descriptors_mean' in features2 and
            features1['descriptors_mean'] is not None and features2['descriptors_mean'] is not None):
            desc_distance = np.linalg.norm(features1['descriptors_mean'] - features2['descriptors_mean'])
            total_distance += desc_distance * 0.2
            comparisons += 1
        
        return total_distance / max(comparisons, 1)
    
    def add_face_to_database(self, image_path: str, name: str) -> bool:
        """
        Ajoute un nouveau visage à la base de données.
        
        Args:
            image_path (str): Chemin vers l'image.
            name (str): Nom de la personne.
            
        Returns:
            bool: True si ajouté avec succès.
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Image non trouvée: {image_path}")
                return False
            
            # Charger et traiter l'image
            image = cv2.imread(image_path)
            if image is None:
                return False
            
            # Détecter le visage
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) == 0:
                self.logger.warning(f"Aucun visage détecté dans {image_path}")
                return False
            
            # Prendre le plus grand visage
            if len(faces) > 1:
                faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)
            
            x, y, w, h = faces[0]
            face_image = image[y:y+h, x:x+w]
            
            # Extraire les caractéristiques
            features = self.extract_face_features(face_image)
            
            # Ajouter la personne à la base de données
            person_id = self.db.add_person(name)
            
            # Ajouter l'encodage
            encoding_id = self.db.add_face_encoding(person_id, features, image_path)
            
            # Actualiser le cache
            self._refresh_cache()
            
            self.logger.info(f"Visage ajouté: {name} (person_id: {person_id}, encoding_id: {encoding_id})")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout du visage: {e}")
            return False
    
    def recognize_face(self, face_image: np.ndarray, threshold: float = None) -> Tuple[str, float]:
        """
        Reconnaît un visage.
        
        Args:
            face_image (np.ndarray): Image du visage.
            threshold (float): Seuil de reconnaissance.
            
        Returns:
            Tuple[str, float]: Nom et score de confiance.
        """
        if threshold is None:
            threshold = self.tolerance
        
        if len(self.encodings_cache) == 0:
            return "Inconnu", 0.0
        
        # Extraire les caractéristiques
        test_features = self.extract_face_features(face_image)
        
        best_match = "Inconnu"
        best_distance = float('inf')
        best_person_id = None
        
        # Comparer avec tous les visages connus
        for encoding_data in self.encodings_cache:
            distance = self.compare_faces(test_features, encoding_data['features'])
            
            if distance < best_distance:
                best_distance = distance
                best_match = encoding_data['person_name']
                best_person_id = encoding_data['person_id']
        
        # Appliquer le seuil et calculer la confiance
        if best_distance > threshold:
            best_match = "Inconnu"
            confidence = 0.0
            best_person_id = None
        else:
            confidence = max(0.0, 1.0 - (best_distance / threshold))
        
        # Mettre à jour les statistiques de la base de données
        self.db.update_recognition_stats(best_match, confidence, best_person_id)
        
        return best_match, confidence
    
    def recognize_faces_in_image(self, image_path: str) -> List[Dict]:
        """
        Reconnaît tous les visages dans une image.
        
        Args:
            image_path (str): Chemin vers l'image.
            
        Returns:
            List[Dict]: Résultats de reconnaissance.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image non trouvée: {image_path}")
        
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Impossible de charger l'image: {image_path}")
        
        return self._process_frame_recognition(image)
    
    def _process_frame_recognition(self, frame: np.ndarray, save_alerts: bool = True) -> List[Dict]:
        """
        Traite une frame pour la reconnaissance avec alertes.
        
        Args:
            frame (np.ndarray): Frame à traiter.
            save_alerts (bool): Sauvegarder les alertes.
            
        Returns:
            List[Dict]: Résultats de reconnaissance.
        """
        # Détecter les visages
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        results = []
        
        for (x, y, w, h) in faces:
            # Extraire le visage
            face_image = frame[y:y+h, x:x+w]
            
            # Reconnaître
            name, confidence = self.recognize_face(face_image)
            
            # Mettre à jour les statistiques de session
            self.session_stats['detections'] += 1
            
            # Gérer les alertes
            if save_alerts:
                if name == "Inconnu":
                    self.session_stats['unknown_faces'] += 1
                    # Déclencher l'alerte pour visage inconnu
                    self.alert_system.on_unknown_face_detected(
                        face_image, frame, confidence, (x, y, w, h)
                    )
                    
                    # Ajouter à la session de base de données si active
                    if self.current_session_id:
                        person_info = self.db.get_person_by_name(name)
                        person_id = person_info['id'] if person_info else None
                        self.db.add_detection(self.current_session_id, name, confidence, person_id)
                
                else:
                    self.session_stats['known_faces'] += 1
                    # Déclencher l'alerte pour visage connu
                    self.alert_system.on_known_face_detected(
                        name, confidence, face_image, (x, y, w, h)
                    )
                    
                    # Ajouter à la session
                    if self.current_session_id:
                        person_info = self.db.get_person_by_name(name)
                        person_id = person_info['id'] if person_info else None
                        self.db.add_detection(self.current_session_id, name, confidence, person_id)
            
            result = {
                'name': name,
                'confidence': confidence,
                'location': (x, y, w, h),
                'timestamp': datetime.now().isoformat()
            }
            
            results.append(result)
        
        return results
    
    def start_recognition_session(self, mode: str = 'recognition') -> int:
        """
        Démarre une session de reconnaissance.
        
        Args:
            mode (str): Mode de reconnaissance.
            
        Returns:
            int: ID de la session.
        """
        self.current_session_id = self.db.start_recognition_session(mode)
        self.session_stats = {
            'detections': 0,
            'unknown_faces': 0,
            'known_faces': 0,
            'start_time': datetime.now()
        }
        
        self.logger.info(f"Session de reconnaissance démarrée: {self.current_session_id}")
        return self.current_session_id
    
    def end_recognition_session(self):
        """Termine la session de reconnaissance courante."""
        if self.current_session_id:
            self.db.end_recognition_session(self.current_session_id)
            
            duration = datetime.now() - self.session_stats['start_time']
            self.logger.info(f"Session {self.current_session_id} terminée")
            self.logger.info(f"Durée: {duration}, Détections: {self.session_stats['detections']}")
            
            self.current_session_id = None
    
    def start_real_time_recognition(self, camera_index: int = 0):
        """Lance la reconnaissance en temps réel avec alertes."""
        if len(self.encodings_cache) == 0:
            print("Aucun visage dans la base de données. Ajoutez des visages d'abord.")
            return
        
        self.logger.info(f"Démarrage reconnaissance temps réel (caméra {camera_index})")
        
        # Démarrer une session
        session_id = self.start_recognition_session('real_time_recognition')
        
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            raise RuntimeError(f"Impossible d'ouvrir la caméra {camera_index}")
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print("Reconnaissance en cours... 'q' = quitter, 's' = stats, 'c' = nettoyer alertes")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Traiter la frame
                results = self._process_frame_recognition(frame, save_alerts=True)
                
                # Dessiner les résultats
                for result in results:
                    x, y, w, h = result['location']
                    name = result['name']
                    confidence = result['confidence']
                    
                    color = (0, 255, 0) if name != "Inconnu" else (0, 0, 255)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    
                    label = f"{name} ({confidence:.2f})"
                    cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                # Afficher les statistiques sur la frame
                stats_text = f"Session: {session_id} | Détections: {self.session_stats['detections']} | Inconnus: {self.session_stats['unknown_faces']}"
                cv2.putText(frame, stats_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                cv2.imshow('Reconnaissance Faciale Améliorée - Cerdo', frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    # Afficher les statistiques
                    self._print_session_stats()
                elif key == ord('c'):
                    # Nettoyer les anciennes alertes
                    self.alert_system.cleanup_old_alerts()
                    print("Nettoyage des anciennes alertes effectué")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            self.end_recognition_session()
            self.logger.info("Reconnaissance terminée")
    
    def _print_session_stats(self):
        """Affiche les statistiques de la session courante."""
        duration = datetime.now() - self.session_stats['start_time']
        print("\n" + "="*50)
        print("STATISTIQUES DE SESSION")
        print("="*50)
        print(f"Session ID: {self.current_session_id}")
        print(f"Durée: {duration}")
        print(f"Total détections: {self.session_stats['detections']}")
        print(f"Visages connus: {self.session_stats['known_faces']}")
        print(f"Visages inconnus: {self.session_stats['unknown_faces']}")
        
        # Statistiques des alertes
        alert_stats = self.alert_system.get_stats()
        print(f"Alertes sonores jouées: {alert_stats['unknown_faces'] + alert_stats['known_faces']}")
        print(f"Images sauvegardées: {alert_stats['total_saved_unknown']}")
        print("="*50 + "\n")
    
    def train_model(self, data_dir: str):
        """
        Entraîne le modèle à partir d'un répertoire.
        
        Args:
            data_dir (str): Répertoire contenant les données.
        """
        data_path = Path(data_dir)
        if not data_path.exists():
            raise FileNotFoundError(f"Répertoire non trouvé: {data_dir}")
        
        print(f"Entraînement à partir de {data_dir}...")
        
        for person_dir in data_path.iterdir():
            if not person_dir.is_dir():
                continue
            
            person_name = person_dir.name
            print(f"Traitement: {person_name}")
            
            image_files = list(person_dir.glob("*.jpg")) + list(person_dir.glob("*.jpeg")) + list(person_dir.glob("*.png"))
            
            for image_file in image_files:
                print(f"  Ajout de {image_file.name}...")
                success = self.add_face_to_database(str(image_file), person_name)
                if not success:
                    print(f"    Échec pour {image_file.name}")
        
        print(f"Entraînement terminé. {len(self.encodings_cache)} encodages en base.")
    
    def list_known_faces(self) -> List[str]:
        """Retourne la liste des visages connus."""
        persons = self.db.get_all_persons()
        return [person['name'] for person in persons]
    
    def get_recognition_stats(self) -> Dict[str, int]:
        """Retourne les statistiques de reconnaissance."""
        return self.db.get_recognition_stats()
    
    def get_detailed_stats(self) -> Dict:
        """Retourne des statistiques détaillées."""
        db_stats = self.db.get_detailed_stats()
        alert_stats = self.alert_system.get_stats()
        
        return {
            'database': db_stats,
            'alerts': alert_stats,
            'session': self.session_stats.copy(),
            'cache_info': {
                'encodings_loaded': len(self.encodings_cache),
                'cache_status': 'loaded' if self.cache_loaded else 'error'
            }
        }
    
    def clear_database(self):
        """Vide la base de données."""
        self.db.clear_all_data()
        self._refresh_cache()
        self.logger.info("Base de données vidée")
    
    def export_data(self, export_path: str):
        """Exporte les données."""
        self.db.export_data(export_path)
        
        # Exporter aussi les alertes
        alerts_export = export_path.replace('.json', '_alerts.json')
        self.alert_system.export_alerts_summary(alerts_export)
        
        self.logger.info(f"Données exportées vers {export_path} et {alerts_export}")