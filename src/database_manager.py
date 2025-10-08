#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Gestionnaire de base de données SQLite pour l'application de reconnaissance faciale.
Stockage professionnel des données de visages et statistiques.

Author: Hopper Cerly
Date: 2025-09-28
"""

import sqlite3
import numpy as np
import json
import logging
from typing import List, Dict, Tuple, Optional
from pathlib import Path
from datetime import datetime
import base64
import pickle


class DatabaseManager:
    """
    Gestionnaire de base de données SQLite pour la reconnaissance faciale.
    """
    
    def __init__(self, db_path: str = "data/face_recognition.db"):
        """
        Initialise le gestionnaire de base de données.
        
        Args:
            db_path (str): Chemin vers le fichier de base de données SQLite.
        """
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        
        # Créer le répertoire si nécessaire
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialiser la base de données
        self._init_database()
        
        self.logger.info(f"Base de données SQLite initialisée: {db_path}")
    
    def _init_database(self):
        """Initialise les tables de la base de données."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Table des personnes
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS persons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    description TEXT,
                    is_active BOOLEAN DEFAULT TRUE
                )
            ''')
            
            # Table des images de visages
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS face_images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id INTEGER NOT NULL,
                    image_path TEXT,
                    image_hash TEXT,
                    width INTEGER,
                    height INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (person_id) REFERENCES persons (id) ON DELETE CASCADE
                )
            ''')
            
            # Table des encodages de visages
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS face_encodings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id INTEGER NOT NULL,
                    image_id INTEGER,
                    encoding_type TEXT DEFAULT 'histogram_lbp',
                    encoding_data BLOB NOT NULL,
                    features_json TEXT,
                    confidence_score REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (person_id) REFERENCES persons (id) ON DELETE CASCADE,
                    FOREIGN KEY (image_id) REFERENCES face_images (id) ON DELETE SET NULL
                )
            ''')
            
            # Table des statistiques de reconnaissance
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recognition_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id INTEGER,
                    person_name TEXT,
                    detection_count INTEGER DEFAULT 1,
                    last_detected TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    confidence_avg REAL DEFAULT 0.0,
                    confidence_min REAL DEFAULT 0.0,
                    confidence_max REAL DEFAULT 0.0,
                    FOREIGN KEY (person_id) REFERENCES persons (id) ON DELETE CASCADE
                )
            ''')
            
            # Table des sessions de reconnaissance
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recognition_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    session_end TIMESTAMP,
                    total_detections INTEGER DEFAULT 0,
                    unique_persons INTEGER DEFAULT 0,
                    mode TEXT DEFAULT 'detection',
                    notes TEXT
                )
            ''')
            
            # Table des détections individuelles
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    person_id INTEGER,
                    person_name TEXT,
                    confidence REAL DEFAULT 0.0,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES recognition_sessions (id),
                    FOREIGN KEY (person_id) REFERENCES persons (id) ON DELETE SET NULL
                )
            ''')
            
            # Index pour améliorer les performances
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_persons_name ON persons (name)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_face_encodings_person ON face_encodings (person_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_recognition_stats_person ON recognition_stats (person_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_detections_timestamp ON detections (timestamp)')
            
            conn.commit()
            self.logger.info("Tables de base de données créées/vérifiées")
    
    def add_person(self, name: str, description: str = None) -> int:
        """
        Ajoute une nouvelle personne à la base de données.
        
        Args:
            name (str): Nom de la personne.
            description (str, optional): Description de la personne.
            
        Returns:
            int: ID de la personne créée.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    'INSERT INTO persons (name, description) VALUES (?, ?)',
                    (name, description)
                )
                person_id = cursor.lastrowid
                conn.commit()
                
                self.logger.info(f"Personne ajoutée: {name} (ID: {person_id})")
                return person_id
                
            except sqlite3.IntegrityError:
                # La personne existe déjà
                cursor.execute('SELECT id FROM persons WHERE name = ?', (name,))
                result = cursor.fetchone()
                if result:
                    return result[0]
                raise
    
    def get_person_by_name(self, name: str) -> Optional[Dict]:
        """
        Récupère une personne par son nom.
        
        Args:
            name (str): Nom de la personne.
            
        Returns:
            Optional[Dict]: Informations de la personne ou None.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT id, name, description, created_at, is_active FROM persons WHERE name = ? AND is_active = TRUE',
                (name,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    'id': result[0],
                    'name': result[1],
                    'description': result[2],
                    'created_at': result[3],
                    'is_active': bool(result[4])
                }
            return None
    
    def get_all_persons(self) -> List[Dict]:
        """
        Récupère toutes les personnes actives.
        
        Returns:
            List[Dict]: Liste des personnes.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT id, name, description, created_at FROM persons WHERE is_active = TRUE ORDER BY name'
            )
            results = cursor.fetchall()
            
            return [
                {
                    'id': row[0],
                    'name': row[1],
                    'description': row[2],
                    'created_at': row[3]
                }
                for row in results
            ]
    
    def add_face_encoding(self, person_id: int, features: Dict, image_path: str = None) -> int:
        """
        Ajoute un encodage de visage pour une personne.
        
        Args:
            person_id (int): ID de la personne.
            features (Dict): Caractéristiques extraites du visage.
            image_path (str, optional): Chemin vers l'image source.
            
        Returns:
            int: ID de l'encodage créé.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Ajouter l'image si fournie
            image_id = None
            if image_path:
                cursor.execute(
                    'INSERT INTO face_images (person_id, image_path, image_hash) VALUES (?, ?, ?)',
                    (person_id, image_path, str(hash(image_path)))
                )
                image_id = cursor.lastrowid
            
            # Sérialiser les caractéristiques
            encoding_data = pickle.dumps(features)
            features_json = json.dumps({
                k: v.tolist() if isinstance(v, np.ndarray) else v 
                for k, v in features.items() 
                if not isinstance(v, np.ndarray) or v.size < 1000  # Éviter les gros arrays en JSON
            })
            
            # Ajouter l'encodage
            cursor.execute(
                '''INSERT INTO face_encodings 
                   (person_id, image_id, encoding_data, features_json) 
                   VALUES (?, ?, ?, ?)''',
                (person_id, image_id, encoding_data, features_json)
            )
            
            encoding_id = cursor.lastrowid
            conn.commit()
            
            self.logger.info(f"Encodage ajouté pour person_id {person_id} (encoding_id: {encoding_id})")
            return encoding_id
    
    def get_face_encodings(self, person_id: int = None) -> List[Dict]:
        """
        Récupère les encodages de visages.
        
        Args:
            person_id (int, optional): ID de la personne. Si None, récupère tous.
            
        Returns:
            List[Dict]: Liste des encodages.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if person_id:
                cursor.execute(
                    '''SELECT e.id, e.person_id, p.name, e.encoding_data, e.features_json, e.created_at
                       FROM face_encodings e 
                       JOIN persons p ON e.person_id = p.id 
                       WHERE e.person_id = ? AND p.is_active = TRUE
                       ORDER BY e.created_at DESC''',
                    (person_id,)
                )
            else:
                cursor.execute(
                    '''SELECT e.id, e.person_id, p.name, e.encoding_data, e.features_json, e.created_at
                       FROM face_encodings e 
                       JOIN persons p ON e.person_id = p.id 
                       WHERE p.is_active = TRUE
                       ORDER BY p.name, e.created_at DESC'''
                )
            
            results = cursor.fetchall()
            encodings = []
            
            for row in results:
                try:
                    features = pickle.loads(row[3])
                    encodings.append({
                        'id': row[0],
                        'person_id': row[1],
                        'person_name': row[2],
                        'features': features,
                        'features_json': json.loads(row[4]) if row[4] else {},
                        'created_at': row[5]
                    })
                except Exception as e:
                    self.logger.error(f"Erreur de désérialisation pour encoding {row[0]}: {e}")
            
            return encodings
    
    def update_recognition_stats(self, person_name: str, confidence: float, person_id: int = None):
        """
        Met à jour les statistiques de reconnaissance.
        
        Args:
            person_name (str): Nom de la personne.
            confidence (float): Score de confiance.
            person_id (int, optional): ID de la personne.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Vérifier si des stats existent déjà
            cursor.execute(
                'SELECT id, detection_count, confidence_avg, confidence_min, confidence_max FROM recognition_stats WHERE person_name = ?',
                (person_name,)
            )
            result = cursor.fetchone()
            
            if result:
                # Mettre à jour les stats existantes
                stats_id, count, avg_conf, min_conf, max_conf = result
                new_count = count + 1
                new_avg = ((avg_conf * count) + confidence) / new_count
                new_min = min(min_conf, confidence) if min_conf > 0 else confidence
                new_max = max(max_conf, confidence)
                
                cursor.execute(
                    '''UPDATE recognition_stats 
                       SET detection_count = ?, confidence_avg = ?, confidence_min = ?, confidence_max = ?, 
                           last_detected = CURRENT_TIMESTAMP 
                       WHERE id = ?''',
                    (new_count, new_avg, new_min, new_max, stats_id)
                )
            else:
                # Créer de nouvelles stats
                cursor.execute(
                    '''INSERT INTO recognition_stats 
                       (person_id, person_name, detection_count, confidence_avg, confidence_min, confidence_max) 
                       VALUES (?, ?, 1, ?, ?, ?)''',
                    (person_id, person_name, confidence, confidence, confidence)
                )
            
            conn.commit()
    
    def get_recognition_stats(self) -> Dict[str, int]:
        """
        Récupère les statistiques de reconnaissance.
        
        Returns:
            Dict[str, int]: Statistiques par personne.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT person_name, detection_count FROM recognition_stats ORDER BY detection_count DESC'
            )
            results = cursor.fetchall()
            
            return {row[0]: row[1] for row in results}
    
    def get_detailed_stats(self) -> Dict:
        """
        Récupère des statistiques détaillées.
        
        Returns:
            Dict: Statistiques détaillées.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            stats = {}
            
            # Nombre total de personnes
            cursor.execute('SELECT COUNT(*) FROM persons WHERE is_active = TRUE')
            stats['total_persons'] = cursor.fetchone()[0]
            
            # Nombre total d'encodages
            cursor.execute('SELECT COUNT(*) FROM face_encodings')
            stats['total_encodings'] = cursor.fetchone()[0]
            
            # Nombre total de détections
            cursor.execute('SELECT COUNT(*) FROM detections')
            stats['total_detections'] = cursor.fetchone()[0]
            
            # Top 5 des personnes les plus détectées
            cursor.execute(
                'SELECT person_name, detection_count FROM recognition_stats ORDER BY detection_count DESC LIMIT 5'
            )
            stats['top_detected'] = dict(cursor.fetchall())
            
            # Détections par jour (7 derniers jours)
            cursor.execute(
                '''SELECT DATE(timestamp) as date, COUNT(*) as count 
                   FROM detections 
                   WHERE timestamp >= date('now', '-7 days') 
                   GROUP BY DATE(timestamp) 
                   ORDER BY date DESC'''
            )
            stats['detections_by_day'] = dict(cursor.fetchall())
            
            return stats
    
    def start_recognition_session(self, mode: str = 'detection') -> int:
        """
        Démarre une nouvelle session de reconnaissance.
        
        Args:
            mode (str): Mode de reconnaissance.
            
        Returns:
            int: ID de la session.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO recognition_sessions (mode) VALUES (?)',
                (mode,)
            )
            session_id = cursor.lastrowid
            conn.commit()
            
            self.logger.info(f"Session de reconnaissance démarrée: {session_id}")
            return session_id
    
    def end_recognition_session(self, session_id: int):
        """
        Termine une session de reconnaissance.
        
        Args:
            session_id (int): ID de la session.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Calculer les statistiques de la session
            cursor.execute(
                'SELECT COUNT(*), COUNT(DISTINCT person_id) FROM detections WHERE session_id = ?',
                (session_id,)
            )
            total_detections, unique_persons = cursor.fetchone()
            
            # Mettre à jour la session
            cursor.execute(
                '''UPDATE recognition_sessions 
                   SET session_end = CURRENT_TIMESTAMP, total_detections = ?, unique_persons = ? 
                   WHERE id = ?''',
                (total_detections, unique_persons, session_id)
            )
            conn.commit()
            
            self.logger.info(f"Session {session_id} terminée: {total_detections} détections, {unique_persons} personnes")
    
    def add_detection(self, session_id: int, person_name: str, confidence: float, person_id: int = None):
        """
        Ajoute une détection à la session courante.
        
        Args:
            session_id (int): ID de la session.
            person_name (str): Nom de la personne détectée.
            confidence (float): Score de confiance.
            person_id (int, optional): ID de la personne.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO detections (session_id, person_id, person_name, confidence) VALUES (?, ?, ?, ?)',
                (session_id, person_id, person_name, confidence)
            )
            conn.commit()
    
    def clear_all_data(self):
        """Vide toutes les données de reconnaissance (garde la structure)."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Vider les tables dans le bon ordre (contraintes de clés étrangères)
            cursor.execute('DELETE FROM detections')
            cursor.execute('DELETE FROM recognition_sessions')
            cursor.execute('DELETE FROM recognition_stats')
            cursor.execute('DELETE FROM face_encodings')
            cursor.execute('DELETE FROM face_images')
            cursor.execute('DELETE FROM persons')
            
            # Réinitialiser les compteurs auto-increment
            cursor.execute('DELETE FROM sqlite_sequence')
            
            conn.commit()
            
            self.logger.info("Toutes les données ont été effacées")
    
    def export_data(self, export_path: str):
        """
        Exporte les données vers un fichier JSON.
        
        Args:
            export_path (str): Chemin du fichier d'export.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            export_data = {
                'export_date': datetime.now().isoformat(),
                'persons': [],
                'statistics': self.get_detailed_stats()
            }
            
            # Exporter les personnes et leurs encodages
            cursor.execute('SELECT id, name, description, created_at FROM persons WHERE is_active = TRUE')
            persons = cursor.fetchall()
            
            for person in persons:
                person_data = {
                    'id': person[0],
                    'name': person[1],
                    'description': person[2],
                    'created_at': person[3],
                    'encodings_count': 0
                }
                
                # Compter les encodages
                cursor.execute('SELECT COUNT(*) FROM face_encodings WHERE person_id = ?', (person[0],))
                person_data['encodings_count'] = cursor.fetchone()[0]
                
                export_data['persons'].append(person_data)
            
            # Sauvegarder
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Données exportées vers {export_path}")
    
    def get_database_info(self) -> Dict:
        """
        Retourne des informations sur la base de données.
        
        Returns:
            Dict: Informations sur la base de données.
        """
        db_path = Path(self.db_path)
        
        info = {
            'database_path': str(db_path.absolute()),
            'database_size_mb': db_path.stat().st_size / (1024 * 1024) if db_path.exists() else 0,
            'database_exists': db_path.exists(),
            'last_modified': datetime.fromtimestamp(db_path.stat().st_mtime).isoformat() if db_path.exists() else None
        }
        
        if db_path.exists():
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Informations sur les tables
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
                tables = [row[0] for row in cursor.fetchall()]
                info['tables'] = tables
                
                # Nombre d'enregistrements par table
                info['records_count'] = {}
                for table in tables:
                    cursor.execute(f'SELECT COUNT(*) FROM {table}')
                    info['records_count'][table] = cursor.fetchone()[0]
        
        return info