#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Gestionnaire de configuration professionnel pour l'application de reconnaissance faciale.
Gère les profils utilisateur, sauvegarde/chargement de configurations.

Author: Hopper Cerly
Date: 2025-10-08
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict, field
from datetime import datetime
import logging


@dataclass
class GeneralConfig:
    """Configuration générale de l'application."""
    theme: str = "dark"
    language: str = "fr"
    auto_save: bool = True
    check_updates: bool = True
    log_level: str = "INFO"
    max_log_files: int = 10
    startup_mode: str = "detection"  # detection, recognition, emotions, folder
    

@dataclass
class CameraConfig:
    """Configuration de la caméra."""
    camera_index: int = 0
    resolution_width: int = 640
    resolution_height: int = 480
    fps_target: int = 30
    auto_exposure: bool = True
    brightness: float = 0.5
    contrast: float = 0.5
    saturation: float = 0.5
    flip_horizontal: bool = False
    flip_vertical: bool = False
    

@dataclass
class RecognitionConfig:
    """Configuration de la reconnaissance faciale."""
    recognition_model: str = "opencv"  # opencv, face_recognition, mediapipe
    confidence_threshold: float = 0.6
    min_face_size: int = 30
    max_faces_per_frame: int = 10
    recognition_method: str = "SIFT"  # SIFT, ORB, LBPH
    lbph_radius: int = 1
    lbph_neighbors: int = 8
    lbph_grid_x: int = 8
    lbph_grid_y: int = 8
    enable_face_alignment: bool = True
    enable_preprocessing: bool = True
    

@dataclass
class AlertConfig:
    """Configuration des alertes."""
    enable_sound_alerts: bool = True
    sound_volume: float = 0.7
    unknown_face_alert: bool = True
    known_face_alert: bool = False
    target_detection_alert: bool = True
    save_unknown_faces: bool = True
    alert_cooldown_seconds: float = 2.0
    max_alerts_per_minute: int = 30
    notification_system: bool = True
    notification_duration: int = 5
    

@dataclass
class EmotionConfig:
    """Configuration de l'analyse d'émotions."""
    enable_emotions: bool = False
    emotion_model: str = "opencv"  # opencv, mediapipe, custom
    emotion_confidence: float = 0.5
    emotions_to_detect: List[str] = field(default_factory=lambda: [
        "neutral", "happy", "sad", "angry", "fear", "surprise", "disgust"
    ])
    show_emotion_confidence: bool = True
    emotion_smoothing: bool = True
    smoothing_factor: float = 0.3
    

@dataclass
class UIConfig:
    """Configuration de l'interface utilisateur."""
    window_width: int = 1200
    window_height: int = 800
    always_on_top: bool = False
    remember_window_position: bool = True
    window_x: int = 100
    window_y: int = 100
    show_fps: bool = True
    show_detection_stats: bool = True
    auto_hide_controls: bool = False
    control_panel_width: int = 200
    info_panel_width: int = 250
    

@dataclass
class BackupConfig:
    """Configuration des sauvegardes."""
    enable_auto_backup: bool = True
    backup_interval_hours: int = 24
    max_backups: int = 30
    backup_location: str = "backups"
    compress_backups: bool = True
    backup_on_exit: bool = True
    include_images_in_backup: bool = True
    backup_notifications: bool = True
    

@dataclass
class PerformanceConfig:
    """Configuration des performances."""
    enable_gpu_acceleration: bool = False
    max_cpu_cores: int = 4
    processing_queue_size: int = 10
    frame_skip_factor: int = 1
    memory_limit_mb: int = 1024
    enable_frame_caching: bool = True
    cache_size: int = 100
    enable_multithreading: bool = True
    

@dataclass
class SecurityConfig:
    """Configuration de sécurité."""
    encrypt_face_data: bool = False
    password_protect_config: bool = False
    audit_logs: bool = True
    secure_mode: bool = False
    data_retention_days: int = 90
    anonymize_logs: bool = True
    require_auth_for_changes: bool = False
    

@dataclass
class AppConfig:
    """Configuration complète de l'application."""
    general: GeneralConfig = field(default_factory=GeneralConfig)
    camera: CameraConfig = field(default_factory=CameraConfig)
    recognition: RecognitionConfig = field(default_factory=RecognitionConfig)
    alerts: AlertConfig = field(default_factory=AlertConfig)
    emotions: EmotionConfig = field(default_factory=EmotionConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    backup: BackupConfig = field(default_factory=BackupConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    
    # Métadonnées
    version: str = "2.0.0"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_at: str = field(default_factory=lambda: datetime.now().isoformat())
    profile_name: str = "default"


class ConfigManager:
    """Gestionnaire de configuration avec support des profils utilisateur."""
    
    def __init__(self, config_dir: str = "config"):
        """
        Initialise le gestionnaire de configuration.
        
        Args:
            config_dir: Répertoire de configuration
        """
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_profile = "default"
        self.config: AppConfig = AppConfig()
        self.logger = logging.getLogger(__name__)
        
        # Fichiers de configuration
        self.profiles_file = self.config_dir / "profiles.json"
        self.current_config_file = self.config_dir / f"config_{self.current_profile}.yaml"
        
        # Charger les profils existants
        self.profiles = self._load_profiles()
        
        # Charger la configuration par défaut
        self.load_config()
        
    def _load_profiles(self) -> Dict[str, Dict]:
        """Charge la liste des profils disponibles."""
        if self.profiles_file.exists():
            try:
                with open(self.profiles_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Erreur chargement profils: {e}")
        
        # Profil par défaut
        return {
            "default": {
                "name": "Profil par défaut",
                "description": "Configuration standard",
                "created_at": datetime.now().isoformat(),
                "last_used": datetime.now().isoformat()
            }
        }
    
    def _save_profiles(self):
        """Sauvegarde la liste des profils."""
        try:
            with open(self.profiles_file, 'w', encoding='utf-8') as f:
                json.dump(self.profiles, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Erreur sauvegarde profils: {e}")
    
    def get_available_profiles(self) -> List[str]:
        """Retourne la liste des profils disponibles."""
        return list(self.profiles.keys())
    
    def create_profile(self, profile_name: str, description: str = "", 
                      copy_from: Optional[str] = None) -> bool:
        """
        Crée un nouveau profil.
        
        Args:
            profile_name: Nom du profil
            description: Description du profil
            copy_from: Profil à copier (optionnel)
            
        Returns:
            bool: True si créé avec succès
        """
        if profile_name in self.profiles:
            self.logger.warning(f"Profil '{profile_name}' existe déjà")
            return False
        
        try:
            # Ajouter le profil à la liste
            self.profiles[profile_name] = {
                "name": profile_name,
                "description": description,
                "created_at": datetime.now().isoformat(),
                "last_used": datetime.now().isoformat()
            }
            
            # Créer le fichier de configuration
            if copy_from and copy_from in self.profiles:
                # Copier depuis un profil existant
                source_file = self.config_dir / f"config_{copy_from}.yaml"
                if source_file.exists():
                    import shutil
                    target_file = self.config_dir / f"config_{profile_name}.yaml"
                    shutil.copy2(source_file, target_file)
                else:
                    # Créer avec la configuration par défaut
                    self._save_config_for_profile(profile_name, AppConfig())
            else:
                # Créer avec la configuration par défaut
                self._save_config_for_profile(profile_name, AppConfig())
            
            self._save_profiles()
            self.logger.info(f"Profil '{profile_name}' créé")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur création profil '{profile_name}': {e}")
            return False
    
    def delete_profile(self, profile_name: str) -> bool:
        """
        Supprime un profil.
        
        Args:
            profile_name: Nom du profil à supprimer
            
        Returns:
            bool: True si supprimé avec succès
        """
        if profile_name == "default":
            self.logger.warning("Impossible de supprimer le profil par défaut")
            return False
        
        if profile_name not in self.profiles:
            self.logger.warning(f"Profil '{profile_name}' n'existe pas")
            return False
        
        try:
            # Supprimer le fichier de configuration
            config_file = self.config_dir / f"config_{profile_name}.yaml"
            if config_file.exists():
                config_file.unlink()
            
            # Retirer de la liste des profils
            del self.profiles[profile_name]
            self._save_profiles()
            
            # Si c'était le profil actuel, basculer vers default
            if self.current_profile == profile_name:
                self.switch_profile("default")
            
            self.logger.info(f"Profil '{profile_name}' supprimé")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur suppression profil '{profile_name}': {e}")
            return False
    
    def switch_profile(self, profile_name: str) -> bool:
        """
        Bascule vers un autre profil.
        
        Args:
            profile_name: Nom du profil à activer
            
        Returns:
            bool: True si basculé avec succès
        """
        if profile_name not in self.profiles:
            self.logger.warning(f"Profil '{profile_name}' n'existe pas")
            return False
        
        try:
            # Sauvegarder la configuration actuelle
            self.save_config()
            
            # Changer de profil
            self.current_profile = profile_name
            self.current_config_file = self.config_dir / f"config_{profile_name}.yaml"
            
            # Charger la nouvelle configuration
            self.load_config()
            
            # Mettre à jour la date de dernière utilisation
            self.profiles[profile_name]["last_used"] = datetime.now().isoformat()
            self._save_profiles()
            
            self.logger.info(f"Basculé vers le profil '{profile_name}'")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur basculement vers '{profile_name}': {e}")
            return False
    
    def load_config(self, profile_name: Optional[str] = None) -> bool:
        """
        Charge la configuration depuis le fichier.
        
        Args:
            profile_name: Profil spécifique à charger (optionnel)
            
        Returns:
            bool: True si chargé avec succès
        """
        if profile_name:
            config_file = self.config_dir / f"config_{profile_name}.yaml"
        else:
            config_file = self.current_config_file
        
        try:
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = yaml.safe_load(f)
                
                # Convertir le dict en AppConfig
                self.config = self._dict_to_config(config_data)
                self.config.modified_at = datetime.now().isoformat()
                
                self.logger.info(f"Configuration chargée: {config_file}")
                return True
            else:
                # Créer avec la configuration par défaut
                self.config = AppConfig()
                self.save_config()
                self.logger.info("Configuration par défaut créée")
                return True
                
        except Exception as e:
            self.logger.error(f"Erreur chargement configuration: {e}")
            self.config = AppConfig()  # Fallback
            return False
    
    def save_config(self, profile_name: Optional[str] = None) -> bool:
        """
        Sauvegarde la configuration dans le fichier.
        
        Args:
            profile_name: Profil spécifique à sauvegarder (optionnel)
            
        Returns:
            bool: True si sauvegardé avec succès
        """
        if profile_name:
            return self._save_config_for_profile(profile_name, self.config)
        else:
            return self._save_config_for_profile(self.current_profile, self.config)
    
    def _save_config_for_profile(self, profile_name: str, config: AppConfig) -> bool:
        """Sauvegarde une configuration pour un profil spécifique."""
        try:
            config_file = self.config_dir / f"config_{profile_name}.yaml"
            
            # Mettre à jour les métadonnées
            config.modified_at = datetime.now().isoformat()
            config.profile_name = profile_name
            
            # Convertir en dict et sauvegarder
            config_dict = asdict(config)
            
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, 
                         allow_unicode=True, indent=2)
            
            self.logger.info(f"Configuration sauvegardée: {config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur sauvegarde configuration: {e}")
            return False
    
    def _dict_to_config(self, config_dict: Dict) -> AppConfig:
        """Convertit un dictionnaire en AppConfig."""
        try:
            # Créer les sous-configurations
            general = GeneralConfig(**config_dict.get('general', {}))
            camera = CameraConfig(**config_dict.get('camera', {}))
            recognition = RecognitionConfig(**config_dict.get('recognition', {}))
            alerts = AlertConfig(**config_dict.get('alerts', {}))
            emotions = EmotionConfig(**config_dict.get('emotions', {}))
            ui = UIConfig(**config_dict.get('ui', {}))
            backup = BackupConfig(**config_dict.get('backup', {}))
            performance = PerformanceConfig(**config_dict.get('performance', {}))
            security = SecurityConfig(**config_dict.get('security', {}))
            
            # Créer la configuration principale
            return AppConfig(
                general=general,
                camera=camera,
                recognition=recognition,
                alerts=alerts,
                emotions=emotions,
                ui=ui,
                backup=backup,
                performance=performance,
                security=security,
                version=config_dict.get('version', '2.0.0'),
                created_at=config_dict.get('created_at', datetime.now().isoformat()),
                modified_at=config_dict.get('modified_at', datetime.now().isoformat()),
                profile_name=config_dict.get('profile_name', 'default')
            )
            
        except Exception as e:
            self.logger.error(f"Erreur conversion config: {e}")
            return AppConfig()  # Fallback vers défaut
    
    def reset_to_defaults(self, section: Optional[str] = None) -> bool:
        """
        Remet à zéro une section ou toute la configuration.
        
        Args:
            section: Section à remettre à zéro (optionnel, toute la config si None)
            
        Returns:
            bool: True si remis à zéro avec succès
        """
        try:
            if section is None:
                # Tout remettre à zéro
                self.config = AppConfig()
            else:
                # Remettre une section à zéro
                if section == "general":
                    self.config.general = GeneralConfig()
                elif section == "camera":
                    self.config.camera = CameraConfig()
                elif section == "recognition":
                    self.config.recognition = RecognitionConfig()
                elif section == "alerts":
                    self.config.alerts = AlertConfig()
                elif section == "emotions":
                    self.config.emotions = EmotionConfig()
                elif section == "ui":
                    self.config.ui = UIConfig()
                elif section == "backup":
                    self.config.backup = BackupConfig()
                elif section == "performance":
                    self.config.performance = PerformanceConfig()
                elif section == "security":
                    self.config.security = SecurityConfig()
                else:
                    self.logger.warning(f"Section inconnue: {section}")
                    return False
            
            self.save_config()
            self.logger.info(f"Configuration remise à zéro: {section or 'complète'}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur reset configuration: {e}")
            return False
    
    def export_config(self, export_path: str, include_sensitive: bool = False) -> bool:
        """
        Exporte la configuration vers un fichier.
        
        Args:
            export_path: Chemin d'export
            include_sensitive: Inclure les données sensibles
            
        Returns:
            bool: True si exporté avec succès
        """
        try:
            config_dict = asdict(self.config)
            
            if not include_sensitive:
                # Retirer les données sensibles
                if 'security' in config_dict:
                    config_dict['security']['password_protect_config'] = False
                    # Autres champs sensibles peuvent être masqués ici
            
            # Ajouter des métadonnées d'export
            config_dict['_export_info'] = {
                'exported_at': datetime.now().isoformat(),
                'exported_from_profile': self.current_profile,
                'app_version': self.config.version,
                'include_sensitive': include_sensitive
            }
            
            with open(export_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, 
                         allow_unicode=True, indent=2)
            
            self.logger.info(f"Configuration exportée: {export_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur export configuration: {e}")
            return False
    
    def import_config(self, import_path: str, create_backup: bool = True) -> bool:
        """
        Importe une configuration depuis un fichier.
        
        Args:
            import_path: Chemin du fichier à importer
            create_backup: Créer une sauvegarde avant import
            
        Returns:
            bool: True si importé avec succès
        """
        try:
            if create_backup:
                backup_name = f"backup_before_import_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                backup_path = self.config_dir / f"{backup_name}.yaml"
                self.export_config(str(backup_path))
            
            with open(import_path, 'r', encoding='utf-8') as f:
                imported_data = yaml.safe_load(f)
            
            # Nettoyer les métadonnées d'export si présentes
            if '_export_info' in imported_data:
                del imported_data['_export_info']
            
            # Convertir et appliquer
            imported_config = self._dict_to_config(imported_data)
            self.config = imported_config
            self.save_config()
            
            self.logger.info(f"Configuration importée: {import_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur import configuration: {e}")
            return False
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Retourne un résumé de la configuration actuelle."""
        return {
            'profile': self.current_profile,
            'version': self.config.version,
            'created_at': self.config.created_at,
            'modified_at': self.config.modified_at,
            'theme': self.config.general.theme,
            'camera_resolution': f"{self.config.camera.resolution_width}x{self.config.camera.resolution_height}",
            'recognition_model': self.config.recognition.recognition_model,
            'alerts_enabled': self.config.alerts.enable_sound_alerts,
            'emotions_enabled': self.config.emotions.enable_emotions,
            'auto_backup': self.config.backup.enable_auto_backup,
            'gpu_acceleration': self.config.performance.enable_gpu_acceleration
        }


# Exemple d'utilisation
if __name__ == "__main__":
    # Configuration du logging
    logging.basicConfig(level=logging.INFO)
    
    # Créer le gestionnaire de configuration
    config_manager = ConfigManager()
    
    # Afficher les profils disponibles
    print(f"Profils disponibles: {config_manager.get_available_profiles()}")
    print(f"Profil actuel: {config_manager.current_profile}")
    
    # Modifier quelques paramètres
    config_manager.config.general.theme = "light"
    config_manager.config.camera.resolution_width = 1280
    config_manager.config.camera.resolution_height = 720
    
    # Sauvegarder
    config_manager.save_config()
    
    # Créer un nouveau profil
    config_manager.create_profile("test_profile", "Profil de test", copy_from="default")
    
    # Afficher le résumé
    print(f"Résumé configuration: {config_manager.get_config_summary()}")