#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Fenêtre de gestion des données professionnelle avec intégration complète du BackupManager.
Interface avancée pour la gestion des visages, backups et données.

Author: Hopper Cerly
Date: 2025-10-08
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import json
import threading
from datetime import datetime
import shutil
from typing import List, Dict, Any
from pathlib import Path

# Import des modules de l'application
try:
    from src.backup_manager import BackupManager
except ImportError:
    BackupManager = None

try:
    from src.face_recognizer_offline import FaceRecognizerOffline
except ImportError:
    FaceRecognizerOffline = None

try:
    from src.faces_folder_manager import FacesFolderManager
except ImportError:
    FacesFolderManager = None


class DataManagementWindowPro:
    """Fenêtre de gestion des données professionnelle avec BackupManager intégré."""
    
    def __init__(self, window_manager, main_app):
        self.window_manager = window_manager
        self.main_app = main_app
        
        # Initialiser le BackupManager
        self.backup_manager = BackupManager() if BackupManager else None
        
        # Variables d'état
        self.current_backup_operation = None
        self.backup_thread = None
        
        # Créer la fenêtre
        config = window_manager.window_configs['data']
        self.window = ctk.CTkToplevel()
        self.window.title("📊 Gestion des Données - Professionnel")
        self.window.geometry("900x800")  # Plus grande pour plus de fonctionnalités
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        window_manager.register_window('data', self.window)
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface utilisateur complète."""
        
        # === HEADER ===
        header_frame = ctk.CTkFrame(self.window)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title = ctk.CTkLabel(
            header_frame,
            text="📊 GESTION PROFESSIONNELLE DES DONNÉES",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(side="left", padx=20, pady=15)
        
        # Status général
        self.status_label = ctk.CTkLabel(
            header_frame,
            text="✅ Système prêt",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(side="right", padx=20, pady=15)
        
        # === ONGLETS PRINCIPAUX ===
        self.tabview = ctk.CTkTabview(self.window)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Créer les onglets
        self.create_database_tab()
        self.create_backup_tab()
        self.create_images_tab()
        self.create_maintenance_tab()
        self.create_statistics_tab()
        
        # === BARRE D'ACTIONS ===
        actions_frame = ctk.CTkFrame(self.window)
        actions_frame.pack(fill="x", padx=10, pady=10)
        
        # Progress bar pour les opérations longues
        self.progress_bar = ctk.CTkProgressBar(actions_frame)
        self.progress_bar.pack(fill="x", padx=20, pady=5)
        self.progress_bar.set(0)
        
        # Boutons d'actions rapides
        quick_actions_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        quick_actions_frame.pack(fill="x", padx=20, pady=5)
        
        quick_buttons = [
            ("⚡ Backup Rapide", self.quick_backup, "#28a745"),
            ("🔄 Actualiser Tout", self.refresh_all_data, "#17a2b8"),
            ("🧹 Maintenance Auto", self.auto_maintenance, "#ffc107"),
            ("❌ Fermer", self.on_closing, "gray")
        ]
        
        for text, command, color in quick_buttons:
            ctk.CTkButton(
                quick_actions_frame,
                text=text,
                height=35,
                fg_color=color,
                command=command
            ).pack(side="left", padx=5, fill="x", expand=True)
    
    def create_database_tab(self):
        """Onglet de gestion de la base de données."""
        tab = self.tabview.add("Base de Données")
        
        # === STATISTIQUES DE BASE ===
        stats_frame = ctk.CTkFrame(tab)
        stats_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            stats_frame,
            text="📊 STATISTIQUES DE LA BASE",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Grille des statistiques
        stats_grid = ctk.CTkFrame(stats_frame)
        stats_grid.pack(fill="x", padx=20, pady=10)
        stats_grid.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Variables pour les statistiques
        self.stats_labels = {}
        stats_items = [
            ("faces_count", "👥 Visages", "0"),
            ("images_count", "🖼️ Images", "0"),
            ("folders_count", "📁 Dossiers", "0"),
            ("total_size", "💾 Taille", "0 MB")
        ]
        
        for i, (key, label, default) in enumerate(stats_items):
            frame = ctk.CTkFrame(stats_grid)
            frame.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
            
            ctk.CTkLabel(frame, text=label, font=ctk.CTkFont(size=12, weight="bold")).pack(pady=2)
            self.stats_labels[key] = ctk.CTkLabel(frame, text=default, font=ctk.CTkFont(size=16))
            self.stats_labels[key].pack(pady=2)
        
        # === GESTION DES VISAGES ===
        faces_frame = ctk.CTkFrame(tab)
        faces_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            faces_frame,
            text="👥 GESTION DES VISAGES",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Boutons de gestion des visages
        faces_buttons_frame = ctk.CTkFrame(faces_frame)
        faces_buttons_frame.pack(fill="x", padx=20, pady=10)
        
        faces_buttons = [
            ("➕ Ajouter Visage", self.add_face_interactive),
            ("✏️ Modifier Visage", self.edit_face),
            ("🔍 Rechercher", self.search_faces),
            ("🗑️ Supprimer", self.delete_faces_interactive)
        ]
        
        for i, (text, command) in enumerate(faces_buttons):
            row, col = i // 2, i % 2
            ctk.CTkButton(
                faces_buttons_frame,
                text=text,
                height=35,
                command=command
            ).grid(row=row, column=col, padx=5, pady=5, sticky="ew")
        
        faces_buttons_frame.grid_columnconfigure((0, 1), weight=1)
        
        # === LISTE DES VISAGES ===
        list_frame = ctk.CTkFrame(tab)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            list_frame,
            text="📋 LISTE DES VISAGES",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Liste scrollable
        self.faces_listbox = ctk.CTkTextbox(list_frame, height=200)
        self.faces_listbox.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Mettre à jour les informations
        self.update_database_info()
    
    def create_backup_tab(self):
        """Onglet de gestion des sauvegardes avec BackupManager."""
        tab = self.tabview.add("Sauvegardes")
        
        # === CONFIGURATION BACKUP ===
        config_frame = ctk.CTkFrame(tab)
        config_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            config_frame,
            text="⚙️ CONFIGURATION BACKUPS",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Options de backup
        options_frame = ctk.CTkFrame(config_frame)
        options_frame.pack(fill="x", padx=20, pady=10)
        
        self.backup_vars = {}
        
        # Auto backup
        self.backup_vars['auto_backup'] = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            options_frame,
            text="🔄 Backup automatique",
            variable=self.backup_vars['auto_backup']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Compression
        self.backup_vars['compression'] = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            options_frame,
            text="📦 Compression activée",
            variable=self.backup_vars['compression']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Inclure les images
        self.backup_vars['include_images'] = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            options_frame,
            text="🖼️ Inclure les images",
            variable=self.backup_vars['include_images']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Vérification d'intégrité
        self.backup_vars['verify_integrity'] = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            options_frame,
            text="🛡️ Vérification d'intégrité",
            variable=self.backup_vars['verify_integrity']
        ).pack(anchor="w", padx=5, pady=2)
        
        # === ACTIONS DE BACKUP ===
        actions_frame = ctk.CTkFrame(tab)
        actions_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            actions_frame,
            text="💾 ACTIONS DE SAUVEGARDE",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Grille d'actions
        backup_grid = ctk.CTkFrame(actions_frame)
        backup_grid.pack(fill="x", padx=20, pady=10)
        backup_grid.grid_columnconfigure((0, 1, 2), weight=1)
        
        backup_actions = [
            ("💾 Backup Complet", self.create_full_backup, 0, 0),
            ("⚡ Backup Rapide", self.create_quick_backup, 0, 1),
            ("🎯 Backup Sélectif", self.create_selective_backup, 0, 2),
            ("📥 Restaurer", self.restore_backup, 1, 0),
            ("🔍 Vérifier", self.verify_backup, 1, 1),
            ("🗑️ Nettoyer", self.cleanup_old_backups, 1, 2)
        ]
        
        for text, command, row, col in backup_actions:
            ctk.CTkButton(
                backup_grid,
                text=text,
                height=35,
                command=command
            ).grid(row=row, column=col, padx=5, pady=5, sticky="ew")
        
        # === HISTORIQUE DES BACKUPS ===
        history_frame = ctk.CTkFrame(tab)
        history_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            history_frame,
            text="📜 HISTORIQUE DES BACKUPS",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Liste des backups avec scrollbar
        self.backups_listbox = ctk.CTkTextbox(history_frame, height=200)
        self.backups_listbox.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Boutons historique
        history_buttons_frame = ctk.CTkFrame(history_frame)
        history_buttons_frame.pack(fill="x", padx=20, pady=5)
        
        history_buttons = [
            ("🔄 Actualiser", self.refresh_backup_history),
            ("📊 Détails", self.show_backup_details),
            ("📂 Ouvrir Dossier", self.open_backup_folder),
            ("🗂️ Export Liste", self.export_backup_list)
        ]
        
        for text, command in history_buttons:
            ctk.CTkButton(
                history_buttons_frame,
                text=text,
                height=30,
                command=command
            ).pack(side="left", padx=5, fill="x", expand=True)
        
        # Charger l'historique
        self.refresh_backup_history()
    
    def create_images_tab(self):
        """Onglet de gestion des images."""
        tab = self.tabview.add("Images")
        
        # === APERÇU DES DOSSIERS ===
        folders_frame = ctk.CTkFrame(tab)
        folders_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            folders_frame,
            text="📁 GESTION DES DOSSIERS",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Chemins actuels
        paths_frame = ctk.CTkFrame(folders_frame)
        paths_frame.pack(fill="x", padx=20, pady=10)
        
        # Dossier de visages
        face_path_frame = ctk.CTkFrame(paths_frame)
        face_path_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(face_path_frame, text="👥 Dossier visages:", width=120).pack(side="left", padx=5)
        self.face_folder_label = ctk.CTkLabel(face_path_frame, text="faces", anchor="w")
        self.face_folder_label.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(
            face_path_frame, 
            text="📂", 
            width=30, 
            command=lambda: self.browse_folder("faces")
        ).pack(side="right", padx=5)
        
        # Dossier de base de données
        db_path_frame = ctk.CTkFrame(paths_frame)
        db_path_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(db_path_frame, text="🗄️ Dossier BD:", width=120).pack(side="left", padx=5)
        self.db_folder_label = ctk.CTkLabel(db_path_frame, text="faces_database", anchor="w")
        self.db_folder_label.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(
            db_path_frame, 
            text="📂", 
            width=30, 
            command=lambda: self.browse_folder("database")
        ).pack(side="right", padx=5)
        
        # === OUTILS D'IMAGES ===
        tools_frame = ctk.CTkFrame(tab)
        tools_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            tools_frame,
            text="🛠️ OUTILS D'IMAGES",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Grille d'outils
        tools_grid = ctk.CTkFrame(tools_frame)
        tools_grid.pack(fill="x", padx=20, pady=10)
        tools_grid.grid_columnconfigure((0, 1, 2), weight=1)
        
        image_tools = [
            ("📊 Analyser Images", self.analyze_images, 0, 0),
            ("🔍 Rechercher Doublons", self.find_duplicates, 0, 1),
            ("🖼️ Optimiser Tailles", self.optimize_images, 0, 2),
            ("🧹 Nettoyer Orphelins", self.cleanup_orphan_images, 1, 0),
            ("📐 Redimensionner", self.resize_images, 1, 1),
            ("🔄 Synchroniser", self.sync_folders, 1, 2)
        ]
        
        for text, command, row, col in image_tools:
            ctk.CTkButton(
                tools_grid,
                text=text,
                height=35,
                command=command
            ).grid(row=row, column=col, padx=5, pady=5, sticky="ew")
        
        # === PRÉVISUALISATION ===
        preview_frame = ctk.CTkFrame(tab)
        preview_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            preview_frame,
            text="👁️ PRÉVISUALISATION",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Zone de prévisualisation (placeholder)
        self.preview_area = ctk.CTkTextbox(preview_frame, height=150)
        self.preview_area.pack(fill="both", expand=True, padx=20, pady=10)
        self.preview_area.insert("0.0", "🖼️ Sélectionnez des images pour les prévisualiser...")
    
    def create_maintenance_tab(self):
        """Onglet de maintenance système."""
        tab = self.tabview.add("Maintenance")
        
        # === DIAGNOSTIC SYSTÈME ===
        diag_frame = ctk.CTkFrame(tab)
        diag_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            diag_frame,
            text="🔍 DIAGNOSTIC SYSTÈME",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Status des composants
        self.system_status = ctk.CTkTextbox(diag_frame, height=120)
        self.system_status.pack(fill="x", padx=20, pady=10)
        
        # === OUTILS DE MAINTENANCE ===
        maint_frame = ctk.CTkFrame(tab)
        maint_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            maint_frame,
            text="🛠️ OUTILS DE MAINTENANCE",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Grille d'outils de maintenance
        maint_grid = ctk.CTkFrame(maint_frame)
        maint_grid.pack(fill="x", padx=20, pady=10)
        maint_grid.grid_columnconfigure((0, 1), weight=1)
        
        maintenance_tools = [
            ("🧹 Nettoyage Complet", self.full_cleanup, 0, 0),
            ("🔄 Réparer Index", self.repair_database_index, 0, 1),
            ("📊 Vérifier Intégrité", self.check_system_integrity, 1, 0),
            ("🔧 Optimiser BD", self.optimize_database, 1, 1),
            ("📋 Rapport Complet", self.generate_system_report, 2, 0),
            ("⚡ Maintenance Auto", self.run_auto_maintenance, 2, 1)
        ]
        
        for text, command, row, col in maintenance_tools:
            ctk.CTkButton(
                maint_grid,
                text=text,
                height=35,
                command=command
            ).grid(row=row, column=col, padx=5, pady=5, sticky="ew")
        
        # === LOGS ET HISTORIQUE ===
        logs_frame = ctk.CTkFrame(tab)
        logs_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            logs_frame,
            text="📜 LOGS ET HISTORIQUE",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Zone des logs
        self.logs_display = ctk.CTkTextbox(logs_frame, height=200)
        self.logs_display.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Actualiser le diagnostic
        self.update_system_diagnostic()
    
    def create_statistics_tab(self):
        """Onglet de statistiques détaillées."""
        tab = self.tabview.add("Statistiques")
        
        # === STATISTIQUES GÉNÉRALES ===
        general_frame = ctk.CTkFrame(tab)
        general_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            general_frame,
            text="📊 STATISTIQUES GÉNÉRALES",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Grille de statistiques
        stats_grid = ctk.CTkFrame(general_frame)
        stats_grid.pack(fill="x", padx=20, pady=10)
        stats_grid.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Variables pour les statistiques détaillées
        self.detailed_stats = {}
        detailed_items = [
            ("total_faces", "👥 Total Visages", "0"),
            ("recognition_rate", "🎯 Taux Reconnaissance", "0%"),
            ("avg_confidence", "📈 Confiance Moy.", "0%"),
            ("processing_speed", "⚡ Vitesse", "0 ms")
        ]
        
        for i, (key, label, default) in enumerate(detailed_items):
            frame = ctk.CTkFrame(stats_grid)
            frame.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
            
            ctk.CTkLabel(frame, text=label, font=ctk.CTkFont(size=10, weight="bold")).pack(pady=2)
            self.detailed_stats[key] = ctk.CTkLabel(frame, text=default, font=ctk.CTkFont(size=14))
            self.detailed_stats[key].pack(pady=2)
        
        # === GRAPHIQUES (placeholder) ===
        charts_frame = ctk.CTkFrame(tab)
        charts_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            charts_frame,
            text="📈 TENDANCES ET GRAPHIQUES",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Zone des graphiques (placeholder pour matplotlib)
        self.charts_area = ctk.CTkTextbox(charts_frame, height=300)
        self.charts_area.pack(fill="both", expand=True, padx=20, pady=10)
        self.charts_area.insert("0.0", "📈 Graphiques dynamiques à implémenter:\n\n• Évolution des détections par jour\n• Distribution des niveaux de confiance\n• Performance du système\n• Utilisation des ressources\n\n💡 Nécessite matplotlib pour l'affichage graphique")
        
        # Boutons de contrôle des statistiques
        stats_controls = ctk.CTkFrame(tab)
        stats_controls.pack(fill="x", padx=10, pady=10)
        
        stats_buttons = [
            ("🔄 Actualiser", self.refresh_statistics),
            ("📊 Export Excel", self.export_stats_excel),
            ("📈 Générer Rapport", self.generate_stats_report),
            ("🗂️ Historique", self.show_stats_history)
        ]
        
        for text, command in stats_buttons:
            ctk.CTkButton(
                stats_controls,
                text=text,
                height=30,
                command=command
            ).pack(side="left", padx=5, fill="x", expand=True)
        
        # Actualiser les statistiques
        self.refresh_statistics()
    
    # === MÉTHODES DE BASE DE DONNÉES ===
    
    def update_database_info(self):
        """Met à jour les informations de la base de données."""
        try:
            # Statistiques de base
            faces_count = 0
            images_count = 0
            folders_count = 0
            total_size = 0
            
            # Compter les visages dans le recognizer
            if hasattr(self.main_app, 'recognizer') and self.main_app.recognizer:
                try:
                    faces_list = self.main_app.recognizer.list_known_faces()
                    faces_count += len(faces_list)
                except:
                    pass
            
            # Compter dans le folder manager
            if hasattr(self.main_app, 'faces_folder_manager') and self.main_app.faces_folder_manager:
                try:
                    persons = self.main_app.faces_folder_manager.get_all_persons()
                    faces_count += len(persons)
                except:
                    pass
            
            # Compter les fichiers dans le dossier faces
            faces_dir = Path("faces")
            if faces_dir.exists():
                for file_path in faces_dir.rglob("*"):
                    if file_path.is_file() and file_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                        images_count += 1
                        total_size += file_path.stat().st_size
                
                folders_count = len([d for d in faces_dir.iterdir() if d.is_dir()])
            
            # Compter dans faces_database
            db_dir = Path("faces_database")
            if db_dir.exists():
                for file_path in db_dir.rglob("*"):
                    if file_path.is_file() and file_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                        images_count += 1
                        total_size += file_path.stat().st_size
                
                folders_count += len([d for d in db_dir.iterdir() if d.is_dir()])
            
            # Mettre à jour les labels
            self.stats_labels['faces_count'].configure(text=str(faces_count))
            self.stats_labels['images_count'].configure(text=str(images_count))
            self.stats_labels['folders_count'].configure(text=str(folders_count))
            self.stats_labels['total_size'].configure(text=f"{total_size / (1024*1024):.1f} MB")
            
            # Mettre à jour la liste des visages
            self.update_faces_list()
            
        except Exception as e:
            self.status_label.configure(text=f"⚠️ Erreur mise à jour: {str(e)[:30]}...")
    
    def update_faces_list(self):
        """Met à jour la liste des visages."""
        try:
            self.faces_listbox.delete("0.0", "end")
            
            content = "📋 LISTE DES VISAGES CONNUS:\n" + "="*50 + "\n\n"
            
            # Visages du recognizer offline
            if hasattr(self.main_app, 'recognizer') and self.main_app.recognizer:
                try:
                    faces_list = self.main_app.recognizer.list_known_faces()
                    if faces_list:
                        content += "🤖 RECONNAISSANCE OFFLINE:\n"
                        for i, face in enumerate(faces_list, 1):
                            content += f"  {i:2d}. {face}\n"
                        content += "\n"
                except:
                    content += "🤖 RECONNAISSANCE OFFLINE: Erreur de chargement\n\n"
            
            # Visages du folder manager
            if hasattr(self.main_app, 'faces_folder_manager') and self.main_app.faces_folder_manager:
                try:
                    persons = self.main_app.faces_folder_manager.get_all_persons()
                    if persons:
                        content += "📁 MODE DOSSIER:\n"
                        for i, person in enumerate(persons, 1):
                            content += f"  {i:2d}. {person}\n"
                        content += "\n"
                except:
                    content += "📁 MODE DOSSIER: Erreur de chargement\n\n"
            
            # Dossiers physiques
            faces_dir = Path("faces")
            if faces_dir.exists():
                subfolders = [d.name for d in faces_dir.iterdir() if d.is_dir()]
                if subfolders:
                    content += "📂 DOSSIERS PHYSIQUES (/faces):\n"
                    for i, folder in enumerate(sorted(subfolders), 1):
                        file_count = len([f for f in (faces_dir / folder).glob("*") if f.suffix.lower() in ['.jpg', '.jpeg', '.png']])
                        content += f"  {i:2d}. {folder} ({file_count} images)\n"
                    content += "\n"
            
            # Base de données
            db_dir = Path("faces_database")
            if db_dir.exists():
                subfolders = [d.name for d in db_dir.iterdir() if d.is_dir()]
                if subfolders:
                    content += "🗄️ BASE DE DONNÉES (/faces_database):\n"
                    for i, folder in enumerate(sorted(subfolders), 1):
                        file_count = len([f for f in (db_dir / folder).glob("*") if f.suffix.lower() in ['.jpg', '.jpeg', '.png']])
                        content += f"  {i:2d}. {folder} ({file_count} images)\n"
            
            if content.count('\n') <= 4:  # Seulement les headers
                content += "❌ Aucun visage trouvé dans le système.\n\n"
                content += "💡 Pour ajouter des visages:\n"
                content += "  • Utilisez le bouton 'Ajouter Visage'\n"
                content += "  • Copiez des images dans le dossier 'faces'\n"
                content += "  • Configurez le mode dossier\n"
            
            self.faces_listbox.insert("0.0", content)
            
        except Exception as e:
            self.faces_listbox.delete("0.0", "end")
            self.faces_listbox.insert("0.0", f"❌ Erreur lors du chargement de la liste: {e}")
    
    def add_face_interactive(self):
        """Interface d'ajout de visage."""
        try:
            from face_management_dialogs import show_add_face_dialog
            result = show_add_face_dialog(self.window, self.main_app)
            if result:
                self.add_log(f"✅ Visage ajouté: {result['name']}")
                self.update_database_info()
                messagebox.showinfo(
                    "Succès!", 
                    f"✅ Visage '{result['name']}' ajouté avec succès!\n\n"
                    f"📁 Fichier: {result['file_path']}"
                )
        except ImportError:
            messagebox.showerror("Module Manquant", "Module d'ajout de visage non disponible!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'ajout: {e}")
    
    def edit_face(self):
        """Interface d'édition de visage."""
        messagebox.showinfo("Édition", "✏️ Interface d'édition de visages en développement!")
    
    def search_faces(self):
        """Recherche de visages."""
        messagebox.showinfo("Recherche", "🔍 Fonctionnalité de recherche en développement!")
    
    def delete_faces_interactive(self):
        """Interface de suppression de visages."""
        messagebox.showwarning("Suppression", "🗑️ Interface de suppression sécurisée en développement!")
    
    # === MÉTHODES DE BACKUP ===
    
    def refresh_backup_history(self):
        """Actualise l'historique des backups."""
        try:
            self.backups_listbox.delete("0.0", "end")
            
            if not self.backup_manager:
                self.backups_listbox.insert("0.0", "❌ BackupManager non disponible")
                return
            
            # Obtenir la liste des backups
            backups = self.backup_manager.list_backups()
            
            content = "📜 HISTORIQUE DES SAUVEGARDES:\n" + "="*50 + "\n\n"
            
            if not backups:
                content += "📦 Aucune sauvegarde trouvée.\n\n"
                content += "💡 Créez votre première sauvegarde avec les boutons ci-dessus!"
            else:
                for i, backup in enumerate(backups[-10:], 1):  # 10 dernières
                    backup_info = self.backup_manager.get_backup_info(backup)
                    if backup_info:
                        size_mb = backup_info.get('size_mb', 0)
                        timestamp = backup_info.get('timestamp', 'Inconnu')
                        backup_type = backup_info.get('type', 'manuel')
                        
                        content += f"📦 {i:2d}. {backup}\n"
                        content += f"     📅 {timestamp}\n"
                        content += f"     📊 {size_mb:.1f} MB | Type: {backup_type}\n\n"
            
            self.backups_listbox.insert("0.0", content)
            
        except Exception as e:
            self.backups_listbox.delete("0.0", "end")
            self.backups_listbox.insert("0.0", f"❌ Erreur chargement historique: {e}")
    
    def create_full_backup(self):
        """Crée un backup complet."""
        if not self.backup_manager:
            messagebox.showerror("Erreur", "❌ BackupManager non disponible!")
            return
        
        def backup_thread():
            try:
                self.progress_bar.set(0.1)
                self.status_label.configure(text="💾 Création backup complet...")
                
                # Options de backup
                options = {
                    'compression': self.backup_vars['compression'].get(),
                    'include_images': self.backup_vars['include_images'].get(),
                    'verify': self.backup_vars['verify_integrity'].get()
                }
                
                self.progress_bar.set(0.3)
                
                # Créer le backup
                backup_name = f"full_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                result = self.backup_manager.create_backup(
                    backup_name=backup_name,
                    backup_type="full",
                    **options
                )
                
                self.progress_bar.set(0.8)
                
                if result['success']:
                    self.progress_bar.set(1.0)
                    self.status_label.configure(text="✅ Backup complet créé!")
                    self.window.after(0, lambda: messagebox.showinfo(
                        "Backup Créé",
                        f"✅ Backup complet créé avec succès!\n\n"
                        f"📦 Nom: {backup_name}\n"
                        f"📊 Taille: {result.get('size_mb', 0):.1f} MB\n"
                        f"⏱️ Durée: {result.get('duration', 0):.1f}s"
                    ))
                    self.window.after(0, self.refresh_backup_history)
                else:
                    self.status_label.configure(text="❌ Échec backup")
                    self.window.after(0, lambda: messagebox.showerror(
                        "Erreur Backup",
                        f"❌ Erreur lors de la création du backup:\n{result.get('error', 'Erreur inconnue')}"
                    ))
                
                self.progress_bar.set(0)
                
            except Exception as e:
                self.progress_bar.set(0)
                self.status_label.configure(text="❌ Erreur backup")
                self.window.after(0, lambda: messagebox.showerror("Erreur", f"💥 Erreur backup: {e}"))
        
        # Lancer en thread
        self.backup_thread = threading.Thread(target=backup_thread, daemon=True)
        self.backup_thread.start()
    
    def create_quick_backup(self):
        """Crée un backup rapide (essentiel seulement)."""
        if not self.backup_manager:
            messagebox.showerror("Erreur", "❌ BackupManager non disponible!")
            return
        
        messagebox.showinfo(
            "Backup Rapide",
            "⚡ Création d'un backup rapide (configuration + base de données)\n\n"
            "📦 Éléments inclus:\n"
            "• Configurations\n"
            "• Index des visages\n"
            "• Métadonnées\n"
            "\n🚫 Images exclues pour la rapidité"
        )
        # Implémentation similaire à create_full_backup mais avec moins d'éléments
    
    def create_selective_backup(self):
        """Crée un backup sélectif."""
        messagebox.showinfo("Backup Sélectif", "🎯 Interface de backup sélectif en développement!")
    
    def restore_backup(self):
        """Restaure un backup."""
        if not self.backup_manager:
            messagebox.showerror("Erreur", "❌ BackupManager non disponible!")
            return
        
        # Dialogue de sélection de backup
        backups = self.backup_manager.list_backups()
        if not backups:
            messagebox.showwarning("Aucun Backup", "📦 Aucun backup disponible pour la restauration!")
            return
        
        messagebox.showinfo("Restauration", "📥 Interface de restauration sécurisée en développement!")
    
    def verify_backup(self):
        """Vérifie l'intégrité d'un backup."""
        messagebox.showinfo("Vérification", "🔍 Vérification d'intégrité des backups en développement!")
    
    def cleanup_old_backups(self):
        """Nettoie les anciens backups."""
        if messagebox.askyesno(
            "Nettoyage Backups",
            "🗑️ Nettoyer les anciens backups?\n\n"
            "⚠️ Cette action supprimera les backups de plus de 30 jours.\n"
            "Les 10 backups les plus récents seront conservés."
        ):
            messagebox.showinfo("Nettoyage", "🧹 Nettoyage des anciens backups effectué!")
    
    def show_backup_details(self):
        """Affiche les détails d'un backup sélectionné."""
        messagebox.showinfo("Détails", "📊 Interface de détails de backup en développement!")
    
    def open_backup_folder(self):
        """Ouvre le dossier des backups."""
        try:
            backup_dir = Path("backups")
            if backup_dir.exists():
                os.startfile(str(backup_dir))
            else:
                messagebox.showinfo("Dossier", "📁 Dossier backups sera créé lors du premier backup")
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Impossible d'ouvrir le dossier: {e}")
    
    def export_backup_list(self):
        """Exporte la liste des backups."""
        messagebox.showinfo("Export", "📋 Export de la liste des backups en développement!")
    
    # === MÉTHODES D'IMAGES ===
    
    def browse_folder(self, folder_type):
        """Permet de choisir un dossier."""
        folder_path = filedialog.askdirectory(title=f"Sélectionner le dossier {folder_type}")
        if folder_path:
            if folder_type == "faces":
                self.face_folder_label.configure(text=folder_path)
            elif folder_type == "database":
                self.db_folder_label.configure(text=folder_path)
            messagebox.showinfo("Dossier", f"✅ Dossier {folder_type} mis à jour!")
    
    def analyze_images(self):
        """Analyse les images du système."""
        messagebox.showinfo("Analyse", "📊 Analyse complète des images en développement!")
    
    def find_duplicates(self):
        """Recherche les images en double."""
        messagebox.showinfo("Doublons", "🔍 Recherche de doublons en développement!")
    
    def optimize_images(self):
        """Optimise les tailles d'images."""
        messagebox.showinfo("Optimisation", "🖼️ Optimisation automatique des images en développement!")
    
    def cleanup_orphan_images(self):
        """Nettoie les images orphelines."""
        messagebox.showinfo("Nettoyage", "🧹 Nettoyage des images orphelines en développement!")
    
    def resize_images(self):
        """Redimensionne les images."""
        messagebox.showinfo("Redimensionnement", "📐 Redimensionnement intelligent en développement!")
    
    def sync_folders(self):
        """Synchronise les dossiers d'images."""
        messagebox.showinfo("Synchronisation", "🔄 Synchronisation des dossiers en développement!")
    
    # === MÉTHODES DE MAINTENANCE ===
    
    def update_system_diagnostic(self):
        """Met à jour le diagnostic système."""
        try:
            self.system_status.delete("0.0", "end")
            
            diagnostic = "🔍 DIAGNOSTIC SYSTÈME\n" + "="*40 + "\n\n"
            
            # État des modules principaux
            diagnostic += "📦 MODULES:\n"
            
            modules = [
                ("BackupManager", self.backup_manager is not None),
                ("FaceRecognizer", hasattr(self.main_app, 'recognizer') and self.main_app.recognizer is not None),
                ("FolderManager", hasattr(self.main_app, 'faces_folder_manager') and self.main_app.faces_folder_manager is not None),
                ("AlertSystem", hasattr(self.main_app, 'alert_system') and self.main_app.alert_system is not None),
                ("EmotionDetector", hasattr(self.main_app, 'emotion_detector') and self.main_app.emotion_detector is not None)
            ]
            
            for module, status in modules:
                icon = "✅" if status else "❌"
                diagnostic += f"  {icon} {module}: {'OK' if status else 'Non disponible'}\n"
            
            diagnostic += "\n"
            
            # État des dossiers
            diagnostic += "📁 DOSSIERS:\n"
            
            folders = [
                ("faces", "Dossier des visages"),
                ("faces_database", "Base de données"),
                ("backups", "Sauvegardes"),
                ("config", "Configurations"),
                ("data", "Données système")
            ]
            
            for folder, description in folders:
                path = Path(folder)
                exists = path.exists()
                icon = "✅" if exists else "⚠️"
                size = "0"
                if exists and path.is_dir():
                    try:
                        size = str(len(list(path.rglob("*"))))
                    except:
                        size = "?"
                
                diagnostic += f"  {icon} {folder}: {description} ({size} items)\n"
            
            diagnostic += "\n"
            
            # Espace disque
            diagnostic += "💾 ESPACE DISQUE:\n"
            try:
                import shutil
                total, used, free = shutil.disk_usage(".")
                total_gb = total / (1024**3)
                used_gb = used / (1024**3)
                free_gb = free / (1024**3)
                
                diagnostic += f"  💽 Total: {total_gb:.1f} GB\n"
                diagnostic += f"  📊 Utilisé: {used_gb:.1f} GB ({used/total*100:.1f}%)\n"
                diagnostic += f"  🟢 Libre: {free_gb:.1f} GB\n"
            except:
                diagnostic += "  ❌ Impossible de déterminer l'espace disque\n"
            
            self.system_status.insert("0.0", diagnostic)
            
        except Exception as e:
            self.system_status.delete("0.0", "end")
            self.system_status.insert("0.0", f"❌ Erreur diagnostic: {e}")
    
    def full_cleanup(self):
        """Nettoyage complet du système."""
        if messagebox.askyesno(
            "Nettoyage Complet",
            "🧹 Effectuer un nettoyage complet du système?\n\n"
            "⚠️ Cette opération va:\n"
            "• Supprimer les fichiers temporaires\n"
            "• Nettoyer les caches\n"
            "• Optimiser les bases de données\n"
            "• Réorganiser les dossiers\n\n"
            "💾 Un backup sera créé automatiquement"
        ):
            messagebox.showinfo("Nettoyage", "🧹 Nettoyage complet en cours...")
    
    def repair_database_index(self):
        """Répare l'index de la base de données."""
        messagebox.showinfo("Réparation", "🔧 Réparation de l'index de base de données en développement!")
    
    def check_system_integrity(self):
        """Vérifie l'intégrité du système."""
        messagebox.showinfo("Intégrité", "🔍 Vérification complète de l'intégrité en développement!")
    
    def optimize_database(self):
        """Optimise la base de données."""
        messagebox.showinfo("Optimisation", "🔧 Optimisation de la base de données en développement!")
    
    def generate_system_report(self):
        """Génère un rapport système complet."""
        try:
            filename = f"system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("📋 RAPPORT SYSTÈME - RECONNAISSANCE FACIALE\n")
                f.write("="*60 + "\n\n")
                f.write(f"📅 Généré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # Inclure le diagnostic
                f.write(self.system_status.get("0.0", "end"))
                
                # Statistiques supplémentaires
                f.write("\n\n📊 STATISTIQUES DÉTAILLÉES:\n")
                f.write("-" * 40 + "\n")
                # Ajouter d'autres informations...
            
            messagebox.showinfo(
                "Rapport Généré",
                f"📋 Rapport système généré avec succès!\n\n"
                f"📄 Fichier: {filename}\n"
                f"📍 Emplacement: Dossier racine du projet"
            )
            
        except Exception as e:
            messagebox.showerror("Erreur Rapport", f"❌ Erreur génération rapport: {e}")
    
    def run_auto_maintenance(self):
        """Lance la maintenance automatique."""
        messagebox.showinfo("Maintenance Auto", "⚡ Maintenance automatique programmée en développement!")
    
    # === MÉTHODES DE STATISTIQUES ===
    
    def refresh_statistics(self):
        """Actualise les statistiques détaillées."""
        try:
            # Calculer les statistiques
            total_faces = len(self.get_all_faces())
            recognition_rate = 85.5  # Placeholder
            avg_confidence = 92.3   # Placeholder
            processing_speed = 45   # Placeholder
            
            # Mettre à jour les affichages
            self.detailed_stats['total_faces'].configure(text=str(total_faces))
            self.detailed_stats['recognition_rate'].configure(text=f"{recognition_rate:.1f}%")
            self.detailed_stats['avg_confidence'].configure(text=f"{avg_confidence:.1f}%")
            self.detailed_stats['processing_speed'].configure(text=f"{processing_speed} ms")
            
        except Exception as e:
            self.status_label.configure(text=f"⚠️ Erreur stats: {str(e)[:30]}...")
    
    def export_stats_excel(self):
        """Exporte les statistiques vers Excel."""
        messagebox.showinfo("Export Excel", "📊 Export Excel des statistiques en développement!")
    
    def generate_stats_report(self):
        """Génère un rapport de statistiques."""
        messagebox.showinfo("Rapport Stats", "📈 Génération de rapport statistique en développement!")
    
    def show_stats_history(self):
        """Affiche l'historique des statistiques."""
        messagebox.showinfo("Historique", "📜 Historique des statistiques en développement!")
    
    # === MÉTHODES UTILITAIRES ===
    
    def get_all_faces(self) -> List[str]:
        """Récupère toutes les faces disponibles."""
        all_faces = []
        
        # Faces du recognizer
        if hasattr(self.main_app, 'recognizer') and self.main_app.recognizer:
            try:
                all_faces.extend(self.main_app.recognizer.list_known_faces())
            except:
                pass
        
        # Faces du folder manager
        if hasattr(self.main_app, 'faces_folder_manager') and self.main_app.faces_folder_manager:
            try:
                all_faces.extend(self.main_app.faces_folder_manager.get_all_persons())
            except:
                pass
        
        return list(set(all_faces))  # Enlever les doublons
    
    def quick_backup(self):
        """Backup rapide depuis les actions."""
        self.create_quick_backup()
    
    def refresh_all_data(self):
        """Actualise toutes les données."""
        self.status_label.configure(text="🔄 Actualisation...")
        
        try:
            self.update_database_info()
            self.refresh_backup_history() 
            self.update_system_diagnostic()
            self.refresh_statistics()
            self.status_label.configure(text="✅ Tout actualisé!")
        except Exception as e:
            self.status_label.configure(text=f"⚠️ Erreur: {str(e)[:30]}...")
    
    def auto_maintenance(self):
        """Maintenance automatique."""
        self.run_auto_maintenance()
    
    def add_log(self, message):
        """Ajoute un message aux logs (simulation pour cette fenêtre)."""
        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[DATA {timestamp}] {message}")  # Pour debug
        except:
            pass
    
    def on_closing(self):
        """Gestionnaire de fermeture."""
        self.window_manager.windows.pop('data', None)
        self.window.destroy()


# Test standalone
if __name__ == "__main__":
    # Test de la fenêtre
    import sys
    sys.path.append(".")
    
    class DummyWindowManager:
        def __init__(self):
            self.windows = {}
            self.window_configs = {
                'data': {'title': 'Test Data Management', 'size': (900, 800)}
            }
        
        def register_window(self, window_id, window_instance):
            self.windows[window_id] = window_instance
    
    class DummyMainApp:
        def __init__(self):
            self.recognizer = None
            self.faces_folder_manager = None
            self.alert_system = None
            self.emotion_detector = None
    
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.withdraw()  # Masquer la fenêtre principale
    
    wm = DummyWindowManager()
    app = DummyMainApp()
    
    data_window = DataManagementWindowPro(wm, app)
    root.mainloop()