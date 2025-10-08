#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Gestionnaire de sauvegarde professionnel pour l'application de reconnaissance faciale.
Assure la protection des données critiques avec rotation automatique et vérification d'intégrité.

Author: Hopper Cerly
Date: 2025-10-08
"""

import os
import shutil
import json
import hashlib
import zipfile
import threading
import schedule
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, asdict
import sqlite3
import pickle


@dataclass
class BackupConfig:
    """Configuration pour les sauvegardes."""
    backup_dir: str = "backups"
    max_backups: int = 30  # Garder 30 sauvegardes maximum
    compression_level: int = 6  # 0-9, balance vitesse/taille
    verify_integrity: bool = True
    encrypt_backups: bool = False
    schedule_interval: str = "daily"  # daily, hourly, weekly
    schedule_time: str = "02:00"  # Format HH:MM pour daily/weekly
    include_images: bool = True
    include_logs: bool = True
    include_configs: bool = True
    retention_days: int = 90  # Suppression auto après X jours


class BackupManager:
    """
    Gestionnaire de sauvegarde automatique et sécurisé.
    """
    
    def __init__(self, config: BackupConfig = None):
        """
        Initialise le gestionnaire de sauvegarde.
        
        Args:
            config (BackupConfig): Configuration de sauvegarde.
        """
        self.config = config or BackupConfig()
        self.logger = logging.getLogger(__name__)
        self.backup_dir = Path(self.config.backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Statistiques
        self.stats = {
            'total_backups': 0,
            'last_backup': None,
            'last_backup_size': 0,
            'total_size': 0,
            'failed_backups': 0,
            'success_rate': 100.0
        }
        
        # Thread pour sauvegardes programmées
        self.scheduler_thread = None
        self.scheduler_running = False
        
        # Callbacks pour notifications
        self.callbacks = {
            'backup_started': [],
            'backup_completed': [],
            'backup_failed': [],
            'cleanup_completed': []
        }
        
        self.logger.info(f"BackupManager initialisé - Dir: {self.backup_dir}")
    
    def add_callback(self, event: str, callback: Callable):
        """Ajoute un callback pour les événements de sauvegarde."""
        if event in self.callbacks:
            self.callbacks[event].append(callback)
    
    def _notify_callbacks(self, event: str, **kwargs):
        """Déclenche les callbacks pour un événement."""
        for callback in self.callbacks.get(event, []):
            try:
                callback(**kwargs)
            except Exception as e:
                self.logger.error(f"Erreur callback {event}: {e}")
    
    def get_critical_paths(self) -> Dict[str, List[str]]:
        """
        Retourne les chemins critiques à sauvegarder.
        
        Returns:
            Dict: Dictionnaire des chemins par catégorie.
        """
        paths = {
            'databases': [
                'data/face_database_offline.pkl',
                'data/emotions_database.pkl',
                'data/*.db',
                'data/*.sqlite'
            ],
            'configurations': [
                'config.json',
                'settings.ini',
                '*.conf',
                'src/config/*'
            ],
            'known_faces': [
                'data/known_faces/*',
                'faces_database/*'
            ],
            'unknown_faces': [
                'data/alerts/unknown_faces/*'
            ],
            'logs': [
                'logs/*',
                '*.log'
            ],
            'models': [
                'models/*',
                'cascades/*',
                'weights/*'
            ]
        }
        
        # Filtrer selon la configuration
        if not self.config.include_images:
            paths.pop('known_faces', None)
            paths.pop('unknown_faces', None)
        
        if not self.config.include_logs:
            paths.pop('logs', None)
        
        if not self.config.include_configs:
            paths.pop('configurations', None)
        
        return paths
    
    def _resolve_paths(self, patterns: List[str]) -> List[Path]:
        """Résout les patterns de chemins en chemins réels."""
        resolved = []
        base_path = Path('.')
        
        for pattern in patterns:
            if '*' in pattern:
                # Pattern avec wildcard
                try:
                    parent = base_path / Path(pattern).parent
                    if parent.exists():
                        name_pattern = Path(pattern).name
                        resolved.extend(parent.glob(name_pattern))
                except Exception as e:
                    self.logger.warning(f"Erreur pattern {pattern}: {e}")
            else:
                # Chemin direct
                path = base_path / pattern
                if path.exists():
                    resolved.append(path)
        
        return resolved
    
    def calculate_backup_size(self) -> int:
        """
        Calcule la taille totale des données à sauvegarder.
        
        Returns:
            int: Taille en bytes.
        """
        total_size = 0
        critical_paths = self.get_critical_paths()
        
        for category, patterns in critical_paths.items():
            paths = self._resolve_paths(patterns)
            for path in paths:
                try:
                    if path.is_file():
                        total_size += path.stat().st_size
                    elif path.is_dir():
                        for file_path in path.rglob('*'):
                            if file_path.is_file():
                                total_size += file_path.stat().st_size
                except Exception as e:
                    self.logger.warning(f"Erreur calcul taille {path}: {e}")
        
        return total_size
    
    def create_backup(self, backup_name: str = None) -> Dict:
        """
        Crée une sauvegarde complète.
        
        Args:
            backup_name (str): Nom personnalisé pour la sauvegarde.
            
        Returns:
            Dict: Résultat de la sauvegarde avec statistiques.
        """
        start_time = datetime.now()
        
        if not backup_name:
            backup_name = f"backup_{start_time.strftime('%Y%m%d_%H%M%S')}"
        
        backup_path = self.backup_dir / f"{backup_name}.zip"
        
        self.logger.info(f"🔄 Démarrage sauvegarde: {backup_name}")
        self._notify_callbacks('backup_started', name=backup_name, path=backup_path)
        
        try:
            # Créer l'archive
            total_files = 0
            total_size = 0
            
            with zipfile.ZipFile(backup_path, 'w', 
                               zipfile.ZIP_DEFLATED, 
                               compresslevel=self.config.compression_level) as zipf:
                
                # Ajouter les métadonnées
                metadata = {
                    'created_at': start_time.isoformat(),
                    'app_version': '2.0.0',
                    'backup_config': asdict(self.config),
                    'files': []
                }
                
                critical_paths = self.get_critical_paths()
                
                for category, patterns in critical_paths.items():
                    self.logger.info(f"  📁 Sauvegarde {category}...")
                    paths = self._resolve_paths(patterns)
                    
                    for path in paths:
                        try:
                            if path.is_file():
                                # Fichier unique
                                arcname = f"{category}/{path.relative_to('.')}"
                                zipf.write(path, arcname)
                                size = path.stat().st_size
                                total_files += 1
                                total_size += size
                                
                                metadata['files'].append({
                                    'path': str(path),
                                    'arcname': arcname,
                                    'size': size,
                                    'modified': path.stat().st_mtime
                                })
                                
                            elif path.is_dir():
                                # Dossier récursif
                                for file_path in path.rglob('*'):
                                    if file_path.is_file():
                                        try:
                                            arcname = f"{category}/{file_path.relative_to('.')}"
                                            zipf.write(file_path, arcname)
                                            size = file_path.stat().st_size
                                            total_files += 1
                                            total_size += size
                                            
                                            metadata['files'].append({
                                                'path': str(file_path),
                                                'arcname': arcname,
                                                'size': size,
                                                'modified': file_path.stat().st_mtime
                                            })
                                        except Exception as e:
                                            self.logger.warning(f"Erreur fichier {file_path}: {e}")
                        except Exception as e:
                            self.logger.error(f"Erreur path {path}: {e}")
                
                # Ajouter les métadonnées à l'archive
                metadata['total_files'] = total_files
                metadata['total_size'] = total_size
                metadata['duration_seconds'] = (datetime.now() - start_time).total_seconds()
                
                zipf.writestr('_metadata.json', json.dumps(metadata, indent=2))
            
            # Vérifier l'intégrité si demandé
            if self.config.verify_integrity:
                if not self._verify_backup_integrity(backup_path):
                    raise Exception("Vérification d'intégrité échouée")
            
            # Calculer le hash pour intégrité future
            backup_hash = self._calculate_file_hash(backup_path)
            backup_size = backup_path.stat().st_size
            
            # Créer le fichier de vérification
            verification_file = backup_path.with_suffix('.hash')
            with open(verification_file, 'w') as f:
                json.dump({
                    'filename': backup_path.name,
                    'size': backup_size,
                    'hash_sha256': backup_hash,
                    'created_at': start_time.isoformat(),
                    'verified': True
                }, f, indent=2)
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Mise à jour des statistiques
            self.stats['total_backups'] += 1
            self.stats['last_backup'] = end_time.isoformat()
            self.stats['last_backup_size'] = backup_size
            self.stats['total_size'] += backup_size
            
            result = {
                'success': True,
                'backup_name': backup_name,
                'backup_path': str(backup_path),
                'size_bytes': backup_size,
                'size_mb': round(backup_size / (1024 * 1024), 2),
                'files_count': total_files,
                'duration_seconds': round(duration, 2),
                'compression_ratio': round(total_size / backup_size, 2) if backup_size > 0 else 0,
                'hash': backup_hash,
                'created_at': start_time.isoformat()
            }
            
            self.logger.info(f"✅ Sauvegarde terminée: {backup_name}")
            self.logger.info(f"   📊 {total_files} fichiers, {result['size_mb']} MB, {duration:.1f}s")
            self.logger.info(f"   🗜️ Compression: {result['compression_ratio']:.1f}x")
            
            self._notify_callbacks('backup_completed', result=result)
            
            # Nettoyage automatique
            self._cleanup_old_backups()
            
            return result
            
        except Exception as e:
            self.stats['failed_backups'] += 1
            
            # Supprimer la sauvegarde partielle
            if backup_path.exists():
                backup_path.unlink(missing_ok=True)
            
            error_result = {
                'success': False,
                'error': str(e),
                'backup_name': backup_name,
                'duration_seconds': (datetime.now() - start_time).total_seconds()
            }
            
            self.logger.error(f"❌ Échec sauvegarde {backup_name}: {e}")
            self._notify_callbacks('backup_failed', result=error_result)
            
            return error_result
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calcule le hash SHA-256 d'un fichier."""
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def _verify_backup_integrity(self, backup_path: Path) -> bool:
        """Vérifie l'intégrité d'une sauvegarde."""
        try:
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Test de l'archive
                bad_files = zipf.testzip()
                if bad_files:
                    self.logger.error(f"Fichiers corrompus: {bad_files}")
                    return False
                
                # Vérifier les métadonnées
                try:
                    metadata_content = zipf.read('_metadata.json')
                    metadata = json.loads(metadata_content)
                    
                    if not isinstance(metadata, dict):
                        return False
                    
                    required_keys = ['created_at', 'total_files', 'total_size']
                    if not all(key in metadata for key in required_keys):
                        return False
                        
                except Exception as e:
                    self.logger.error(f"Erreur métadonnées: {e}")
                    return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur vérification {backup_path}: {e}")
            return False
    
    def restore_backup(self, backup_name: str, target_dir: str = "restored") -> Dict:
        """
        Restaure une sauvegarde.
        
        Args:
            backup_name (str): Nom de la sauvegarde à restaurer.
            target_dir (str): Répertoire de destination.
            
        Returns:
            Dict: Résultat de la restauration.
        """
        start_time = datetime.now()
        backup_path = self.backup_dir / f"{backup_name}.zip"
        target_path = Path(target_dir)
        
        if not backup_path.exists():
            return {
                'success': False,
                'error': f"Sauvegarde non trouvée: {backup_name}"
            }
        
        try:
            # Vérifier l'intégrité avant restauration
            if not self._verify_backup_integrity(backup_path):
                raise Exception("Intégrité de la sauvegarde compromise")
            
            target_path.mkdir(parents=True, exist_ok=True)
            extracted_files = 0
            
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Lire les métadonnées
                metadata = json.loads(zipf.read('_metadata.json'))
                
                # Extraire tous les fichiers sauf métadonnées
                for member in zipf.namelist():
                    if member != '_metadata.json':
                        zipf.extract(member, target_path)
                        extracted_files += 1
            
            duration = (datetime.now() - start_time).total_seconds()
            
            result = {
                'success': True,
                'backup_name': backup_name,
                'target_dir': str(target_path),
                'files_extracted': extracted_files,
                'duration_seconds': round(duration, 2),
                'metadata': metadata
            }
            
            self.logger.info(f"✅ Restauration terminée: {backup_name} -> {target_path}")
            self.logger.info(f"   📁 {extracted_files} fichiers extraits en {duration:.1f}s")
            
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'backup_name': backup_name,
                'duration_seconds': (datetime.now() - start_time).total_seconds()
            }
            
            self.logger.error(f"❌ Échec restauration {backup_name}: {e}")
            return error_result
    
    def list_backups(self) -> List[Dict]:
        """
        Liste toutes les sauvegardes disponibles.
        
        Returns:
            List[Dict]: Liste des sauvegardes avec métadonnées.
        """
        backups = []
        
        for backup_file in self.backup_dir.glob("*.zip"):
            try:
                # Lire le fichier de vérification si disponible
                hash_file = backup_file.with_suffix('.hash')
                verification_data = {}
                
                if hash_file.exists():
                    with open(hash_file, 'r') as f:
                        verification_data = json.load(f)
                
                # Informations du fichier
                stat = backup_file.stat()
                
                backup_info = {
                    'name': backup_file.stem,
                    'filename': backup_file.name,
                    'size_bytes': stat.st_size,
                    'size_mb': round(stat.st_size / (1024 * 1024), 2),
                    'created_at': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    'modified_at': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'verified': verification_data.get('verified', False),
                    'hash': verification_data.get('hash_sha256', 'unknown')
                }
                
                # Lire les métadonnées de l'archive si possible
                try:
                    with zipfile.ZipFile(backup_file, 'r') as zipf:
                        metadata_content = zipf.read('_metadata.json')
                        metadata = json.loads(metadata_content)
                        backup_info.update({
                            'files_count': metadata.get('total_files', 0),
                            'original_size_bytes': metadata.get('total_size', 0),
                            'compression_ratio': round(metadata.get('total_size', 0) / stat.st_size, 2) if stat.st_size > 0 else 0
                        })
                except Exception:
                    # Si impossible de lire, utiliser valeurs par défaut
                    backup_info.update({
                        'files_count': 0,
                        'original_size_bytes': 0,
                        'compression_ratio': 0
                    })
                
                backups.append(backup_info)
                
            except Exception as e:
                self.logger.warning(f"Erreur lecture backup {backup_file}: {e}")
        
        # Trier par date de création (plus récent en premier)
        backups.sort(key=lambda x: x['created_at'], reverse=True)
        return backups
    
    def _cleanup_old_backups(self):
        """Nettoie les anciennes sauvegardes selon la politique de rétention."""
        try:
            backups = self.list_backups()
            
            # Supprimer les sauvegardes excédentaires (plus de max_backups)
            if len(backups) > self.config.max_backups:
                excess_backups = backups[self.config.max_backups:]
                for backup in excess_backups:
                    backup_path = self.backup_dir / backup['filename']
                    hash_path = backup_path.with_suffix('.hash')
                    
                    backup_path.unlink(missing_ok=True)
                    hash_path.unlink(missing_ok=True)
                    
                    self.logger.info(f"🗑️ Suppression ancienne sauvegarde: {backup['name']}")
            
            # Supprimer les sauvegardes trop anciennes
            cutoff_date = datetime.now() - timedelta(days=self.config.retention_days)
            
            for backup in backups:
                backup_date = datetime.fromisoformat(backup['created_at'])
                if backup_date < cutoff_date:
                    backup_path = self.backup_dir / backup['filename']
                    hash_path = backup_path.with_suffix('.hash')
                    
                    backup_path.unlink(missing_ok=True)
                    hash_path.unlink(missing_ok=True)
                    
                    self.logger.info(f"🗑️ Suppression sauvegarde expirée: {backup['name']}")
            
            self._notify_callbacks('cleanup_completed')
            
        except Exception as e:
            self.logger.error(f"Erreur nettoyage sauvegardes: {e}")
    
    def start_scheduled_backups(self):
        """Démarre les sauvegardes programmées."""
        if self.scheduler_running:
            self.logger.warning("Planificateur déjà en cours")
            return
        
        schedule.clear()
        
        if self.config.schedule_interval == "hourly":
            schedule.every().hour.do(self._scheduled_backup)
        elif self.config.schedule_interval == "daily":
            schedule.every().day.at(self.config.schedule_time).do(self._scheduled_backup)
        elif self.config.schedule_interval == "weekly":
            schedule.every().week.at(self.config.schedule_time).do(self._scheduled_backup)
        
        self.scheduler_running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        self.logger.info(f"🕐 Sauvegardes programmées démarrées: {self.config.schedule_interval} à {self.config.schedule_time}")
    
    def stop_scheduled_backups(self):
        """Arrête les sauvegardes programmées."""
        self.scheduler_running = False
        schedule.clear()
        
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            self.scheduler_thread.join(timeout=5)
        
        self.logger.info("⏹️ Sauvegardes programmées arrêtées")
    
    def _run_scheduler(self):
        """Thread pour les sauvegardes programmées."""
        while self.scheduler_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Vérifier toutes les minutes
            except Exception as e:
                self.logger.error(f"Erreur planificateur: {e}")
    
    def _scheduled_backup(self):
        """Exécute une sauvegarde programmée."""
        try:
            backup_name = f"scheduled_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            result = self.create_backup(backup_name)
            
            if result['success']:
                self.logger.info(f"✅ Sauvegarde programmée réussie: {backup_name}")
            else:
                self.logger.error(f"❌ Échec sauvegarde programmée: {result.get('error', 'Erreur inconnue')}")
        except Exception as e:
            self.logger.error(f"Erreur sauvegarde programmée: {e}")
    
    def get_statistics(self) -> Dict:
        """Retourne les statistiques de sauvegarde."""
        backups = self.list_backups()
        
        if self.stats['total_backups'] > 0:
            self.stats['success_rate'] = round(
                ((self.stats['total_backups'] - self.stats['failed_backups']) / self.stats['total_backups']) * 100, 2
            )
        
        return {
            **self.stats,
            'available_backups': len(backups),
            'total_backup_size_mb': round(sum(b['size_bytes'] for b in backups) / (1024 * 1024), 2),
            'oldest_backup': backups[-1]['created_at'] if backups else None,
            'newest_backup': backups[0]['created_at'] if backups else None,
        }


# Exemple d'utilisation
if __name__ == "__main__":
    # Configuration du logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Configuration personnalisée
    config = BackupConfig(
        backup_dir="backups_test",
        max_backups=10,
        schedule_interval="daily",
        schedule_time="03:00",
        retention_days=30
    )
    
    # Initialiser le gestionnaire
    backup_manager = BackupManager(config)
    
    # Ajouter des callbacks pour notifications
    def on_backup_completed(result):
        print(f"✅ Sauvegarde terminée: {result['backup_name']} ({result['size_mb']} MB)")
    
    def on_backup_failed(result):
        print(f"❌ Échec sauvegarde: {result['backup_name']} - {result['error']}")
    
    backup_manager.add_callback('backup_completed', on_backup_completed)
    backup_manager.add_callback('backup_failed', on_backup_failed)
    
    # Créer une sauvegarde de test
    print("Création d'une sauvegarde de test...")
    result = backup_manager.create_backup("test_backup")
    print(f"Résultat: {result}")
    
    # Lister les sauvegardes
    print("\nSauvegardes disponibles:")
    for backup in backup_manager.list_backups():
        print(f"  - {backup['name']}: {backup['size_mb']} MB, {backup['files_count']} fichiers")
    
    # Afficher les statistiques
    print(f"\nStatistiques: {backup_manager.get_statistics()}")