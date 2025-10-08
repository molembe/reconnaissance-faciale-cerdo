#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Système d'alerte pour la reconnaissance faciale.
Gère les alertes sonores et la sauvegarde automatique des visages inconnus.

Author: Hopper Cerly
Date: 2025-09-28
"""

import pygame
import threading
import time
import cv2
import numpy as np
import os
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Callable
import json


class AlertSystem:
    """
    Système d'alerte pour la reconnaissance faciale.
    """
    
    def __init__(self, alerts_dir: str = "data/alerts", sounds_dir: str = "sounds"):
        """
        Initialise le système d'alerte.
        
        Args:
            alerts_dir (str): Répertoire pour sauvegarder les alertes.
            sounds_dir (str): Répertoire contenant les fichiers audio.
        """
        self.alerts_dir = Path(alerts_dir)
        self.sounds_dir = Path(sounds_dir)
        self.logger = logging.getLogger(__name__)
        
        # Créer les répertoires
        self.alerts_dir.mkdir(parents=True, exist_ok=True)
        self.sounds_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialiser pygame pour les sons
        try:
            pygame.mixer.init()
            self.sound_enabled = True
            self.logger.info("Système audio initialisé")
        except Exception as e:
            self.logger.warning(f"Impossible d'initialiser l'audio: {e}")
            self.sound_enabled = False
        
        # Cache des sons
        self.sounds_cache = {}
        
        # Statistiques des alertes
        self.alert_stats = {
            'unknown_faces': 0,
            'known_faces': 0,
            'last_unknown': None,
            'last_known': None,
            'session_start': datetime.now()
        }
        
        # Callbacks personnalisés
        self.callbacks = {
            'unknown_detected': [],
            'known_detected': []
        }
        
        # Configuration
        self.config = {
            'save_unknown_faces': True,
            'play_sounds': True,
            'min_time_between_alerts': 2.0,  # secondes
            'image_quality': 90,  # qualité JPEG
            'max_saved_per_hour': 50,  # limite de sauvegarde
            'cleanup_after_days': 7  # nettoyage automatique
        }
        
        # Dernières alertes pour éviter le spam
        self.last_alerts = {
            'unknown': 0,
            'known': 0
        }
        
        # Créer les sons par défaut si nécessaire
        self._create_default_sounds()
        
        self.logger.info(f"Système d'alerte initialisé - Dir: {self.alerts_dir}")
    
    def _create_default_sounds(self):
        """Crée des sons par défaut si aucun fichier n'existe."""
        # Générer des sons de base avec pygame si nécessaire
        unknown_sound_path = self.sounds_dir / "unknown_face.wav"
        known_sound_path = self.sounds_dir / "known_face.wav"
        
        if not unknown_sound_path.exists() or not known_sound_path.exists():
            try:
                self._generate_beep_sounds()
            except Exception as e:
                self.logger.warning(f"Impossible de générer les sons par défaut: {e}")
    
    def _generate_beep_sounds(self):
        """Génère des sons de base."""
        try:
            import numpy as np
            
            # Paramètres audio
            sample_rate = 22050
            duration = 0.5
            
            # Son pour visage inconnu (plus grave et plus long)
            unknown_freq = 200  # Hz
            unknown_duration = 0.8
            t = np.linspace(0, unknown_duration, int(sample_rate * unknown_duration))
            unknown_wave = np.sin(2 * np.pi * unknown_freq * t) * 0.3
            
            # Son pour visage connu (plus aigu et plus court)
            known_freq = 600  # Hz
            known_duration = 0.3
            t2 = np.linspace(0, known_duration, int(sample_rate * known_duration))
            known_wave = np.sin(2 * np.pi * known_freq * t2) * 0.2
            
            # Sauvegarder les sons (méthode simple)
            # Note: Pour une vraie implémentation, on utiliserait scipy.io.wavfile
            # Ici on va juste créer des marqueurs de fichiers
            (self.sounds_dir / "unknown_face_generated.txt").touch()
            (self.sounds_dir / "known_face_generated.txt").touch()
            
            self.logger.info("Sons par défaut générés")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la génération des sons: {e}")
    
    def add_callback(self, event_type: str, callback: Callable):
        """
        Ajoute un callback pour les événements.
        
        Args:
            event_type (str): Type d'événement ('unknown_detected', 'known_detected').
            callback (Callable): Fonction à appeler.
        """
        if event_type in self.callbacks:
            self.callbacks[event_type].append(callback)
    
    def play_sound(self, sound_type: str):
        """
        Joue un son d'alerte.
        
        Args:
            sound_type (str): Type de son ('unknown', 'known', ou 'target').
        """
        if not self.sound_enabled or not self.config['play_sounds']:
            return
        
        try:
            # Utiliser des fréquences différentes selon le type
            if sound_type == 'unknown':
                # Son d'alerte pour visage inconnu (plus fort et plus long)
                self._play_beep(frequency=300, duration=0.8, volume=0.5)
            elif sound_type == 'known':
                # Son de confirmation pour visage connu (plus doux)
                self._play_beep(frequency=800, duration=0.3, volume=0.3)
            elif sound_type == 'target':
                # Son spécial pour la cible traquée (séquence de bips)
                self._play_target_sequence()
                
        except Exception as e:
            self.logger.error(f"Erreur lors de la lecture du son {sound_type}: {e}")
    
    def play_target_detection_sound(self):
        """
        Joue un son spécial pour la détection de la cible traquée.
        """
        self.play_sound('target')
    
    def _play_target_sequence(self):
        """
        Joue une séquence sonore spéciale pour la détection de cible.
        Trois bips rapides et aigus.
        """
        def play_sequence():
            try:
                for i in range(3):
                    # Bips rapides et aigus
                    sample_rate = 22050
                    duration = 0.15
                    frequency = 1000 + (i * 200)  # Fréquence croissante
                    frames = int(duration * sample_rate)
                    arr = np.sin(2 * np.pi * frequency * np.linspace(0, duration, frames))
                    arr = (arr * 0.4 * 32767).astype(np.int16)
                    arr = np.repeat(arr.reshape(frames, 1), 2, axis=1)
                    
                    sound = pygame.sndarray.make_sound(arr)
                    sound.play()
                    time.sleep(0.2)  # Pause entre les bips
                    
            except Exception as e:
                self.logger.error(f"Erreur lors de la séquence cible: {e}")
        
        threading.Thread(target=play_sequence, daemon=True).start()
    
    def _play_beep(self, frequency: int, duration: float, volume: float = 0.5):
        """
        Génère et joue un bip sonore.
        
        Args:
            frequency (int): Fréquence en Hz.
            duration (float): Durée en secondes.
            volume (float): Volume (0.0 à 1.0).
        """
        def play_in_thread():
            try:
                # Générer le son avec pygame
                sample_rate = 22050
                frames = int(duration * sample_rate)
                arr = np.sin(2 * np.pi * frequency * np.linspace(0, duration, frames))
                arr = (arr * volume * 32767).astype(np.int16)
                arr = np.repeat(arr.reshape(frames, 1), 2, axis=1)  # Stéréo
                
                sound = pygame.sndarray.make_sound(arr)
                sound.play()
                time.sleep(duration + 0.1)  # Attendre la fin du son
                
            except Exception as e:
                self.logger.error(f"Erreur lors de la génération du bip: {e}")
        
        # Jouer le son dans un thread séparé pour ne pas bloquer
        threading.Thread(target=play_in_thread, daemon=True).start()
    
    def save_unknown_face(self, face_image: np.ndarray, full_frame: np.ndarray, 
                         confidence: float = 0.0, additional_info: Dict = None) -> str:
        """
        Sauvegarde un visage inconnu avec les métadonnées.
        
        Args:
            face_image (np.ndarray): Image du visage détecté.
            full_frame (np.ndarray): Frame complète pour le contexte.
            confidence (float): Score de confiance.
            additional_info (Dict): Informations supplémentaires.
            
        Returns:
            str: Chemin du fichier sauvegardé.
        """
        if not self.config['save_unknown_faces']:
            return None
        
        try:
            # Créer un nom de fichier unique avec timestamp
            timestamp = datetime.now()
            filename_base = f"unknown_{timestamp.strftime('%Y%m%d_%H%M%S_%f')[:-3]}"
            
            # Créer le répertoire pour ce jour
            day_dir = self.alerts_dir / "unknown_faces" / timestamp.strftime('%Y-%m-%d')
            day_dir.mkdir(parents=True, exist_ok=True)
            
            # Sauvegarder l'image du visage
            face_path = day_dir / f"{filename_base}_face.jpg"
            cv2.imwrite(str(face_path), face_image, [cv2.IMWRITE_JPEG_QUALITY, self.config['image_quality']])
            
            # Sauvegarder la frame complète pour le contexte
            frame_path = day_dir / f"{filename_base}_context.jpg"
            cv2.imwrite(str(frame_path), full_frame, [cv2.IMWRITE_JPEG_QUALITY, 70])  # Qualité moindre pour le contexte
            
            # Créer les métadonnées (convertir les types NumPy en types Python)
            metadata = {
                'timestamp': timestamp.isoformat(),
                'confidence': float(confidence),
                'face_image': str(face_path),
                'context_image': str(frame_path),
                'face_size': [int(x) for x in face_image.shape[:2]],
                'frame_size': [int(x) for x in full_frame.shape[:2]],
                'additional_info': self._convert_to_json_serializable(additional_info or {})
            }
            
            # Sauvegarder les métadonnées
            metadata_path = day_dir / f"{filename_base}_metadata.json"
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Visage inconnu sauvegardé: {face_path}")
            return str(face_path)
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la sauvegarde du visage inconnu: {e}")
            return None
    
    def on_unknown_face_detected(self, face_image: np.ndarray, full_frame: np.ndarray, 
                               confidence: float = 0.0, location: tuple = None):
        """
        Gestionnaire pour la détection d'un visage inconnu.
        
        Args:
            face_image (np.ndarray): Image du visage.
            full_frame (np.ndarray): Frame complète.
            confidence (float): Score de confiance.
            location (tuple): Position du visage (x, y, w, h).
        """
        current_time = time.time()
        
        # Éviter le spam d'alertes
        if current_time - self.last_alerts['unknown'] < self.config['min_time_between_alerts']:
            return
        
        self.last_alerts['unknown'] = current_time
        self.alert_stats['unknown_faces'] += 1
        self.alert_stats['last_unknown'] = datetime.now()
        
        # Sauvegarder l'image
        additional_info = {
            'location': location,
            'alert_type': 'unknown_face',
            'session_id': id(self)  # Simple session ID
        }
        
        saved_path = self.save_unknown_face(face_image, full_frame, confidence, additional_info)
        
        # Jouer le son d'alerte
        self.play_sound('unknown')
        
        # Exécuter les callbacks
        for callback in self.callbacks['unknown_detected']:
            try:
                callback(face_image, full_frame, confidence, saved_path)
            except Exception as e:
                self.logger.error(f"Erreur dans callback unknown_detected: {e}")
        
        self.logger.warning(f"🚨 VISAGE INCONNU DÉTECTÉ - Confiance: {confidence:.2f} - Sauvé: {saved_path}")
    
    def on_known_face_detected(self, person_name: str, confidence: float, 
                             face_image: np.ndarray = None, location: tuple = None):
        """
        Gestionnaire pour la détection d'un visage connu.
        
        Args:
            person_name (str): Nom de la personne.
            confidence (float): Score de confiance.
            face_image (np.ndarray): Image du visage.
            location (tuple): Position du visage.
        """
        current_time = time.time()
        
        # Éviter le spam d'alertes
        if current_time - self.last_alerts['known'] < self.config['min_time_between_alerts']:
            return
        
        self.last_alerts['known'] = current_time
        self.alert_stats['known_faces'] += 1
        self.alert_stats['last_known'] = datetime.now()
        
        # Jouer le son de confirmation
        self.play_sound('known')
        
        # Log de la détection
        log_data = {
            'timestamp': datetime.now().isoformat(),
            'person_name': person_name,
            'confidence': confidence,
            'location': location
        }
        
        # Sauvegarder dans le log des visages connus
        self._log_known_detection(log_data)
        
        # Exécuter les callbacks
        for callback in self.callbacks['known_detected']:
            try:
                callback(person_name, confidence, face_image)
            except Exception as e:
                self.logger.error(f"Erreur dans callback known_detected: {e}")
        
        self.logger.info(f"✅ Visage connu détecté: {person_name} (confiance: {confidence:.2f})")
    
    def _log_known_detection(self, log_data: Dict):
        """
        Enregistre les détections de visages connus dans un fichier log.
        
        Args:
            log_data (Dict): Données de la détection.
        """
        try:
            # Créer le répertoire de logs
            log_dir = self.alerts_dir / "known_detections"
            log_dir.mkdir(exist_ok=True)
            
            # Fichier de log quotidien
            today = datetime.now().strftime('%Y-%m-%d')
            log_file = log_dir / f"detections_{today}.jsonl"
            
            # Ajouter l'entrée au fichier log (JSON Lines format)
            with open(log_file, 'a', encoding='utf-8') as f:
                json.dump(log_data, f, ensure_ascii=False)
                f.write('\n')
                
        except Exception as e:
            self.logger.error(f"Erreur lors de l'écriture du log: {e}")
    
    def get_stats(self) -> Dict:
        """
        Retourne les statistiques des alertes.
        
        Returns:
            Dict: Statistiques complètes.
        """
        stats = self.alert_stats.copy()
        
        # Ajouter des statistiques calculées
        session_duration = datetime.now() - stats['session_start']
        stats['session_duration_minutes'] = session_duration.total_seconds() / 60
        
        # Compter les fichiers sauvegardés
        unknown_dir = self.alerts_dir / "unknown_faces"
        if unknown_dir.exists():
            total_saved = sum(1 for _ in unknown_dir.rglob("*_face.jpg"))
            stats['total_saved_unknown'] = total_saved
        else:
            stats['total_saved_unknown'] = 0
        
        # Taux de détection
        total_detections = stats['unknown_faces'] + stats['known_faces']
        if total_detections > 0:
            stats['unknown_ratio'] = stats['unknown_faces'] / total_detections
            stats['known_ratio'] = stats['known_faces'] / total_detections
        else:
            stats['unknown_ratio'] = 0
            stats['known_ratio'] = 0
        
        return stats
    
    def cleanup_old_alerts(self, days: int = None):
        """
        Nettoie les anciens fichiers d'alerte.
        
        Args:
            days (int): Nombre de jours à conserver (utilise config par défaut si None).
        """
        if days is None:
            days = self.config['cleanup_after_days']
        
        cutoff_date = datetime.now() - datetime.timedelta(days=days)
        deleted_count = 0
        
        try:
            for item in self.alerts_dir.rglob("*"):
                if item.is_file():
                    # Vérifier la date de modification
                    file_date = datetime.fromtimestamp(item.stat().st_mtime)
                    if file_date < cutoff_date:
                        item.unlink()
                        deleted_count += 1
            
            # Supprimer les répertoires vides
            for item in self.alerts_dir.rglob("*"):
                if item.is_dir() and not any(item.iterdir()):
                    item.rmdir()
            
            self.logger.info(f"Nettoyage terminé: {deleted_count} fichiers supprimés (plus de {days} jours)")
            
        except Exception as e:
            self.logger.error(f"Erreur lors du nettoyage: {e}")
    
    def export_alerts_summary(self, output_file: str):
        """
        Exporte un résumé des alertes au format JSON.
        
        Args:
            output_file (str): Fichier de sortie.
        """
        try:
            summary = {
                'export_date': datetime.now().isoformat(),
                'statistics': self.get_stats(),
                'configuration': self.config.copy(),
                'recent_unknown_faces': [],
                'recent_known_detections': []
            }
            
            # Lister les récents visages inconnus
            unknown_dir = self.alerts_dir / "unknown_faces"
            if unknown_dir.exists():
                metadata_files = list(unknown_dir.rglob("*_metadata.json"))[-10:]  # 10 derniers
                for metadata_file in metadata_files:
                    try:
                        with open(metadata_file, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                            summary['recent_unknown_faces'].append(metadata)
                    except Exception:
                        continue
            
            # Sauvegarder le résumé
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Résumé des alertes exporté vers {output_file}")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'export du résumé: {e}")
    
    def configure(self, **kwargs):
        """
        Configure le système d'alerte.
        
        Args:
            **kwargs: Paramètres de configuration.
        """
        for key, value in kwargs.items():
            if key in self.config:
                self.config[key] = value
                self.logger.info(f"Configuration mise à jour: {key} = {value}")
            else:
                self.logger.warning(f"Paramètre de configuration inconnu: {key}")


    def _convert_to_json_serializable(self, obj):
        """Convertit les objets non-sérialisables JSON en types de base."""
        if isinstance(obj, dict):
            return {key: self._convert_to_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [self._convert_to_json_serializable(item) for item in obj]
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        else:
            return obj


def create_alert_system() -> AlertSystem:
    """Factory function pour créer un système d'alerte."""
    return AlertSystem()
