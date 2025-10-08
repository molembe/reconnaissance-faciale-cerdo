"""
Gestionnaire de reconnaissance faciale basé sur dossier offline.

Ce module gère la reconnaissance faciale en utilisant une structure de dossiers
locale sans base de données externe. Il compare les visages détectés avec
les images stockées dans des dossiers nommés d'après les personnes.
"""

import os
import cv2
import numpy as np
import time
from pathlib import Path
import logging
from typing import List, Dict, Tuple, Optional

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FacesFolderManager:
    """
    Gestionnaire de reconnaissance faciale basé sur une structure de dossiers.
    
    Structure attendue:
    faces_database/
    ├── PersonA/
    │   ├── photo1.jpg
    │   ├── photo2.png
    │   └── photo3.jpg
    ├── PersonB/
    │   ├── image1.jpg
    │   └── image2.png
    └── PersonC/
        └── face.jpg
    """
    
    def __init__(self, database_folder="faces_database"):
        self.database_folder = Path(database_folder)
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.persons_data = {}
        self.load_time = 0.0
        self.similarity_threshold = 60.0  # Seuil de similarité pour la reconnaissance
        self.supported_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        
        # Créer le dossier de base s'il n'existe pas
        self.database_folder.mkdir(exist_ok=True)
        
        # Charger les données initiales
        self.refresh_database()
    
    def refresh_database(self):
        """Actualise la base de données en scannant tous les dossiers."""
        start_time = time.time()
        logger.info(f"🔄 Actualisation de la base de données: {self.database_folder}")
        
        self.persons_data.clear()
        
        if not self.database_folder.exists():
            logger.warning(f"❌ Le dossier {self.database_folder} n'existe pas")
            self.load_time = time.time() - start_time
            return
        
        # Scanner chaque dossier de personne
        for person_folder in self.database_folder.iterdir():
            if person_folder.is_dir():
                person_name = person_folder.name
                logger.info(f"📁 Scan du dossier: {person_name}")
                
                # Charger toutes les images de cette personne
                person_images = []
                person_encodings = []
                
                for image_file in person_folder.iterdir():
                    if image_file.is_file() and image_file.suffix.lower() in self.supported_extensions:
                        try:
                            # Charger l'image
                            image_path = str(image_file)
                            image = cv2.imread(image_path)
                            
                            if image is not None:
                                # Détecter les visages dans l'image
                                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                                faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
                                
                                if len(faces) > 0:
                                    # Utiliser le plus grand visage trouvé
                                    largest_face = max(faces, key=lambda x: x[2] * x[3])
                                    x, y, w, h = largest_face
                                    
                                    # Extraire le visage
                                    face_region = gray[y:y+h, x:x+w]
                                    
                                    # Redimensionner pour normaliser
                                    face_resized = cv2.resize(face_region, (100, 100))
                                    
                                    person_images.append(image_path)
                                    person_encodings.append(face_resized)
                                    
                                    logger.info(f"  ✅ Image chargée: {image_file.name}")
                                else:
                                    logger.warning(f"  ❌ Aucun visage détecté: {image_file.name}")
                            else:
                                logger.error(f"  ❌ Impossible de charger: {image_file.name}")
                                
                        except Exception as e:
                            logger.error(f"  ❌ Erreur avec {image_file.name}: {e}")
                
                if person_encodings:
                    self.persons_data[person_name] = {
                        'images': person_images,
                        'encodings': person_encodings,
                        'image_count': len(person_images)
                    }
                    logger.info(f"  ✅ {person_name}: {len(person_images)} images chargées")
                else:
                    logger.warning(f"  ❌ {person_name}: Aucune image valide trouvée")
        
        self.load_time = time.time() - start_time
        logger.info(f"🔄 Base chargée en {self.load_time:.2f}s - {len(self.persons_data)} personnes")
    
    def recognize_face(self, face_image, face_location=None):
        """
        Reconnaît un visage en le comparant avec la base de données de dossiers.
        
        Args:
            face_image: Image du visage à reconnaître
            face_location: Emplacement du visage (optionnel)
            
        Returns:
            tuple: (nom, confiance, similarité)
        """
        if len(self.persons_data) == 0:
            return "Inconnu", 0.0, 0.0
        
        try:
            # Préprocesser l'image d'entrée
            if len(face_image.shape) == 3:
                gray_face = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            else:
                gray_face = face_image
            
            # Redimensionner pour la comparaison
            resized_face = cv2.resize(gray_face, (100, 100))
            
            best_match_name = "Inconnu"
            best_similarity = 0.0
            best_confidence = 0.0
            
            # Comparer avec chaque personne dans la base
            for person_name, person_data in self.persons_data.items():
                person_similarities = []
                
                # Comparer avec toutes les images de cette personne
                for encoding in person_data['encodings']:
                    try:
                        # Calcul de similarité utilisant la corrélation normalisée
                        similarity = cv2.matchTemplate(
                            resized_face, 
                            encoding, 
                            cv2.TM_CCOEFF_NORMED
                        )[0][0]
                        
                        # Convertir en pourcentage
                        similarity_percent = max(0, similarity * 100)
                        person_similarities.append(similarity_percent)
                        
                    except Exception as e:
                        logger.debug(f"Erreur de comparaison avec {person_name}: {e}")
                        continue
                
                # Prendre la meilleure similarité pour cette personne
                if person_similarities:
                    max_person_similarity = max(person_similarities)
                    avg_person_similarity = sum(person_similarities) / len(person_similarities)
                    
                    # Utiliser une combinaison de max et moyenne pour la robustesse
                    combined_similarity = (max_person_similarity * 0.7 + avg_person_similarity * 0.3)
                    
                    if combined_similarity > best_similarity:
                        best_similarity = combined_similarity
                        best_match_name = person_name
                        best_confidence = combined_similarity
            
            # Appliquer le seuil de reconnaissance
            if best_similarity < self.similarity_threshold:
                return "Inconnu", 0.0, best_similarity
            
            return best_match_name, best_confidence, best_similarity
            
        except Exception as e:
            logger.error(f"Erreur lors de la reconnaissance: {e}")
            return "Inconnu", 0.0, 0.0
    
    def get_all_persons(self) -> List[str]:
        """Retourne la liste de toutes les personnes dans la base."""
        return list(self.persons_data.keys())
    
    def get_person_info(self, person_name: str) -> Dict:
        """Retourne les informations d'une personne."""
        return self.persons_data.get(person_name, {})
    
    def get_statistics(self) -> Dict:
        """Retourne les statistiques de la base de données."""
        total_images = sum(data['image_count'] for data in self.persons_data.values())
        
        return {
            'persons_count': len(self.persons_data),
            'total_images': total_images,
            'load_time': self.load_time,
            'database_path': str(self.database_folder),
            'similarity_threshold': self.similarity_threshold
        }
    
    def set_similarity_threshold(self, threshold: float):
        """Définit le seuil de similarité (0-100)."""
        self.similarity_threshold = max(0.0, min(100.0, threshold))
        logger.info(f"🎚️ Seuil de similarité défini à {self.similarity_threshold}%")
    
    def add_person_folder(self, person_name: str) -> bool:
        """Crée un dossier pour une nouvelle personne."""
        try:
            person_folder = self.database_folder / person_name
            person_folder.mkdir(exist_ok=True)
            logger.info(f"📁 Dossier créé pour: {person_name}")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur création dossier {person_name}: {e}")
            return False
    
    def get_person_images_paths(self, person_name: str) -> List[str]:
        """Retourne les chemins des images d'une personne."""
        person_data = self.persons_data.get(person_name, {})
        return person_data.get('images', [])
    
    def remove_person(self, person_name: str) -> bool:
        """Supprime une personne de la base (fichiers et dossier)."""
        try:
            import shutil
            person_folder = self.database_folder / person_name
            
            if person_folder.exists():
                shutil.rmtree(person_folder)
                if person_name in self.persons_data:
                    del self.persons_data[person_name]
                logger.info(f"🗑️ Personne supprimée: {person_name}")
                return True
            else:
                logger.warning(f"❌ Dossier non trouvé: {person_name}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Erreur suppression {person_name}: {e}")
            return False
    
    def validate_database_structure(self) -> Dict:
        """Valide la structure de la base de données."""
        validation_result = {
            'valid': True,
            'issues': [],
            'recommendations': []
        }
        
        if not self.database_folder.exists():
            validation_result['valid'] = False
            validation_result['issues'].append(f"Le dossier principal {self.database_folder} n'existe pas")
            return validation_result
        
        # Vérifier chaque dossier de personne
        for person_folder in self.database_folder.iterdir():
            if person_folder.is_dir():
                person_name = person_folder.name
                
                # Compter les images valides
                valid_images = 0
                total_files = 0
                
                for file_path in person_folder.iterdir():
                    if file_path.is_file():
                        total_files += 1
                        if file_path.suffix.lower() in self.supported_extensions:
                            valid_images += 1
                
                if valid_images == 0:
                    validation_result['issues'].append(
                        f"Aucune image valide trouvée pour {person_name}"
                    )
                elif valid_images == 1:
                    validation_result['recommendations'].append(
                        f"Une seule image pour {person_name}, ajoutez-en plus pour améliorer la précision"
                    )
                
                if total_files > valid_images:
                    validation_result['recommendations'].append(
                        f"{total_files - valid_images} fichiers non-image dans le dossier {person_name}"
                    )
        
        if len(self.persons_data) == 0:
            validation_result['valid'] = False
            validation_result['issues'].append("Aucune personne valide trouvée dans la base de données")
        
        return validation_result


def create_example_structure(base_folder="faces_database"):
    """Crée un exemple de structure de dossiers pour les tests."""
    base_path = Path(base_folder)
    base_path.mkdir(exist_ok=True)
    
    example_persons = ["John_Doe", "Jane_Smith", "Bob_Johnson"]
    
    for person in example_persons:
        person_folder = base_path / person
        person_folder.mkdir(exist_ok=True)
        
        # Créer un fichier README d'exemple
        readme_path = person_folder / "README.txt"
        with open(readme_path, 'w') as f:
            f.write(f"Dossier pour {person}\n")
            f.write("Placez ici les photos de cette personne.\n")
            f.write("Formats supportés: .jpg, .jpeg, .png, .bmp, .tiff\n")
    
    print(f"📁 Structure d'exemple créée dans {base_folder}")
    print("Ajoutez des photos dans chaque dossier de personne.")


if __name__ == "__main__":
    # Test du gestionnaire
    print("🧪 Test du gestionnaire de dossier offline")
    
    # Créer la structure d'exemple
    create_example_structure()
    
    # Initialiser le gestionnaire
    manager = FacesFolderManager()
    
    # Afficher les statistiques
    stats = manager.get_statistics()
    print(f"\n📊 Statistiques:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Valider la structure
    validation = manager.validate_database_structure()
    print(f"\n✅ Validation: {'Valide' if validation['valid'] else 'Invalide'}")
    
    if validation['issues']:
        print("❌ Problèmes:")
        for issue in validation['issues']:
            print(f"  - {issue}")
    
    if validation['recommendations']:
        print("💡 Recommandations:")
        for rec in validation['recommendations']:
            print(f"  - {rec}")