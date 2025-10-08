#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Fenêtre de configuration professionnelle avec intégration complète du ConfigManager.
Interface avancée pour tous les paramètres de l'application.

Author: Hopper Cerly
Date: 2025-10-08
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from src.config_manager import ConfigManager, AppConfig
from typing import Dict, Any, Optional
import tkinter as tk


class SettingsWindowPro:
    """Fenêtre de configuration professionnelle avec ConfigManager intégré."""
    
    def __init__(self, window_manager, main_app):
        self.window_manager = window_manager
        self.main_app = main_app
        
        # Initialiser le ConfigManager
        self.config_manager = ConfigManager()
        self.current_config = self.config_manager.config
        
        # Variables pour les widgets
        self.widgets = {}
        self.variables = {}
        
        # Créer la fenêtre
        config = window_manager.window_configs['settings']
        self.window = ctk.CTkToplevel()
        self.window.title(config['title'])
        self.window.geometry("800x700")  # Plus grande pour plus d'options
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        window_manager.register_window('settings', self.window)
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface utilisateur complète."""
        
        # === HEADER ===
        header_frame = ctk.CTkFrame(self.window)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title = ctk.CTkLabel(
            header_frame,
            text="⚙️ CONFIGURATION PROFESSIONNELLE",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(side="left", padx=20, pady=15)
        
        # Profil actuel
        self.profile_label = ctk.CTkLabel(
            header_frame,
            text=f"📋 Profil: {self.config_manager.current_profile}",
            font=ctk.CTkFont(size=12)
        )
        self.profile_label.pack(side="right", padx=20, pady=15)
        
        # === GESTION DES PROFILS ===
        profiles_frame = ctk.CTkFrame(self.window)
        profiles_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            profiles_frame,
            text="👤 GESTION DES PROFILS",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        profiles_controls = ctk.CTkFrame(profiles_frame)
        profiles_controls.pack(fill="x", padx=20, pady=10)
        
        # Sélection de profil
        self.profile_var = ctk.StringVar(value=self.config_manager.current_profile)
        self.profile_combo = ctk.CTkComboBox(
            profiles_controls,
            variable=self.profile_var,
            values=self.config_manager.get_available_profiles(),
            command=self.on_profile_changed
        )
        self.profile_combo.pack(side="left", padx=5)
        
        # Boutons profils
        profile_buttons = [
            ("➕ Nouveau", self.create_profile),
            ("🗑️ Supprimer", self.delete_profile),
            ("📋 Dupliquer", self.duplicate_profile)
        ]
        
        for text, command in profile_buttons:
            ctk.CTkButton(
                profiles_controls,
                text=text,
                width=80,
                command=command
            ).pack(side="left", padx=2)
        
        # === ONGLETS DE CONFIGURATION ===
        self.tabview = ctk.CTkTabview(self.window)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Créer tous les onglets
        self.create_general_tab()
        self.create_camera_tab()
        self.create_recognition_tab()
        self.create_alerts_tab()
        self.create_emotions_tab()
        self.create_ui_tab()
        self.create_backup_tab()
        self.create_performance_tab()
        self.create_security_tab()
        
        # === BOUTONS D'ACTION ===
        actions_frame = ctk.CTkFrame(self.window)
        actions_frame.pack(fill="x", padx=10, pady=10)
        
        # Boutons principaux
        actions_left = ctk.CTkFrame(actions_frame, fg_color="transparent")
        actions_left.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(
            actions_left,
            text="💾 Sauvegarder",
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#28a745",
            hover_color="#218838",
            command=self.save_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            actions_left,
            text="🔄 Recharger",
            height=40,
            command=self.reload_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            actions_left,
            text="↩️ Défaut",
            height=40,
            command=self.reset_to_defaults
        ).pack(side="left", padx=5)
        
        # Boutons import/export
        actions_right = ctk.CTkFrame(actions_frame, fg_color="transparent")
        actions_right.pack(side="right")
        
        ctk.CTkButton(
            actions_right,
            text="📤 Exporter",
            height=40,
            command=self.export_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            actions_right,
            text="📥 Importer",
            height=40,
            command=self.import_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            actions_right,
            text="❌ Fermer",
            height=40,
            fg_color="gray",
            command=self.on_closing
        ).pack(side="left", padx=5)
        
        # Charger les valeurs actuelles
        self.load_config_values()
    
    def create_general_tab(self):
        """Onglet de configuration générale."""
        tab = self.tabview.add("Général")
        
        # Thème
        theme_frame = self.create_section(tab, "🎨 Apparence")
        self.variables['theme'] = ctk.StringVar(value=self.current_config.general.theme)
        ctk.CTkLabel(theme_frame, text="Thème:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ctk.CTkComboBox(
            theme_frame,
            variable=self.variables['theme'],
            values=["dark", "light", "system"]
        ).grid(row=0, column=1, padx=5, pady=5)
        
        # Langue
        ctk.CTkLabel(theme_frame, text="Langue:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.variables['language'] = ctk.StringVar(value=self.current_config.general.language)
        ctk.CTkComboBox(
            theme_frame,
            variable=self.variables['language'],
            values=["fr", "en", "es", "de"]
        ).grid(row=1, column=1, padx=5, pady=5)
        
        # Options générales
        options_frame = self.create_section(tab, "⚙️ Options")
        
        self.variables['auto_save'] = ctk.BooleanVar(value=self.current_config.general.auto_save)
        ctk.CTkCheckBox(
            options_frame,
            text="Sauvegarde automatique",
            variable=self.variables['auto_save']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['check_updates'] = ctk.BooleanVar(value=self.current_config.general.check_updates)
        ctk.CTkCheckBox(
            options_frame,
            text="Vérifier les mises à jour",
            variable=self.variables['check_updates']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Mode de démarrage
        startup_frame = self.create_section(tab, "🚀 Démarrage")
        ctk.CTkLabel(startup_frame, text="Mode par défaut:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.variables['startup_mode'] = ctk.StringVar(value=self.current_config.general.startup_mode)
        ctk.CTkComboBox(
            startup_frame,
            variable=self.variables['startup_mode'],
            values=["detection", "recognition", "emotions", "folder"]
        ).grid(row=0, column=1, padx=5, pady=5)
    
    def create_camera_tab(self):
        """Onglet de configuration caméra."""
        tab = self.tabview.add("Caméra")
        
        # Paramètres caméra
        camera_frame = self.create_section(tab, "📹 Paramètres Caméra")
        
        # Index caméra
        ctk.CTkLabel(camera_frame, text="Index caméra:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.variables['camera_index'] = ctk.IntVar(value=self.current_config.camera.camera_index)
        ctk.CTkEntry(
            camera_frame,
            textvariable=self.variables['camera_index'],
            width=100
        ).grid(row=0, column=1, padx=5, pady=5)
        
        # Résolution
        ctk.CTkLabel(camera_frame, text="Largeur:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.variables['resolution_width'] = ctk.IntVar(value=self.current_config.camera.resolution_width)
        ctk.CTkEntry(
            camera_frame,
            textvariable=self.variables['resolution_width'],
            width=100
        ).grid(row=1, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(camera_frame, text="Hauteur:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.variables['resolution_height'] = ctk.IntVar(value=self.current_config.camera.resolution_height)
        ctk.CTkEntry(
            camera_frame,
            textvariable=self.variables['resolution_height'],
            width=100
        ).grid(row=2, column=1, padx=5, pady=5)
        
        # FPS
        ctk.CTkLabel(camera_frame, text="FPS cible:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.variables['fps_target'] = ctk.IntVar(value=self.current_config.camera.fps_target)
        ctk.CTkEntry(
            camera_frame,
            textvariable=self.variables['fps_target'],
            width=100
        ).grid(row=3, column=1, padx=5, pady=5)
        
        # Réglages image
        image_frame = self.create_section(tab, "🔧 Réglages Image")
        
        # Brightness
        ctk.CTkLabel(image_frame, text="Luminosité:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.variables['brightness'] = ctk.DoubleVar(value=self.current_config.camera.brightness)
        ctk.CTkSlider(
            image_frame,
            from_=0.0,
            to=1.0,
            variable=self.variables['brightness'],
            number_of_steps=100
        ).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # Contraste
        ctk.CTkLabel(image_frame, text="Contraste:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.variables['contrast'] = ctk.DoubleVar(value=self.current_config.camera.contrast)
        ctk.CTkSlider(
            image_frame,
            from_=0.0,
            to=1.0,
            variable=self.variables['contrast'],
            number_of_steps=100
        ).grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        
        # Options
        options_frame = self.create_section(tab, "📐 Options")
        
        self.variables['flip_horizontal'] = ctk.BooleanVar(value=self.current_config.camera.flip_horizontal)
        ctk.CTkCheckBox(
            options_frame,
            text="Miroir horizontal",
            variable=self.variables['flip_horizontal']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['flip_vertical'] = ctk.BooleanVar(value=self.current_config.camera.flip_vertical)
        ctk.CTkCheckBox(
            options_frame,
            text="Miroir vertical",
            variable=self.variables['flip_vertical']
        ).pack(anchor="w", padx=5, pady=2)
    
    def create_recognition_tab(self):
        """Onglet de configuration reconnaissance."""
        tab = self.tabview.add("Reconnaissance")
        
        # Modèle
        model_frame = self.create_section(tab, "🤖 Modèle de Reconnaissance")
        
        ctk.CTkLabel(model_frame, text="Modèle:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.variables['recognition_model'] = ctk.StringVar(value=self.current_config.recognition.recognition_model)
        ctk.CTkComboBox(
            model_frame,
            variable=self.variables['recognition_model'],
            values=["opencv", "face_recognition", "mediapipe"]
        ).grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(model_frame, text="Méthode:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.variables['recognition_method'] = ctk.StringVar(value=self.current_config.recognition.recognition_method)
        ctk.CTkComboBox(
            model_frame,
            variable=self.variables['recognition_method'],
            values=["SIFT", "ORB", "LBPH"]
        ).grid(row=1, column=1, padx=5, pady=5)
        
        # Paramètres
        params_frame = self.create_section(tab, "⚙️ Paramètres")
        
        ctk.CTkLabel(params_frame, text="Seuil confiance:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.variables['confidence_threshold'] = ctk.DoubleVar(value=self.current_config.recognition.confidence_threshold)
        ctk.CTkSlider(
            params_frame,
            from_=0.0,
            to=1.0,
            variable=self.variables['confidence_threshold'],
            number_of_steps=100
        ).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(params_frame, text="Taille min. visage:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.variables['min_face_size'] = ctk.IntVar(value=self.current_config.recognition.min_face_size)
        ctk.CTkEntry(
            params_frame,
            textvariable=self.variables['min_face_size'],
            width=100
        ).grid(row=1, column=1, padx=5, pady=5)
    
    def create_alerts_tab(self):
        """Onglet de configuration des alertes."""
        tab = self.tabview.add("Alertes")
        
        # Sons
        sound_frame = self.create_section(tab, "🔊 Alertes Sonores")
        
        self.variables['enable_sound_alerts'] = ctk.BooleanVar(value=self.current_config.alerts.enable_sound_alerts)
        ctk.CTkCheckBox(
            sound_frame,
            text="Activer les sons",
            variable=self.variables['enable_sound_alerts']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Volume
        ctk.CTkLabel(sound_frame, text="Volume:").pack(anchor="w", padx=5, pady=2)
        self.variables['sound_volume'] = ctk.DoubleVar(value=self.current_config.alerts.sound_volume)
        ctk.CTkSlider(
            sound_frame,
            from_=0.0,
            to=1.0,
            variable=self.variables['sound_volume'],
            number_of_steps=100
        ).pack(fill="x", padx=5, pady=2)
        
        # Types d'alertes
        types_frame = self.create_section(tab, "⚠️ Types d'Alertes")
        
        self.variables['unknown_face_alert'] = ctk.BooleanVar(value=self.current_config.alerts.unknown_face_alert)
        ctk.CTkCheckBox(
            types_frame,
            text="Alerte visage inconnu",
            variable=self.variables['unknown_face_alert']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['known_face_alert'] = ctk.BooleanVar(value=self.current_config.alerts.known_face_alert)
        ctk.CTkCheckBox(
            types_frame,
            text="Alerte visage connu",
            variable=self.variables['known_face_alert']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['target_detection_alert'] = ctk.BooleanVar(value=self.current_config.alerts.target_detection_alert)
        ctk.CTkCheckBox(
            types_frame,
            text="Alerte cible détectée",
            variable=self.variables['target_detection_alert']
        ).pack(anchor="w", padx=5, pady=2)
    
    def create_emotions_tab(self):
        """Onglet de configuration des émotions."""
        tab = self.tabview.add("Émotions")
        
        # Activation
        enable_frame = self.create_section(tab, "😊 Analyse d'Émotions")
        
        self.variables['enable_emotions'] = ctk.BooleanVar(value=self.current_config.emotions.enable_emotions)
        ctk.CTkCheckBox(
            enable_frame,
            text="Activer l'analyse d'émotions",
            variable=self.variables['enable_emotions']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Modèle
        ctk.CTkLabel(enable_frame, text="Modèle:").pack(anchor="w", padx=5, pady=2)
        self.variables['emotion_model'] = ctk.StringVar(value=self.current_config.emotions.emotion_model)
        ctk.CTkComboBox(
            enable_frame,
            variable=self.variables['emotion_model'],
            values=["opencv", "mediapipe", "custom"]
        ).pack(fill="x", padx=5, pady=2)
        
        # Confiance
        ctk.CTkLabel(enable_frame, text="Seuil confiance:").pack(anchor="w", padx=5, pady=2)
        self.variables['emotion_confidence'] = ctk.DoubleVar(value=self.current_config.emotions.emotion_confidence)
        ctk.CTkSlider(
            enable_frame,
            from_=0.0,
            to=1.0,
            variable=self.variables['emotion_confidence'],
            number_of_steps=100
        ).pack(fill="x", padx=5, pady=2)
        
        # Options
        options_frame = self.create_section(tab, "🔧 Options Avancées")
        
        self.variables['show_emotion_confidence'] = ctk.BooleanVar(value=self.current_config.emotions.show_emotion_confidence)
        ctk.CTkCheckBox(
            options_frame,
            text="Afficher confiance",
            variable=self.variables['show_emotion_confidence']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['emotion_smoothing'] = ctk.BooleanVar(value=self.current_config.emotions.emotion_smoothing)
        ctk.CTkCheckBox(
            options_frame,
            text="Lissage temporel",
            variable=self.variables['emotion_smoothing']
        ).pack(anchor="w", padx=5, pady=2)
    
    def create_ui_tab(self):
        """Onglet de configuration interface."""
        tab = self.tabview.add("Interface")
        
        # Fenêtre
        window_frame = self.create_section(tab, "🪟 Fenêtre Principale")
        
        ctk.CTkLabel(window_frame, text="Largeur:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.variables['window_width'] = ctk.IntVar(value=self.current_config.ui.window_width)
        ctk.CTkEntry(
            window_frame,
            textvariable=self.variables['window_width'],
            width=100
        ).grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(window_frame, text="Hauteur:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.variables['window_height'] = ctk.IntVar(value=self.current_config.ui.window_height)
        ctk.CTkEntry(
            window_frame,
            textvariable=self.variables['window_height'],
            width=100
        ).grid(row=1, column=1, padx=5, pady=5)
        
        # Options
        ui_options_frame = self.create_section(tab, "⚙️ Options Interface")
        
        self.variables['show_fps'] = ctk.BooleanVar(value=self.current_config.ui.show_fps)
        ctk.CTkCheckBox(
            ui_options_frame,
            text="Afficher FPS",
            variable=self.variables['show_fps']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['show_detection_stats'] = ctk.BooleanVar(value=self.current_config.ui.show_detection_stats)
        ctk.CTkCheckBox(
            ui_options_frame,
            text="Afficher statistiques",
            variable=self.variables['show_detection_stats']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['always_on_top'] = ctk.BooleanVar(value=self.current_config.ui.always_on_top)
        ctk.CTkCheckBox(
            ui_options_frame,
            text="Toujours au premier plan",
            variable=self.variables['always_on_top']
        ).pack(anchor="w", padx=5, pady=2)
    
    def create_backup_tab(self):
        """Onglet de configuration backup."""
        tab = self.tabview.add("Sauvegarde")
        
        # Auto backup
        auto_frame = self.create_section(tab, "💾 Sauvegarde Automatique")
        
        self.variables['enable_auto_backup'] = ctk.BooleanVar(value=self.current_config.backup.enable_auto_backup)
        ctk.CTkCheckBox(
            auto_frame,
            text="Activer sauvegarde auto",
            variable=self.variables['enable_auto_backup']
        ).pack(anchor="w", padx=5, pady=2)
        
        ctk.CTkLabel(auto_frame, text="Intervalle (heures):").pack(anchor="w", padx=5, pady=2)
        self.variables['backup_interval_hours'] = ctk.IntVar(value=self.current_config.backup.backup_interval_hours)
        ctk.CTkEntry(
            auto_frame,
            textvariable=self.variables['backup_interval_hours'],
            width=100
        ).pack(anchor="w", padx=5, pady=2)
        
        ctk.CTkLabel(auto_frame, text="Max sauvegardes:").pack(anchor="w", padx=5, pady=2)
        self.variables['max_backups'] = ctk.IntVar(value=self.current_config.backup.max_backups)
        ctk.CTkEntry(
            auto_frame,
            textvariable=self.variables['max_backups'],
            width=100
        ).pack(anchor="w", padx=5, pady=2)
        
        # Options
        backup_options_frame = self.create_section(tab, "🔧 Options")
        
        self.variables['compress_backups'] = ctk.BooleanVar(value=self.current_config.backup.compress_backups)
        ctk.CTkCheckBox(
            backup_options_frame,
            text="Compression",
            variable=self.variables['compress_backups']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['include_images_in_backup'] = ctk.BooleanVar(value=self.current_config.backup.include_images_in_backup)
        ctk.CTkCheckBox(
            backup_options_frame,
            text="Inclure les images",
            variable=self.variables['include_images_in_backup']
        ).pack(anchor="w", padx=5, pady=2)
    
    def create_performance_tab(self):
        """Onglet de configuration performance."""
        tab = self.tabview.add("Performance")
        
        # GPU
        gpu_frame = self.create_section(tab, "🚀 Accélération")
        
        self.variables['enable_gpu_acceleration'] = ctk.BooleanVar(value=self.current_config.performance.enable_gpu_acceleration)
        ctk.CTkCheckBox(
            gpu_frame,
            text="Accélération GPU (CUDA)",
            variable=self.variables['enable_gpu_acceleration']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['enable_multithreading'] = ctk.BooleanVar(value=self.current_config.performance.enable_multithreading)
        ctk.CTkCheckBox(
            gpu_frame,
            text="Multi-threading",
            variable=self.variables['enable_multithreading']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Paramètres
        perf_params_frame = self.create_section(tab, "⚙️ Paramètres")
        
        ctk.CTkLabel(perf_params_frame, text="Cœurs CPU max:").pack(anchor="w", padx=5, pady=2)
        self.variables['max_cpu_cores'] = ctk.IntVar(value=self.current_config.performance.max_cpu_cores)
        ctk.CTkEntry(
            perf_params_frame,
            textvariable=self.variables['max_cpu_cores'],
            width=100
        ).pack(anchor="w", padx=5, pady=2)
        
        ctk.CTkLabel(perf_params_frame, text="Limite mémoire (MB):").pack(anchor="w", padx=5, pady=2)
        self.variables['memory_limit_mb'] = ctk.IntVar(value=self.current_config.performance.memory_limit_mb)
        ctk.CTkEntry(
            perf_params_frame,
            textvariable=self.variables['memory_limit_mb'],
            width=100
        ).pack(anchor="w", padx=5, pady=2)
    
    def create_security_tab(self):
        """Onglet de configuration sécurité."""
        tab = self.tabview.add("Sécurité")
        
        # Chiffrement
        security_frame = self.create_section(tab, "🔒 Protection des Données")
        
        self.variables['encrypt_face_data'] = ctk.BooleanVar(value=self.current_config.security.encrypt_face_data)
        ctk.CTkCheckBox(
            security_frame,
            text="Chiffrer les données de visages",
            variable=self.variables['encrypt_face_data']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['audit_logs'] = ctk.BooleanVar(value=self.current_config.security.audit_logs)
        ctk.CTkCheckBox(
            security_frame,
            text="Logs d'audit",
            variable=self.variables['audit_logs']
        ).pack(anchor="w", padx=5, pady=2)
        
        self.variables['secure_mode'] = ctk.BooleanVar(value=self.current_config.security.secure_mode)
        ctk.CTkCheckBox(
            security_frame,
            text="Mode sécurisé",
            variable=self.variables['secure_mode']
        ).pack(anchor="w", padx=5, pady=2)
        
        # Rétention
        retention_frame = self.create_section(tab, "🗂️ Rétention des Données")
        
        ctk.CTkLabel(retention_frame, text="Rétention (jours):").pack(anchor="w", padx=5, pady=2)
        self.variables['data_retention_days'] = ctk.IntVar(value=self.current_config.security.data_retention_days)
        ctk.CTkEntry(
            retention_frame,
            textvariable=self.variables['data_retention_days'],
            width=100
        ).pack(anchor="w", padx=5, pady=2)
    
    def create_section(self, parent, title: str) -> ctk.CTkFrame:
        """Crée une section avec titre dans un onglet."""
        section_frame = ctk.CTkFrame(parent)
        section_frame.pack(fill="x", padx=10, pady=5)
        
        title_label = ctk.CTkLabel(
            section_frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(pady=5)
        
        content_frame = ctk.CTkFrame(section_frame)
        content_frame.pack(fill="x", padx=10, pady=5)
        content_frame.grid_columnconfigure(1, weight=1)
        
        return content_frame
    
    def load_config_values(self):
        """Charge les valeurs de configuration dans l'interface."""
        # Les valeurs sont déjà chargées lors de la création des widgets
        pass
    
    def save_config(self):
        """Sauvegarde la configuration depuis l'interface."""
        try:
            # Mise à jour de la configuration avec les valeurs de l'interface
            self.update_config_from_ui()
            
            # Sauvegarder
            success = self.config_manager.save_config()
            
            if success:
                messagebox.showinfo(
                    "Configuration Sauvegardée",
                    f"✅ Configuration sauvegardée avec succès!\n\n"
                    f"📋 Profil: {self.config_manager.current_profile}\n"
                    f"📅 Modifié: {self.config_manager.config.modified_at[:19]}"
                )
                
                # Appliquer les changements à l'application principale si possible
                self.apply_config_to_main_app()
            else:
                messagebox.showerror("Erreur", "❌ Erreur lors de la sauvegarde!")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"💥 Erreur: {e}")
    
    def update_config_from_ui(self):
        """Met à jour la configuration avec les valeurs de l'interface."""
        # Général
        self.config_manager.config.general.theme = self.variables['theme'].get()
        self.config_manager.config.general.language = self.variables['language'].get()
        self.config_manager.config.general.auto_save = self.variables['auto_save'].get()
        self.config_manager.config.general.check_updates = self.variables['check_updates'].get()
        self.config_manager.config.general.startup_mode = self.variables['startup_mode'].get()
        
        # Caméra
        self.config_manager.config.camera.camera_index = self.variables['camera_index'].get()
        self.config_manager.config.camera.resolution_width = self.variables['resolution_width'].get()
        self.config_manager.config.camera.resolution_height = self.variables['resolution_height'].get()
        self.config_manager.config.camera.fps_target = self.variables['fps_target'].get()
        self.config_manager.config.camera.brightness = self.variables['brightness'].get()
        self.config_manager.config.camera.contrast = self.variables['contrast'].get()
        self.config_manager.config.camera.flip_horizontal = self.variables['flip_horizontal'].get()
        self.config_manager.config.camera.flip_vertical = self.variables['flip_vertical'].get()
        
        # Reconnaissance
        self.config_manager.config.recognition.recognition_model = self.variables['recognition_model'].get()
        self.config_manager.config.recognition.recognition_method = self.variables['recognition_method'].get()
        self.config_manager.config.recognition.confidence_threshold = self.variables['confidence_threshold'].get()
        self.config_manager.config.recognition.min_face_size = self.variables['min_face_size'].get()
        
        # Alertes
        self.config_manager.config.alerts.enable_sound_alerts = self.variables['enable_sound_alerts'].get()
        self.config_manager.config.alerts.sound_volume = self.variables['sound_volume'].get()
        self.config_manager.config.alerts.unknown_face_alert = self.variables['unknown_face_alert'].get()
        self.config_manager.config.alerts.known_face_alert = self.variables['known_face_alert'].get()
        self.config_manager.config.alerts.target_detection_alert = self.variables['target_detection_alert'].get()
        
        # Émotions
        self.config_manager.config.emotions.enable_emotions = self.variables['enable_emotions'].get()
        self.config_manager.config.emotions.emotion_model = self.variables['emotion_model'].get()
        self.config_manager.config.emotions.emotion_confidence = self.variables['emotion_confidence'].get()
        self.config_manager.config.emotions.show_emotion_confidence = self.variables['show_emotion_confidence'].get()
        self.config_manager.config.emotions.emotion_smoothing = self.variables['emotion_smoothing'].get()
        
        # Interface
        self.config_manager.config.ui.window_width = self.variables['window_width'].get()
        self.config_manager.config.ui.window_height = self.variables['window_height'].get()
        self.config_manager.config.ui.show_fps = self.variables['show_fps'].get()
        self.config_manager.config.ui.show_detection_stats = self.variables['show_detection_stats'].get()
        self.config_manager.config.ui.always_on_top = self.variables['always_on_top'].get()
        
        # Backup
        self.config_manager.config.backup.enable_auto_backup = self.variables['enable_auto_backup'].get()
        self.config_manager.config.backup.backup_interval_hours = self.variables['backup_interval_hours'].get()
        self.config_manager.config.backup.max_backups = self.variables['max_backups'].get()
        self.config_manager.config.backup.compress_backups = self.variables['compress_backups'].get()
        self.config_manager.config.backup.include_images_in_backup = self.variables['include_images_in_backup'].get()
        
        # Performance
        self.config_manager.config.performance.enable_gpu_acceleration = self.variables['enable_gpu_acceleration'].get()
        self.config_manager.config.performance.enable_multithreading = self.variables['enable_multithreading'].get()
        self.config_manager.config.performance.max_cpu_cores = self.variables['max_cpu_cores'].get()
        self.config_manager.config.performance.memory_limit_mb = self.variables['memory_limit_mb'].get()
        
        # Sécurité
        self.config_manager.config.security.encrypt_face_data = self.variables['encrypt_face_data'].get()
        self.config_manager.config.security.audit_logs = self.variables['audit_logs'].get()
        self.config_manager.config.security.secure_mode = self.variables['secure_mode'].get()
        self.config_manager.config.security.data_retention_days = self.variables['data_retention_days'].get()
    
    def apply_config_to_main_app(self):
        """Applique la configuration à l'application principale."""
        if hasattr(self.main_app, 'emotions_enabled'):
            self.main_app.emotions_enabled = self.config_manager.config.emotions.enable_emotions
        
        # Autres applications de configuration peuvent être ajoutées ici
    
    def reload_config(self):
        """Recharge la configuration depuis le fichier."""
        try:
            self.config_manager.load_config()
            self.refresh_ui()
            messagebox.showinfo("Configuration", "🔄 Configuration rechargée!")
        except Exception as e:
            messagebox.showerror("Erreur", f"💥 Erreur rechargement: {e}")
    
    def reset_to_defaults(self):
        """Remet la configuration aux valeurs par défaut."""
        if messagebox.askyesno(
            "Confirmation",
            "⚠️ Remettre TOUTE la configuration aux valeurs par défaut?\n\n"
            "Cette action est irréversible!"
        ):
            try:
                self.config_manager.reset_to_defaults()
                self.refresh_ui()
                messagebox.showinfo("Reset", "↩️ Configuration remise par défaut!")
            except Exception as e:
                messagebox.showerror("Erreur", f"💥 Erreur reset: {e}")
    
    def refresh_ui(self):
        """Met à jour l'interface avec les valeurs actuelles."""
        self.current_config = self.config_manager.config
        # Ici nous devrions recharger toutes les variables, mais pour simplifier,
        # on ferme et rouvre la fenêtre
        self.on_closing()
        # Note: Dans une vraie implémentation, on mettrait à jour toutes les variables
    
    def export_config(self):
        """Exporte la configuration vers un fichier."""
        file_path = filedialog.asksaveasfilename(
            title="Exporter Configuration",
            defaultextension=".yaml",
            filetypes=[("YAML files", "*.yaml"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                success = self.config_manager.export_config(file_path)
                if success:
                    messagebox.showinfo(
                        "Export Réussi",
                        f"📤 Configuration exportée vers:\n{file_path}"
                    )
                else:
                    messagebox.showerror("Erreur", "❌ Échec de l'export!")
            except Exception as e:
                messagebox.showerror("Erreur", f"💥 Erreur export: {e}")
    
    def import_config(self):
        """Importe une configuration depuis un fichier."""
        file_path = filedialog.askopenfilename(
            title="Importer Configuration",
            filetypes=[("YAML files", "*.yaml"), ("All files", "*.*")]
        )
        
        if file_path:
            if messagebox.askyesno(
                "Confirmation Import",
                f"⚠️ Importer la configuration depuis:\n{file_path}\n\n"
                "Cela écrasera la configuration actuelle!\n"
                "Une sauvegarde sera créée automatiquement."
            ):
                try:
                    success = self.config_manager.import_config(file_path)
                    if success:
                        self.refresh_ui()
                        messagebox.showinfo(
                            "Import Réussi",
                            f"📥 Configuration importée depuis:\n{file_path}"
                        )
                    else:
                        messagebox.showerror("Erreur", "❌ Échec de l'import!")
                except Exception as e:
                    messagebox.showerror("Erreur", f"💥 Erreur import: {e}")
    
    def on_profile_changed(self, profile_name: str):
        """Gestionnaire de changement de profil."""
        if profile_name != self.config_manager.current_profile:
            if messagebox.askyesno(
                "Changement de Profil",
                f"🔄 Basculer vers le profil '{profile_name}'?\n\n"
                "Les modifications non sauvegardées seront perdues."
            ):
                try:
                    success = self.config_manager.switch_profile(profile_name)
                    if success:
                        self.refresh_ui()
                        messagebox.showinfo("Profil", f"✅ Profil changé: {profile_name}")
                    else:
                        messagebox.showerror("Erreur", "❌ Échec changement profil!")
                        # Remettre l'ancien profil dans le combo
                        self.profile_var.set(self.config_manager.current_profile)
                except Exception as e:
                    messagebox.showerror("Erreur", f"💥 Erreur profil: {e}")
                    self.profile_var.set(self.config_manager.current_profile)
            else:
                # Annuler le changement
                self.profile_var.set(self.config_manager.current_profile)
    
    def create_profile(self):
        """Crée un nouveau profil."""
        import tkinter.simpledialog as simpledialog
        
        profile_name = simpledialog.askstring(
            "Nouveau Profil",
            "📋 Nom du nouveau profil:"
        )
        
        if profile_name:
            description = simpledialog.askstring(
                "Description",
                f"📝 Description pour '{profile_name}'\n(optionnel):"
            ) or ""
            
            try:
                success = self.config_manager.create_profile(profile_name, description)
                if success:
                    # Mettre à jour la liste des profils
                    profiles = self.config_manager.get_available_profiles()
                    self.profile_combo.configure(values=profiles)
                    messagebox.showinfo("Profil Créé", f"✅ Profil '{profile_name}' créé!")
                else:
                    messagebox.showerror("Erreur", f"❌ Impossible de créer le profil '{profile_name}'")
            except Exception as e:
                messagebox.showerror("Erreur", f"💥 Erreur création profil: {e}")
    
    def delete_profile(self):
        """Supprime le profil actuel."""
        current_profile = self.config_manager.current_profile
        
        if current_profile == "default":
            messagebox.showwarning(
                "Profil Protégé",
                "⚠️ Impossible de supprimer le profil par défaut!"
            )
            return
        
        if messagebox.askyesno(
            "Supprimer Profil",
            f"🗑️ Supprimer le profil '{current_profile}'?\n\n"
            "Cette action est définitive!"
        ):
            try:
                success = self.config_manager.delete_profile(current_profile)
                if success:
                    # Mettre à jour la liste
                    profiles = self.config_manager.get_available_profiles()
                    self.profile_combo.configure(values=profiles)
                    self.profile_var.set(self.config_manager.current_profile)
                    self.refresh_ui()
                    messagebox.showinfo("Profil Supprimé", f"🗑️ Profil '{current_profile}' supprimé!")
                else:
                    messagebox.showerror("Erreur", f"❌ Impossible de supprimer '{current_profile}'")
            except Exception as e:
                messagebox.showerror("Erreur", f"💥 Erreur suppression: {e}")
    
    def duplicate_profile(self):
        """Duplique le profil actuel."""
        import tkinter.simpledialog as simpledialog
        
        current_profile = self.config_manager.current_profile
        new_name = simpledialog.askstring(
            "Dupliquer Profil",
            f"📋 Nouveau nom pour la copie de '{current_profile}':"
        )
        
        if new_name:
            try:
                success = self.config_manager.create_profile(
                    new_name,
                    f"Copie de {current_profile}",
                    copy_from=current_profile
                )
                if success:
                    profiles = self.config_manager.get_available_profiles()
                    self.profile_combo.configure(values=profiles)
                    messagebox.showinfo("Profil Dupliqué", f"📋 Profil '{new_name}' créé!")
                else:
                    messagebox.showerror("Erreur", f"❌ Impossible de dupliquer vers '{new_name}'")
            except Exception as e:
                messagebox.showerror("Erreur", f"💥 Erreur duplication: {e}")
    
    def on_closing(self):
        """Gestionnaire de fermeture."""
        self.window_manager.windows.pop('settings', None)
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
                'settings': {'title': 'Test Settings', 'size': (800, 700)}
            }
        
        def register_window(self, window_id, window_instance):
            self.windows[window_id] = window_instance
    
    class DummyMainApp:
        def __init__(self):
            self.emotions_enabled = False
    
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.withdraw()  # Masquer la fenêtre principale
    
    wm = DummyWindowManager()
    app = DummyMainApp()
    
    settings = SettingsWindowPro(wm, app)
    root.mainloop()