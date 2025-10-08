#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Module de reconnaissance faciale utilisant la bibliothèque face_recognition.

Author: Hopper Cerly
Date: 2025-09-27
"""

import face_recognition
import cv2
import numpy as np
import pickle
import logging
from typing import List, Dict, Tuple, Optional
import os
from pathlib import Path
from collections import defaultdict


class FaceRecognizer:
    """
    Classe pour la reconnaissance faciale utilisant face_recognition.
    """
    
    def __init__(self, 
                 tolerance: float = 0.6,
                 model: str = "hog",
                 database_path: str = "data/face_database.pkl"):
        """
        Initialise le système de reconnaissance faciale.
        
        Args:
            tolerance (float): Seuil de tolérance pour la reconnaissance (0.0-1.0).
            model (str): Modèle à utiliser ('hog' ou 'cnn').
            database_path (str): Chemin vers la base de données des visages.
        """
        self.tolerance = tolerance
        self.model = model
        self.database_path = database_path
        
        # Base de données des visages connus
        self.known_face_encodings = []
        self.known_face_names = []
        
        # Statistiques
        self.recognition_stats = defaultdict(int)
        
        self.logger = logging.getLogger(__name__)
        
        # Charger la base de données existante
        self.load_database()
        
        self.logger.info(f"Système de reconnaissance initialisé avec {len(self.known_face_names)} visages connus")
    
    def encode_face(self, image_path: str) -> Optional[np.ndarray]:
        """
        Encode un visage à partir d'une image.
        
        Args:
            image_path (str): Chemin vers l'image.
            
        Returns:
            Optional[np.ndarray]: Encodage du visage ou None si aucun visage trouvé.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image non trouvée: {image_path}")
        
        # Charger l'image
        image = face_recognition.load_image_file(image_path)
        
        # Obtenir les encodages des visages
        face_encodings = face_recognition.face_encodings(image, model=self.model)
        
        if len(face_encodings) == 0:
            self.logger.warning(f"Aucun visage trouvé dans {image_path}")
            return None
        
        if len(face_encodings) > 1:
            self.logger.warning(f"Plusieurs visages trouvés dans {image_path}, utilisation du premier")
        
        return face_encodings[0]
    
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
            face_encoding = self.encode_face(image_path)
            
            if face_encoding is None:
                return False
            
            # Vérifier si ce visage existe déjà
            if len(self.known_face_encodings) > 0:
                matches = face_recognition.compare_faces(
                    self.known_face_encodings, 
                    face_encoding, 
                    tolerance=self.tolerance
                )
                
                if any(matches):
                    existing_index = matches.index(True)
                    existing_name = self.known_face_names[existing_index]
                    self.logger.warning(f"Visage similaire déjà existant: {existing_name}")
                    
                    # Demander confirmation pour remplacer
                    if name != existing_name:
                        self.logger.info(f"Remplacement du nom {existing_name} par {name}")
                        self.known_face_names[existing_index] = name
                        self.save_database()
                        return True
            
            # Ajouter le nouveau visage
            self.known_face_encodings.append(face_encoding)
            self.known_face_names.append(name)
            
            # Sauvegarder la base de données
            self.save_database()
            
            self.logger.info(f"Visage ajouté: {name} ({image_path})")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout du visage: {e}")
            return False
    
    def recognize_face(self, face_encoding: np.ndarray) -> Tuple[str, float]:
        """
        Reconnaît un visage à partir de son encodage.
        
        Args:
            face_encoding (np.ndarray): Encodage du visage à reconnaître.
            
        Returns:
            Tuple[str, float]: Nom de la personne et distance de correspondance.
        """
        if len(self.known_face_encodings) == 0:
            return "Inconnu", 1.0
        
        # Comparer avec les visages connus
        face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
        best_match_index = np.argmin(face_distances)
        best_distance = face_distances[best_match_index]
        
        if best_distance <= self.tolerance:
            name = self.known_face_names[best_match_index]
            self.recognition_stats[name] += 1
            return name, best_distance
        else:
            self.recognition_stats["Inconnu"] += 1
            return "Inconnu", best_distance
    
    def recognize_faces_in_image(self, image_path: str) -> List[Dict[str, any]]:
        """
        Reconnaît tous les visages dans une image.
        
        Args:
            image_path (str): Chemin vers l'image.
            
        Returns:
            List[Dict[str, any]]: Liste des résultats de reconnaissance.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image non trouvée: {image_path}")
        
        # Charger l'image
        image = face_recognition.load_image_file(image_path)
        
        # Trouver les visages et leurs encodages
        face_locations = face_recognition.face_locations(image, model=self.model)
        face_encodings = face_recognition.face_encodings(image, face_locations)
        
        results = []
        
        for face_encoding, face_location in zip(face_encodings, face_locations):
            name, distance = self.recognize_face(face_encoding)
            
            # Convertir la localisation du format (top, right, bottom, left) vers (x, y, w, h)
            top, right, bottom, left = face_location
            x, y = left, top
            w, h = right - left, bottom - top
            
            result = {
                'name': name,
                'confidence': 1 - distance,
                'location': (x, y, w, h),
                'distance': distance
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
        self.logger.info(f"Démarrage de la reconnaissance en temps réel (caméra {camera_index})")
        
        if len(self.known_face_encodings) == 0:
            print("Aucun visage dans la base de données. Ajoutez des visages d'abord.")
            return
        
        # Initialiser la capture vidéo
        video_capture = cv2.VideoCapture(camera_index)
        
        if not video_capture.isOpened():
            raise RuntimeError(f"Impossible d'ouvrir la caméra {camera_index}")
        
        # Configuration de la résolution
        video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print("Reconnaissance en cours... Appuyez sur 'q' pour quitter")
        
        # Variables pour optimisation
        process_this_frame = True
        
        try:
            while True:
                ret, frame = video_capture.read()
                if not ret:
                    break
                
                # Optimisation: traiter une frame sur deux
                if process_this_frame:
                    # Réduire la taille de l'image pour accélérer le traitement
                    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                    
                    # Trouver les visages
                    face_locations = face_recognition.face_locations(rgb_small_frame)
                    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                    
                    face_names = []
                    face_confidences = []
                    
                    for face_encoding in face_encodings:
                        name, distance = self.recognize_face(face_encoding)
                        confidence = 1 - distance
                        
                        face_names.append(name)
                        face_confidences.append(confidence)
                
                process_this_frame = not process_this_frame
                
                # Afficher les résultats
                for (top, right, bottom, left), name, confidence in zip(face_locations, face_names, face_confidences):
                    # Remettre à l'échelle les coordonnées
                    top *= 4
                    right *= 4
                    bottom *= 4
                    left *= 4
                    
                    # Choisir la couleur selon la confiance
                    if name == "Inconnu":
                        color = (0, 0, 255)  # Rouge
                    else:
                        color = (0, 255, 0)  # Vert
                    
                    # Dessiner le rectangle
                    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                    
                    # Ajouter le label avec confiance
                    label = f"{name} ({confidence:.2f})"
                    cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                    cv2.putText(frame, label, (left + 6, bottom - 6), 
                               cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                
                # Afficher les statistiques
                y_offset = 30
                for name, count in self.recognition_stats.items():
                    if count > 0:
                        text = f"{name}: {count}"
                        cv2.putText(frame, text, (10, y_offset), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                        y_offset += 20
                
                # Afficher l'image
                cv2.imshow('Reconnaissance Faciale - Cerdo', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                    
        except Exception as e:
            self.logger.error(f"Erreur durant la reconnaissance: {e}")
            
        finally:
            video_capture.release()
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
        
        print(f"Entraînement à partir de {data_dir}...")
        
        # Parcourir les sous-répertoires (chaque sous-répertoire = une personne)
        for person_dir in data_path.iterdir():
            if not person_dir.is_dir():
                continue
            
            person_name = person_dir.name
            print(f"Traitement des images pour: {person_name}")
            
            # Traiter toutes les images de cette personne
            image_files = list(person_dir.glob("*.jpg")) + list(person_dir.glob("*.jpeg")) + list(person_dir.glob("*.png"))
            
            for image_file in image_files:
                print(f"  Ajout de {image_file.name}...")
                success = self.add_face_to_database(str(image_file), person_name)
                if not success:
                    print(f"    Échec pour {image_file.name}")
        
        print(f"Entraînement terminé. Base de données: {len(self.known_face_names)} visages")
    
    def save_database(self) -> None:
        """
        Sauvegarde la base de données des visages.
        """
        try:
            # Créer le répertoire si nécessaire
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
            
            database_data = {
                'encodings': self.known_face_encodings,
                'names': self.known_face_names,
                'tolerance': self.tolerance,
                'model': self.model
            }
            
            with open(self.database_path, 'wb') as f:
                pickle.dump(database_data, f)
            
            self.logger.info(f"Base de données sauvegardée: {self.database_path}")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la sauvegarde: {e}")
    
    def load_database(self) -> None:
        """
        Charge la base de données des visages.
        """
        try:
            if os.path.exists(self.database_path):
                with open(self.database_path, 'rb') as f:
                    database_data = pickle.load(f)
                
                self.known_face_encodings = database_data.get('encodings', [])
                self.known_face_names = database_data.get('names', [])
                
                # Compatibilité avec anciennes versions
                if 'tolerance' in database_data:
                    self.tolerance = database_data['tolerance']
                if 'model' in database_data:
                    self.model = database_data['model']
                
                self.logger.info(f"Base de données chargée: {len(self.known_face_names)} visages")
            else:
                self.logger.info("Aucune base de données existante, création d'une nouvelle")
                
        except Exception as e:
            self.logger.error(f"Erreur lors du chargement de la base de données: {e}")
            self.known_face_encodings = []
            self.known_face_names = []
    
    def clear_database(self) -> None:
        """
        Vide la base de données des visages.
        """
        self.known_face_encodings = []
        self.known_face_names = []
        self.recognition_stats.clear()
        self.save_database()
        self.logger.info("Base de données vidée")
    
    def list_known_faces(self) -> List[str]:
        """
        Retourne la liste des visages connus.
        
        Returns:
            List[str]: Liste des noms des personnes connues.
        """
        return list(set(self.known_face_names))  # Éliminer les doublons
    
    def get_recognition_stats(self) -> Dict[str, int]:
        """
        Retourne les statistiques de reconnaissance.
        
        Returns:
            Dict[str, int]: Statistiques par personne.
        """
        return dict(self.recognition_stats)