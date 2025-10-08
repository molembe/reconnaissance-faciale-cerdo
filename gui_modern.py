#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Interface graphique moderne pour l'application de reconnaissance faciale Cerdo.
Utilise CustomTkinter pour un design élégant et moderne compatible Windows 11.

Author: Hopper Cerly
Date: 2025-09-27
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import cv2
import numpy as np
from PIL import Image, ImageTk
import threading
import sys
import os
from pathlib import Path
import time

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from face_detector import FaceDetector
from face_recognizer_offline import FaceRecognizerOffline
from alert_system import AlertSystem
from emotion_detector import EmotionDetector
from faces_folder_manager import FacesFolderManager
from utils import get_camera_list, create_directories

# Configuration de l'apparence
ctk.set_appearance_mode("dark")  # "dark" ou "light"
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"


class FacialRecognitionApp:
    """Application principale avec interface graphique moderne."""
    
    def __init__(self):
        """Initialise l'application."""
        self.window = ctk.CTk()
        self.window.title("🎭 Reconnaissance Faciale Cerdo - Version GUI")
        self.window.geometry("1200x800")
        self.window.resizable(True, True)
        
        # Variables
        self.camera_active = False
        self.cap = None
        self.detector = None
        self.recognizer = None
        self.alert_system = None
        self.emotion_detector = None
        self.faces_folder_manager = None
        self.current_mode = "detection"  # "detection" ou "recognition"
        
        # Nouvelles fonctionnalités (activables/désactivables)
        self.emotions_enabled = False
        self.emotions_enhanced = False
        self.folder_mode_enabled = False
        
        # Statistiques de reconnaissance
        self.recognition_stats = {
            "recognized": 0,
            "unknown": 0,
            "unique_people": set()
        }
        
        # Fonctionnalité de traquage de visage spécifique
        self.target_tracking_enabled = False
        self.target_person = None
        self.target_detection_count = 0
        self.target_last_seen = None
        
        # Interface
        self.setup_ui()
        
        # Initialiser les composants de reconnaissance
        self.init_recognition_components()
        
        # Démarrer le thread de mise à jour de la caméra
        self.update_thread_running = False
        
    def setup_ui(self):
        """Configure l'interface utilisateur."""
        # Configuration de la grille principale
        self.window.grid_columnconfigure(1, weight=1)
        self.window.grid_rowconfigure(0, weight=1)
        
        # Panel latéral (sidebar)
        self.create_sidebar()
        
        # Panel principal
        self.create_main_panel()
        
        # Panel d'informations (bas)
        self.create_info_panel()
        
    def create_sidebar(self):
        """Crée le panneau latéral avec les contrôles."""
        self.sidebar_frame = ctk.CTkFrame(self.window, width=280, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="🎭 Reconnaissance\nFaciale Cerdo",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("gray10", "gray90")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # Statut
        self.status_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="📱 Status: Prêt",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.grid(row=1, column=0, padx=20, pady=10)
        
        # Boutons principaux
        self.camera_button = ctk.CTkButton(
            self.sidebar_frame,
            text="📹 Démarrer Caméra",
            command=self.toggle_camera,
            height=35,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.camera_button.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        # Sélecteur de mode
        self.mode_label = ctk.CTkLabel(self.sidebar_frame, text="Mode:", font=ctk.CTkFont(size=14, weight="bold"))
        self.mode_label.grid(row=3, column=0, padx=20, pady=(20, 5), sticky="w")
        
        self.mode_var = ctk.StringVar(value="detection")
        self.mode_detection = ctk.CTkRadioButton(
            self.sidebar_frame,
            text="🔍 Détection simple",
            variable=self.mode_var,
            value="detection",
            command=self.change_mode
        )
        self.mode_detection.grid(row=4, column=0, padx=20, pady=5, sticky="w")
        
        self.mode_recognition = ctk.CTkRadioButton(
            self.sidebar_frame,
            text="🔊 Reconnaissance + Sons",
            variable=self.mode_var,
            value="recognition",
            command=self.change_mode
        )
        self.mode_recognition.grid(row=5, column=0, padx=20, pady=5, sticky="w")
        
        # Nouveau mode avec émotions
        self.mode_emotions = ctk.CTkRadioButton(
            self.sidebar_frame,
            text="😊 Reconnaissance + Émotions",
            variable=self.mode_var,
            value="recognition_emotions",
            command=self.change_mode
        )
        self.mode_emotions.grid(row=6, column=0, padx=20, pady=5, sticky="w")
        
        # Mode dossier offline
        self.mode_folder = ctk.CTkRadioButton(
            self.sidebar_frame,
            text="📁 Mode Dossier Offline",
            variable=self.mode_var,
            value="folder_offline",
            command=self.change_mode
        )
        self.mode_folder.grid(row=7, column=0, padx=20, pady=5, sticky="w")
        
        # Séparateur
        self.separator = ctk.CTkFrame(self.sidebar_frame, height=2)
        self.separator.grid(row=8, column=0, padx=20, pady=20, sticky="ew")
        
        # === SECTION FONCTIONNALITÉS AVANCÉES ===
        self.advanced_section_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="🚀 FONCTIONNALITÉS AVANCÉES", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#FF6B35", "#FF8C42")
        )
        self.advanced_section_label.grid(row=9, column=0, padx=20, pady=(15, 8), sticky="ew")
        
        # Bouton activation émotions
        self.toggle_emotions_button = ctk.CTkButton(
            self.sidebar_frame,
            text="❌ Émotions OFF",
            command=self.toggle_emotions,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="gray",
            hover_color="#555555"
        )
        self.toggle_emotions_button.grid(row=10, column=0, padx=20, pady=5, sticky="ew")
        
        # Bouton actualisation dossier
        self.refresh_folder_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🔄 Actualiser Dossier",
            command=self.refresh_faces_folder,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#2E8B57",
            hover_color="#3CB371"
        )
        self.refresh_folder_button.grid(row=11, column=0, padx=20, pady=5, sticky="ew")
        
        # Bouton vérification visuelle
        self.visual_verification_button = ctk.CTkButton(
            self.sidebar_frame,
            text="❌ Vérification OFF",
            command=self.toggle_visual_verification,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="gray",
            hover_color="#555555"
        )
        self.visual_verification_button.grid(row=12, column=0, padx=20, pady=5, sticky="ew")
        
        # Bouton traquage de visage spécifique
        self.target_tracking_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🎯 CHOISIR CIBLE",
            command=self.select_target_person,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#8A2BE2",
            hover_color="#9932CC"
        )
        self.target_tracking_button.grid(row=13, column=0, padx=20, pady=5, sticky="ew")
        
        # === SECTION AJOUTER DES VISAGES ===
        self.add_section_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="👥 AJOUTER DES VISAGES", 
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#FF6B35", "#FF8C42")
        )
        self.add_section_label.grid(row=14, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        # 1. Ajouter UNE image depuis votre ordinateur
        self.add_single_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🖼️ CHOISIR 1 PHOTO\n(depuis mon PC)",
            command=self.add_face_dialog,
            height=45,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#228B22",
            hover_color="#32CD32",
            corner_radius=8
        )
        self.add_single_button.grid(row=15, column=0, padx=20, pady=8, sticky="ew")
        
        # 2. Capturer depuis la caméra EN DIRECT
        self.capture_live_button = ctk.CTkButton(
            self.sidebar_frame,
            text="📹 CAPTURER EN DIRECT\n(avec ma caméra)",
            command=self.capture_face_dialog,
            height=45,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#FF4500",
            hover_color="#FF6347",
            corner_radius=8
        )
        self.capture_live_button.grid(row=16, column=0, padx=20, pady=8, sticky="ew")
        
        # 3. Ajouter PLUSIEURS images d'un dossier
        self.add_multiple_button = ctk.CTkButton(
            self.sidebar_frame,
            text="📁 AJOUTER UN DOSSIER\n(plusieurs photos)",
            command=self.add_folder_dialog,
            height=45,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#4169E1",
            hover_color="#6495ED",
            corner_radius=8
        )
        self.add_multiple_button.grid(row=17, column=0, padx=20, pady=8, sticky="ew")
        
        # === SECTION GESTION ===
        self.manage_section_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="⚙️ GESTION & INFOS", 
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#9370DB", "#BA55D3")
        )
        self.manage_section_label.grid(row=18, column=0, padx=20, pady=(25, 10), sticky="ew")
        
        self.list_faces_button = ctk.CTkButton(
            self.sidebar_frame,
            text="👥 VOIR MES VISAGES",
            command=self.show_faces_dialog,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#9370DB",
            hover_color="#BA55D3"
        )
        self.list_faces_button.grid(row=19, column=0, padx=20, pady=5, sticky="ew")
        
        # Bouton pour voir toutes les images des bases
        self.view_all_images_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🖼️ TOUTES LES IMAGES",
            command=self.show_all_images_dialog,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#FF69B4",
            hover_color="#FF1493"
        )
        self.view_all_images_button.grid(row=20, column=0, padx=20, pady=5, sticky="ew")
        
        # Bouton entraînement depuis dossier
        self.train_folder_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🎓 ENTRAÎNER DOSSIER",
            command=self.train_from_folder_dialog,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#FFA500",
            hover_color="#FF8C00"
        )
        self.train_folder_button.grid(row=21, column=0, padx=20, pady=5, sticky="ew")
        
        self.alerts_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🔊 STATISTIQUES SONS",
            command=self.show_alerts_dialog,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#8B4513",
            hover_color="#CD853F"
        )
        self.alerts_button.grid(row=22, column=0, padx=20, pady=5, sticky="ew")
        
        # === SECTION DANGER ===
        self.danger_section_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="⚠️ ZONE DANGEREUSE", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#DC143C", "#FF6347")
        )
        self.danger_section_label.grid(row=23, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.clear_db_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🗑️ EFFACER TOUT",
            command=self.clear_database_dialog,
            height=32,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#DC143C",
            hover_color="#B22222",
            text_color="white"
        )
        self.clear_db_button.grid(row=24, column=0, padx=20, pady=5, sticky="ew")
        
        # === SECTION INFOS ===
        self.system_button = ctk.CTkButton(
            self.sidebar_frame,
            text="💻 INFOS SYSTÈME",
            command=self.show_system_info,
            height=30,
            font=ctk.CTkFont(size=11),
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray80", "gray20")
        )
        self.system_button.grid(row=25, column=0, padx=20, pady=5, sticky="ew")
        
        # Switch d'apparence
        self.appearance_mode_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="🎨 Thème:", 
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        self.appearance_mode_label.grid(row=26, column=0, padx=20, pady=(15, 5), sticky="ew")
        
        self.appearance_mode_optionmenu = ctk.CTkOptionMenu(
            self.sidebar_frame,
            values=["🌙 Dark", "☀️ Light", "🖻️ System"],
            command=self.change_appearance_mode_event,
            font=ctk.CTkFont(size=11)
        )
        self.appearance_mode_optionmenu.grid(row=27, column=0, padx=20, pady=(5, 20), sticky="ew")
        
    def create_main_panel(self):
        """Crée le panneau principal avec l'affichage vidéo et le panneau de vérification."""
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.grid(row=0, column=1, padx=(20, 20), pady=(20, 10), sticky="nsew")
        
        # Configuration des colonnes : vidéo (principale) et vérification (secondaire)
        self.main_frame.grid_columnconfigure(0, weight=3)  # Vidéo prend 75%
        self.main_frame.grid_columnconfigure(1, weight=1)  # Vérification prend 25%
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Zone d'affichage vidéo (principale)
        self.video_frame = ctk.CTkFrame(self.main_frame)
        self.video_frame.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="nsew")
        self.video_frame.grid_columnconfigure(0, weight=1)
        self.video_frame.grid_rowconfigure(0, weight=1)
        
        # Label pour la vidéo
        self.video_label = ctk.CTkLabel(
            self.video_frame,
            text="📹 Appuyez sur 'Démarrer Caméra' pour commencer\n\n🎯 Mode détection: Détection simple\n🔊 Mode reconnaissance: Avec alertes sonores\n\n💡 Utilisez '📸 Capturer Visage' pour ajouter\ninstantanément depuis la caméra\n\n🔊 Sons différenciés:\n• Visage connu: Bip court et aigu\n• Visage inconnu: Bip long et grave",
            font=ctk.CTkFont(size=14),
            text_color="gray50"
        )
        self.video_label.grid(row=0, column=0, padx=20, pady=20)
        
        # Panneau de vérification visuelle (droite)
        self.verification_frame = ctk.CTkFrame(self.main_frame)
        self.verification_frame.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="nsew")
        self.verification_frame.grid_columnconfigure(0, weight=1)
        self.verification_frame.grid_rowconfigure(1, weight=1)
        
        # Titre du panneau de vérification
        self.verification_title = ctk.CTkLabel(
            self.verification_frame,
            text="🔍 VÉRIFICATION VISUELLE",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#FF6B35", "#FF8C42")
        )
        self.verification_title.grid(row=0, column=0, padx=15, pady=(15, 10), sticky="ew")
        
        # Zone de vérification (scrollable)
        self.verification_scrollable = ctk.CTkScrollableFrame(
            self.verification_frame,
            label_text="Images de référence",
            label_font=ctk.CTkFont(size=12, weight="bold")
        )
        self.verification_scrollable.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        
        # Initialiser le panneau de vérification comme invisible
        self.verification_frame.grid_remove()
        self.visual_verification_enabled = False
        
    def create_info_panel(self):
        """Crée le panneau d'informations en bas."""
        self.info_frame = ctk.CTkFrame(self.window, height=100)
        self.info_frame.grid(row=1, column=1, padx=(20, 20), pady=(10, 20), sticky="ew")
        self.info_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Statistiques
        self.faces_detected_label = ctk.CTkLabel(
            self.info_frame,
            text="🎯 Visages détectés: 0",
            font=ctk.CTkFont(size=14)
        )
        self.faces_detected_label.grid(row=0, column=0, padx=20, pady=10)
        
        self.known_faces_label = ctk.CTkLabel(
            self.info_frame,
            text="🧠 Visages connus: 0",
            font=ctk.CTkFont(size=14)
        )
        self.known_faces_label.grid(row=0, column=1, padx=20, pady=10)
        
        self.fps_label = ctk.CTkLabel(
            self.info_frame,
            text="⚡ FPS: 0",
            font=ctk.CTkFont(size=14)
        )
        self.fps_label.grid(row=0, column=2, padx=20, pady=10)
        
    def init_recognition_components(self):
        """Initialise les composants de reconnaissance faciale."""
        try:
            create_directories("data")
            self.detector = FaceDetector()
            self.recognizer = FaceRecognizerOffline()
            self.alert_system = AlertSystem()
            self.emotion_detector = EmotionDetector()  # Initialiser le détecteur d'émotions
            self.faces_folder_manager = FacesFolderManager()  # Gestionnaire de dossier offline
            
            self.update_status("✅ Composants initialisés")
            self.update_known_faces_count()
            
        except Exception as e:
            self.update_status(f"❌ Erreur: {str(e)}")
            messagebox.showerror("Erreur", f"Impossible d'initialiser les composants:\n{str(e)}")
    
    def update_status(self, status):
        """Met à jour le statut affiché."""
        self.status_label.configure(text=f"📱 Status: {status}")
        self.window.update()
    
    def update_known_faces_count(self):
        """Met à jour le nombre de visages connus."""
        if self.current_mode == "folder_offline":
            if self.faces_folder_manager:
                stats = self.faces_folder_manager.get_statistics()
                count = stats['persons_count']
                self.known_faces_label.configure(text=f"📁 Dossier: {count} personnes")
            else:
                self.known_faces_label.configure(text="📁 Dossier: non chargé")
        else:
            if self.recognizer:
                count = len(self.recognizer.list_known_faces())
                self.known_faces_label.configure(text=f"🧠 Visages connus: {count}")
    
    def change_mode(self):
        """Change le mode de fonctionnement."""
        self.current_mode = self.mode_var.get()
        
        if self.current_mode == "detection":
            mode_text = "🔍 Détection"
        elif self.current_mode == "recognition":
            mode_text = "🧠 Reconnaissance"
        elif self.current_mode == "recognition_emotions":
            mode_text = "😊 Reconnaissance + Émotions"
        else:  # folder_offline
            mode_text = "📁 Mode Dossier Offline"
        
        if self.current_mode in ["recognition", "recognition_emotions"] and len(self.recognizer.list_known_faces()) == 0:
            messagebox.showwarning(
                "Avertissement", 
                "Aucun visage dans la base de données!\nAjoutez d'abord des visages pour utiliser la reconnaissance."
            )
            self.mode_var.set("detection")
            self.current_mode = "detection"
            return
        
        if self.current_mode == "folder_offline" and len(self.faces_folder_manager.get_all_persons()) == 0:
            messagebox.showwarning(
                "Avertissement", 
                "Aucun visage dans le dossier faces_database/!\n\n📁 Créez des dossiers avec des photos pour chaque personne\n🔄 Puis cliquez 'Actualiser Dossier'"
            )
            self.mode_var.set("detection")
            self.current_mode = "detection"
            return
            
        self.update_status(f"Mode: {mode_text}")
        self.update_known_faces_count()  # Mettre à jour l'affichage des visages connus selon le mode
    
    def toggle_emotions(self):
        """Active/désactive l'analyse d'émotions."""
        self.emotions_enabled = not self.emotions_enabled
        status = "activée" if self.emotions_enabled else "désactivée"
        
        # Mettre à jour le texte du bouton
        text = "✅ Émotions ON" if self.emotions_enabled else "❌ Émotions OFF"
        color = "green" if self.emotions_enabled else "gray"
        
        self.toggle_emotions_button.configure(text=text, fg_color=color)
        self.update_status(f"Analyse d'émotions {status}")
        
        messagebox.showinfo(
            "Analyse d'émotions",
            f"🎭 Analyse d'émotions {status}!\n\n"
            f"{'✅ Les émotions seront détectées et affichées' if self.emotions_enabled else '❌ Seule la reconnaissance faciale sera active'}"
        )
    
    def refresh_faces_folder(self):
        """Actualise la base de données de dossier offline."""
        try:
            if self.faces_folder_manager:
                self.faces_folder_manager.refresh_database()
                stats = self.faces_folder_manager.get_statistics()
                
                messagebox.showinfo(
                    "Dossier actualisé",
                    f"🔄 Base de données actualisée!\n\n"
                    f"👥 Personnes: {stats['persons_count']}\n"
                    f"🖼️ Images totales: {stats['total_images']}\n"
                    f"⏱️ Temps de chargement: {stats['load_time']:.2f}s\n\n"
                    f"📁 Dossier: faces_database/"
                )
                
                self.update_status(f"🔄 {stats['persons_count']} personnes chargées")
                
                # Mettre à jour le compteur de visages connus
                if hasattr(self, 'known_faces_label'):
                    self.known_faces_label.configure(
                        text=f"📁 Dossier: {stats['persons_count']} personnes"
                    )
            else:
                messagebox.showerror("Erreur", "Gestionnaire de dossier non initialisé")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'actualisation:\n{str(e)}")
            self.update_status("❌ Erreur actualisation")
    
    def toggle_visual_verification(self):
        """Active/désactive la vérification visuelle."""
        self.visual_verification_enabled = not self.visual_verification_enabled
        status = "activée" if self.visual_verification_enabled else "désactivée"
        
        # Mettre à jour le texte du bouton
        text = "✅ Vérification ON" if self.visual_verification_enabled else "❌ Vérification OFF"
        color = "green" if self.visual_verification_enabled else "gray"
        
        self.visual_verification_button.configure(text=text, fg_color=color)
        
        # Montrer/cacher le panneau de vérification
        if self.visual_verification_enabled:
            self.verification_frame.grid()
            # Ajuster les colonnes pour faire de la place
            self.main_frame.grid_columnconfigure(0, weight=2)  # Réduire l'éspace vidéo
            self.main_frame.grid_columnconfigure(1, weight=1)  # Montrer le panneau
        else:
            self.verification_frame.grid_remove()
            # Restaurer la taille complète pour la vidéo
            self.main_frame.grid_columnconfigure(0, weight=1)
            self.main_frame.grid_columnconfigure(1, weight=0)
        
        self.update_status(f"Vérification visuelle {status}")
        
        verification_message = "\u2705 Les images de référence seront affichées \u00e0 droite" if self.visual_verification_enabled else "\u274c Seule la vidéo sera visible"
        messagebox.showinfo(
            "Vérification Visuelle",
            f"🔍 Vérification visuelle {status}!\n\n{verification_message}"
        )
    
    def update_verification_panel(self, detected_name, confidence, similarity=None):
        """Met à jour le panneau de vérification avec les images de référence."""
        if not self.visual_verification_enabled:
            return
        
        # Nettoyer le panneau précédent
        for widget in self.verification_scrollable.winfo_children():
            widget.destroy()
        
        if detected_name == "Inconnu":
            # Afficher un message pour visage inconnu
            unknown_label = ctk.CTkLabel(
                self.verification_scrollable,
                text="❌ VISAGE INCONNU\n\n🔍 Aucune correspondance\ntrouvée dans la base",
                font=ctk.CTkFont(size=12),
                text_color="red"
            )
            unknown_label.pack(pady=20)
            return
        
        # Afficher les informations de reconnaissance
        info_text = f"🎯 RECONNU\n\n👤 {detected_name}\n"
        if similarity is not None:
            info_text += f"🔍 Similarité: {similarity:.1f}%"
        else:
            info_text += f"🎯 Confiance: {confidence:.1f}%"
        
        info_label = ctk.CTkLabel(
            self.verification_scrollable,
            text=info_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="green"
        )
        info_label.pack(pady=(10, 20))
        
        # Obtenir les images de référence
        reference_images = self.get_reference_images(detected_name)
        
        if reference_images:
            separator_text = "─" * 20 + "\n🖼️ Images de Référence"
            separator = ctk.CTkLabel(
                self.verification_scrollable,
                text=separator_text,
                font=ctk.CTkFont(size=11, weight="bold")
            )
            separator.pack(pady=(0, 10))
            
            # Afficher chaque image de référence
            for i, img_path in enumerate(reference_images[:5]):  # Max 5 images
                try:
                    self.display_reference_image(img_path, i + 1)
                except Exception as e:
                    print(f"Erreur affichage image {img_path}: {e}")
        else:
            no_images_label = ctk.CTkLabel(
                self.verification_scrollable,
                text="⚠️ Aucune image de référence\ndisponible",
                font=ctk.CTkFont(size=11),
                text_color="orange"
            )
            no_images_label.pack(pady=10)
    
    def get_reference_images(self, person_name):
        """Récupère les images de référence pour une personne."""
        reference_images = []
        
        # 1. Chercher dans faces_database (mode dossier)
        if self.current_mode == "folder_offline" and self.faces_folder_manager:
            person_images = self.faces_folder_manager.get_person_images_paths(person_name)
            reference_images.extend(person_images)
        
        # 2. Chercher dans data/known_faces (mode classique)
        elif self.current_mode in ["recognition", "recognition_emotions"]:
            from pathlib import Path
            known_faces_dir = Path("data/known_faces")
            if known_faces_dir.exists():
                # Pour les modes classiques, récupérer les images associées à la personne
                # depuis la base de données du recognizer
                if self.recognizer and hasattr(self.recognizer, 'get_person_images'):
                    person_images = self.recognizer.get_person_images(person_name)
                    reference_images.extend(person_images)
                else:
                    # Fallback: chercher par nom de fichier
                    for img_file in known_faces_dir.iterdir():
                        if (img_file.is_file() and 
                            img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']):
                            # Ajouter toutes les images pour l'instant (on peut filtrer plus tard)
                            reference_images.append(str(img_file))
        
        return reference_images
    
    def display_reference_image(self, image_path, index):
        """Affiche une image de référence dans le panneau de vérification."""
        try:
            from PIL import Image, ImageTk
            import os
            
            # Créer un frame pour cette image
            img_frame = ctk.CTkFrame(self.verification_scrollable)
            img_frame.pack(pady=5, padx=10, fill="x")
            
            # Charger et redimensionner l'image
            img = Image.open(image_path)
            # Redimensionner pour s'adapter au panneau (largeur max 200px)
            img.thumbnail((200, 150), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            # Label pour l'image
            img_label = ctk.CTkLabel(
                img_frame,
                image=photo,
                text=""
            )
            img_label.image = photo  # Garder une référence
            img_label.pack(pady=10)
            
            # Informations sur l'image
            filename = os.path.basename(image_path)
            size_mb = os.path.getsize(image_path) / (1024 * 1024)
            
            info_text = f"🖼️ {index}. {filename[:20]}{'...' if len(filename) > 20 else ''}\n📄 {size_mb:.1f} MB"
            
            info_label = ctk.CTkLabel(
                img_frame,
                text=info_text,
                font=ctk.CTkFont(size=10),
                text_color="gray"
            )
            info_label.pack(pady=(0, 10))
            
        except Exception as e:
            # Afficher une erreur si l'image ne peut pas être chargée
            error_frame = ctk.CTkFrame(self.verification_scrollable)
            error_frame.pack(pady=5, padx=10, fill="x")
            
            error_label = ctk.CTkLabel(
                error_frame,
                text=f"❌ Erreur image {index}\n{os.path.basename(image_path)}",
                font=ctk.CTkFont(size=10),
                text_color="red"
            )
            error_label.pack(pady=10)
    
    def show_all_images_dialog(self):
        """Affiche toutes les images des bases de données dans une fenêtre."""
        # Créer la fenêtre de visualisation
        images_window = ctk.CTkToplevel(self.window)
        images_window.title("🖼️ Toutes les Images - Base de Données")
        images_window.geometry("900x700")
        images_window.grab_set()
        
        # Configuration de la grille
        images_window.grid_columnconfigure(0, weight=1)
        images_window.grid_rowconfigure(1, weight=1)
        
        # Titre et informations
        title_frame = ctk.CTkFrame(images_window)
        title_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="🖼️ TOUTES LES IMAGES DES BASES DE DONNÉES",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#FF6B35", "#FF8C42")
        )
        title_label.pack(pady=15)
        
        # Onglets pour les différentes bases
        tabview = ctk.CTkTabview(images_window)
        tabview.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Onglet 1: Base classique (data/known_faces)
        tab_classic = tabview.add("🖺 Base Classique")
        self._populate_classic_images_tab(tab_classic)
        
        # Onglet 2: Base dossier (faces_database)
        tab_folder = tabview.add("📁 Base Dossier")
        self._populate_folder_images_tab(tab_folder)
        
        # Onglet 3: Images inconnues (data/alerts/unknown_faces)
        tab_unknown = tabview.add("❓ Visages Inconnus")
        self._populate_unknown_images_tab(tab_unknown)
    
    def _populate_classic_images_tab(self, parent_tab):
        """Remplit l'onglet avec les images de la base classique."""
        from pathlib import Path
        
        # Frame scrollable pour les images
        scrollable_frame = ctk.CTkScrollableFrame(
            parent_tab,
            label_text="Images de data/known_faces",
            label_font=ctk.CTkFont(size=14, weight="bold")
        )
        scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        known_faces_dir = Path("data/known_faces")
        if not known_faces_dir.exists():
            no_images_label = ctk.CTkLabel(
                scrollable_frame,
                text="⚠️ Aucune image trouvée dans data/known_faces",
                font=ctk.CTkFont(size=14),
                text_color="orange"
            )
            no_images_label.pack(pady=50)
            return
        
        # Compter et lister les images
        images = []
        for img_file in known_faces_dir.iterdir():
            if (img_file.is_file() and 
                img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']):
                images.append(img_file)
        
        if not images:
            no_images_label = ctk.CTkLabel(
                scrollable_frame,
                text="⚠️ Aucune image valide trouvée",
                font=ctk.CTkFont(size=14),
                text_color="orange"
            )
            no_images_label.pack(pady=50)
            return
        
        # Afficher les statistiques
        total_size = sum(img.stat().st_size for img in images) / (1024 * 1024)
        stats_label = ctk.CTkLabel(
            scrollable_frame,
            text=f"📈 {len(images)} images | {total_size:.1f} MB au total",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="green"
        )
        stats_label.pack(pady=(0, 20))
        
        # Afficher les images en grille
        self._display_images_grid(scrollable_frame, images, "Base Classique")
    
    def _populate_folder_images_tab(self, parent_tab):
        """Remplit l'onglet avec les images de la base dossier."""
        from pathlib import Path
        
        # Frame scrollable pour les images
        scrollable_frame = ctk.CTkScrollableFrame(
            parent_tab,
            label_text="Images de faces_database/",
            label_font=ctk.CTkFont(size=14, weight="bold")
        )
        scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        faces_db_dir = Path("faces_database")
        if not faces_db_dir.exists():
            no_folder_label = ctk.CTkLabel(
                scrollable_frame,
                text="⚠️ Dossier faces_database/ non trouvé",
                font=ctk.CTkFont(size=14),
                text_color="orange"
            )
            no_folder_label.pack(pady=50)
            return
        
        # Parcourir chaque personne
        total_images = 0
        total_size = 0
        
        for person_dir in faces_db_dir.iterdir():
            if person_dir.is_dir() and not person_dir.name.startswith('.'):
                person_name = person_dir.name
                
                # Récupérer les images de cette personne
                person_images = []
                for img_file in person_dir.iterdir():
                    if (img_file.is_file() and 
                        img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']):
                        person_images.append(img_file)
                        total_size += img_file.stat().st_size
                
                if person_images:
                    total_images += len(person_images)
                    
                    # Créer une section pour cette personne
                    person_frame = ctk.CTkFrame(scrollable_frame)
                    person_frame.pack(fill="x", padx=10, pady=10)
                    
                    person_title = ctk.CTkLabel(
                        person_frame,
                        text=f"👤 {person_name} ({len(person_images)} images)",
                        font=ctk.CTkFont(size=16, weight="bold"),
                        text_color="blue"
                    )
                    person_title.pack(pady=(10, 5))
                    
                    # Afficher les images de cette personne
                    self._display_images_grid(person_frame, person_images[:6], f"Dossier {person_name}")
        
        # Afficher les statistiques globales
        total_size_mb = total_size / (1024 * 1024)
        if total_images > 0:
            stats_label = ctk.CTkLabel(
                scrollable_frame,
                text=f"📈 {total_images} images au total | {total_size_mb:.1f} MB",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="green"
            )
            stats_label.pack(pady=(0, 20), side="top")
        else:
            no_images_label = ctk.CTkLabel(
                scrollable_frame,
                text="⚠️ Aucune image trouvée dans les dossiers",
                font=ctk.CTkFont(size=14),
                text_color="orange"
            )
            no_images_label.pack(pady=50)
    
    def _populate_unknown_images_tab(self, parent_tab):
        """Remplit l'onglet avec les visages inconnus détectés."""
        from pathlib import Path
        import glob
        
        # Frame scrollable pour les images
        scrollable_frame = ctk.CTkScrollableFrame(
            parent_tab,
            label_text="Visages inconnus détectés",
            label_font=ctk.CTkFont(size=14, weight="bold")
        )
        scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Chercher toutes les images inconnues
        unknown_pattern = "data/alerts/unknown_faces/**/*.jpg"
        unknown_images = glob.glob(unknown_pattern, recursive=True)
        
        if not unknown_images:
            no_unknown_label = ctk.CTkLabel(
                scrollable_frame,
                text="✅ Aucun visage inconnu détecté\n(C'est une bonne chose!)",
                font=ctk.CTkFont(size=14),
                text_color="green"
            )
            no_unknown_label.pack(pady=50)
            return
        
        # Trier par date (plus récent en premier)
        unknown_images.sort(key=lambda x: Path(x).stat().st_mtime, reverse=True)
        
        # Afficher les statistiques
        total_size = sum(Path(img).stat().st_size for img in unknown_images) / (1024 * 1024)
        stats_label = ctk.CTkLabel(
            scrollable_frame,
            text=f"🚨 {len(unknown_images)} visages inconnus | {total_size:.1f} MB",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="red"
        )
        stats_label.pack(pady=(0, 20))
        
        # Afficher les images (limiter à 20 plus récentes)
        recent_images = [Path(img) for img in unknown_images[:20]]
        self._display_images_grid(scrollable_frame, recent_images, "Visages Inconnus")
        
        if len(unknown_images) > 20:
            more_label = ctk.CTkLabel(
                scrollable_frame,
                text=f"... et {len(unknown_images) - 20} autres images plus anciennes",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            more_label.pack(pady=10)
    
    def _display_images_grid(self, parent, images, category):
        """Affiche une grille d'images dans un conteneur."""
        if not images:
            return
        
        # Créer un frame pour la grille
        grid_frame = ctk.CTkFrame(parent)
        grid_frame.pack(fill="x", padx=10, pady=10)
        
        # Configurer la grille (3 colonnes)
        for i in range(3):
            grid_frame.grid_columnconfigure(i, weight=1)
        
        # Afficher les images (max 6 par catégorie)
        max_display = min(6, len(images))
        for i, img_path in enumerate(images[:max_display]):
            row = i // 3
            col = i % 3
            
            try:
                self._create_image_widget(grid_frame, img_path, row, col, category)
            except Exception as e:
                print(f"Erreur affichage image {img_path}: {e}")
                # Créer un widget d'erreur
                error_widget = ctk.CTkLabel(
                    grid_frame,
                    text=f"❌ Erreur\n{Path(img_path).name[:15]}...",
                    width=150,
                    height=120,
                    fg_color="red"
                )
                error_widget.grid(row=row, column=col, padx=5, pady=5)
        
        if len(images) > max_display:
            more_info = ctk.CTkLabel(
                grid_frame,
                text=f"... et {len(images) - max_display} autres images",
                font=ctk.CTkFont(size=10),
                text_color="gray"
            )
            more_info.grid(row=(max_display // 3) + 1, column=0, columnspan=3, pady=5)
    
    def _create_image_widget(self, parent, img_path, row, col, category):
        """Crée un widget d'image individuel."""
        from PIL import Image, ImageTk
        import os
        
        # Frame pour cette image
        img_frame = ctk.CTkFrame(parent)
        img_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        try:
            # Charger et redimensionner l'image
            img = Image.open(img_path)
            img.thumbnail((120, 100), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            # Label pour l'image
            img_label = ctk.CTkLabel(
                img_frame,
                image=photo,
                text=""
            )
            img_label.image = photo  # Garder référence
            img_label.pack(pady=(10, 5))
            
            # Informations sur le fichier
            filename = os.path.basename(str(img_path))
            file_size = os.path.getsize(img_path) / 1024  # En KB
            
            info_text = f"{filename[:15]}{'...' if len(filename) > 15 else ''}\n{file_size:.1f} KB"
            
            info_label = ctk.CTkLabel(
                img_frame,
                text=info_text,
                font=ctk.CTkFont(size=9),
                text_color="gray"
            )
            info_label.pack(pady=(0, 10))
            
        except Exception as e:
            # Widget d'erreur si impossible de charger
            error_label = ctk.CTkLabel(
                img_frame,
                text=f"❌ Erreur de chargement\n{os.path.basename(str(img_path))[:15]}...",
                width=150,
                height=120,
                text_color="red"
            )
            error_label.pack(pady=10)
    
    def select_target_person(self):
        """Ouvre un dialogue pour sélectionner la personne à traquer."""
        # Générer la liste de toutes les personnes disponibles
        all_persons = []
        
        # Ajouter les personnes de la base classique
        if self.recognizer:
            known_faces = self.recognizer.list_known_faces()
            all_persons.extend(known_faces)
        
        # Ajouter les personnes du mode dossier
        if self.faces_folder_manager:
            folder_persons = self.faces_folder_manager.get_all_persons()
            all_persons.extend(folder_persons)
        
        # Enlever les doublons
        all_persons = list(set(all_persons))
        all_persons.sort()
        
        if not all_persons:
            messagebox.showwarning(
                "Aucune personne",
                "🎯 Aucune personne disponible pour le traquage!\n\n"
                "\u2022 Ajoutez d'abord des visages dans la base de données\n"
                "\u2022 Ou configurez le mode dossier avec des photos"
            )
            return
        
        # Créer la fenêtre de sélection
        target_window = ctk.CTkToplevel(self.window)
        target_window.title("🎯 Sélection de Cible - Traquage")
        target_window.geometry("500x600")
        target_window.grab_set()
        
        # Titre
        title_label = ctk.CTkLabel(
            target_window,
            text="🎯 CHOISIR UNE PERSONNE À TRAQUER",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=("#8A2BE2", "#9932CC")
        )
        title_label.pack(pady=20)
        
        # Status actuel
        current_status = "Aucune cible" if not self.target_person else f"Cible actuelle: {self.target_person}"
        status_label = ctk.CTkLabel(
            target_window,
            text=f"Status: {current_status}",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        status_label.pack(pady=(0, 20))
        
        # Liste des personnes
        persons_frame = ctk.CTkScrollableFrame(
            target_window,
            height=350,
            label_text=f"Personnes disponibles ({len(all_persons)})"
        )
        persons_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Variable pour la sélection
        selected_person = ctk.StringVar()
        
        # Créer les radio buttons pour chaque personne
        for person in all_persons:
            person_frame = ctk.CTkFrame(persons_frame)
            person_frame.pack(fill="x", padx=10, pady=5)
            
            # Radio button
            radio = ctk.CTkRadioButton(
                person_frame,
                text=f"👤 {person}",
                variable=selected_person,
                value=person,
                font=ctk.CTkFont(size=14)
            )
            radio.pack(side="left", padx=15, pady=10)
            
            # Informations sur la personne
            info_text = ""
            
            # Vérifier si dans la base classique
            if person in (self.recognizer.list_known_faces() if self.recognizer else []):
                info_text += "[Base classique] "
            
            # Vérifier si dans le dossier
            if person in (self.faces_folder_manager.get_all_persons() if self.faces_folder_manager else []):
                info_text += "[Mode dossier] "
            
            if info_text:
                info_label = ctk.CTkLabel(
                    person_frame,
                    text=info_text,
                    font=ctk.CTkFont(size=10),
                    text_color="gray"
                )
                info_label.pack(side="right", padx=15, pady=10)
        
        # Boutons d'action
        buttons_frame = ctk.CTkFrame(target_window)
        buttons_frame.pack(pady=20, fill="x", padx=20)
        
        def activate_tracking():
            if not selected_person.get():
                messagebox.showwarning("Sélection requise", "Veuillez sélectionner une personne à traquer.")
                return
            
            self.target_person = selected_person.get()
            self.target_tracking_enabled = True
            self.target_detection_count = 0
            self.target_last_seen = None
            
            # Mettre à jour le bouton
            self.target_tracking_button.configure(
                text=f"🎯 CIBLE: {self.target_person[:10]}{'...' if len(self.target_person) > 10 else ''}",
                fg_color="#32CD32",
                hover_color="#228B22"
            )
            
            target_window.destroy()
            
            messagebox.showinfo(
                "Traquage Activé",
                f"🎯 Traquage activé pour: {self.target_person}\n\n"
                f"✅ L'application signalera chaque détection\n"
                f"🔊 Sons spéciaux pour cette personne\n"
                f"📊 Statistiques détaillées disponibles"
            )
            
            self.update_status(f"Traquage actif: {self.target_person}")
        
        def stop_tracking():
            self.target_person = None
            self.target_tracking_enabled = False
            self.target_detection_count = 0
            self.target_last_seen = None
            
            # Remettre le bouton original
            self.target_tracking_button.configure(
                text="🎯 CHOISIR CIBLE",
                fg_color="#8A2BE2",
                hover_color="#9932CC"
            )
            
            target_window.destroy()
            
            messagebox.showinfo(
                "Traquage Désactivé",
                "🚫 Traquage désactivé\n\n"
                "🔕 Retour au mode de reconnaissance normal"
            )
            
            self.update_status("Traquage désactivé")
        
        # Boutons
        activate_btn = ctk.CTkButton(
            buttons_frame,
            text="✅ ACTIVER TRAQUAGE",
            command=activate_tracking,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#32CD32",
            hover_color="#228B22"
        )
        activate_btn.pack(side="left", padx=10, pady=10)
        
        if self.target_tracking_enabled:
            stop_btn = ctk.CTkButton(
                buttons_frame,
                text="🚫 STOPPER TRAQUAGE",
                command=stop_tracking,
                height=40,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color="#FF4500",
                hover_color="#FF6347"
            )
            stop_btn.pack(side="left", padx=10, pady=10)
        
        cancel_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ ANNULER",
            command=target_window.destroy,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="gray",
            hover_color="#555555"
        )
        cancel_btn.pack(side="right", padx=10, pady=10)
    
    def handle_target_detection(self, detected_name):
        """Gère la détection de la personne ciblée."""
        if not self.target_tracking_enabled or not self.target_person:
            return
        
        if detected_name == self.target_person:
            import datetime
            self.target_detection_count += 1
            self.target_last_seen = datetime.datetime.now()
            
            # Son spécial pour la cible
            if self.alert_system:
                self.alert_system.play_target_detection_sound()
            
            # Notification visuelle
            self.update_status(f"🎯 CIBLE DÉTECTÉE: {detected_name} (#{self.target_detection_count})")
            
            # Log de la détection
            print(f"\n🎯 TRAQUAGE: {detected_name} détecté (à {self.target_last_seen.strftime('%H:%M:%S')})")
            print(f"   Détections totales: {self.target_detection_count}")
    
    def toggle_camera(self):
        """Active/désactive la caméra."""
        if not self.camera_active:
            self.start_camera()
        else:
            self.stop_camera()
    
    def start_camera(self):
        """Démarre la caméra."""
        cameras = get_camera_list()
        
        if not cameras:
            messagebox.showerror("Erreur", "Aucune caméra détectée!")
            return
        
        try:
            self.cap = cv2.VideoCapture(cameras[0])
            if not self.cap.isOpened():
                raise RuntimeError("Impossible d'ouvrir la caméra")
            
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            self.camera_active = True
            self.update_thread_running = True
            self.camera_button.configure(text="⏹️ Arrêter Caméra", fg_color="red", hover_color="darkred")
            self.update_status("📹 Caméra active")
            
            # Démarrer le thread de mise à jour
            self.update_thread = threading.Thread(target=self.update_video_feed, daemon=True)
            self.update_thread.start()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de démarrer la caméra:\n{str(e)}")
            self.update_status("❌ Erreur caméra")
    
    def stop_camera(self):
        """Arrête la caméra."""
        self.camera_active = False
        self.update_thread_running = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.camera_button.configure(text="📹 Démarrer Caméra", fg_color="#1f538d", hover_color="#14375e")
        self.update_status("⏹️ Caméra arrêtée")
        
        # Réinitialiser l'affichage
        self.video_label.configure(
            image=None,
            text="📹 Appuyez sur 'Démarrer Caméra' pour commencer\n\n🎯 Mode détection: Détection simple\n🔊 Mode reconnaissance: Avec alertes sonores\n\n💡 Utilisez '📸 Capturer Visage' pour ajouter\ninstantanément depuis la caméra\n\n🔊 Sons différenciés:\n• Visage connu: Bip court et aigu\n• Visage inconnu: Bip long et grave"
        )
    
    def update_video_feed(self):
        """Met à jour le flux vidéo (thread séparé)."""
        fps_counter = 0
        fps_start_time = time.time()
        
        while self.update_thread_running and self.camera_active:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                # Traitement de l'image
                if self.current_mode == "detection":
                    processed_frame, face_count = self.process_detection(frame)
                elif self.current_mode == "recognition":
                    processed_frame, face_count = self.process_recognition(frame)
                elif self.current_mode == "recognition_emotions":
                    processed_frame, face_count = self.process_recognition_with_emotions(frame)
                else:  # folder_offline
                    processed_frame, face_count = self.process_folder_offline(frame)
                
                # Convertir pour affichage
                display_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                display_frame = cv2.resize(display_frame, (640, 480))
                
                image = Image.fromarray(display_frame)
                photo = ImageTk.PhotoImage(image)
                
                # Mettre à jour l'interface (thread-safe)
                self.window.after(0, lambda p=photo, c=face_count: self.update_video_display(p, c))
                
                # Calcul FPS
                fps_counter += 1
                if fps_counter % 30 == 0:  # Mise à jour FPS toutes les 30 frames
                    fps = 30 / (time.time() - fps_start_time)
                    self.window.after(0, lambda f=fps: self.fps_label.configure(text=f"⚡ FPS: {f:.1f}"))
                    fps_start_time = time.time()
                
                # Petite pause pour éviter la surcharge
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                print(f"Erreur dans update_video_feed: {e}")
                break
    
    def update_video_display(self, photo, face_count):
        """Met à jour l'affichage vidéo (thread principal)."""
        self.video_label.configure(image=photo, text="")
        self.video_label.image = photo  # Garder une référence
        self.faces_detected_label.configure(text=f"🎯 Visages détectés: {face_count}")
    
    def process_detection(self, frame):
        """Traite une frame en mode détection."""
        faces = self.detector.detect_faces_in_frame(frame)
        processed_frame = self.detector.draw_faces_on_image(frame, faces)
        return processed_frame, len(faces)
    
    def process_recognition(self, frame):
        """Traite une frame en mode reconnaissance avec alertes sonores."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.detector.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        processed_frame = frame.copy()
        face_count = len(faces)
        
        for (x, y, w, h) in faces:
            # Extraire et reconnaître le visage
            face_image = frame[y:y+h, x:x+w]
            name, confidence = self.recognizer.recognize_face(face_image)
            
            # Déclencher les alertes sonores
            if name == "Inconnu":
                # Alerte pour visage inconnu + sauvegarde
                self.alert_system.on_unknown_face_detected(
                    face_image, frame, confidence, (x, y, w, h)
                )
                color = (0, 0, 255)  # Rouge pour inconnu
            else:
                # Alerte pour visage connu
                self.alert_system.on_known_face_detected(
                    name, confidence, face_image, (x, y, w, h)
                )
                color = (0, 255, 0)  # Vert pour connu
            
            # Mettre à jour la vérification visuelle (si activée)
            self.window.after(0, lambda: self.update_verification_panel(name, confidence))
            
            # Gérer la détection de cible si activée
            if name != "Inconnu":
                self.handle_target_detection(name)
            
            # Dessiner le rectangle
            cv2.rectangle(processed_frame, (x, y), (x+w, y+h), color, 2)
            
            # Ajouter le label
            label = f"{name} ({confidence:.2f})"
            cv2.putText(processed_frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return processed_frame, face_count
    
    def process_recognition_with_emotions(self, frame):
        """Traite une frame en mode reconnaissance avec analyse d'émotions."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.detector.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        processed_frame = frame.copy()
        face_count = len(faces)
        
        for (x, y, w, h) in faces:
            # Extraire le visage
            face_image = frame[y:y+h, x:x+w]
            
            # Reconnaissance faciale
            name, confidence = self.recognizer.recognize_face(face_image)
            
            # Analyse d'émotions si activée
            emotion_text = ""
            if self.emotions_enabled and self.emotion_detector:
                try:
                    emotion_result = self.emotion_detector.detect_emotion(face_image, (x, y, w, h))
                    if emotion_result.get('analysis_success', False):
                        emotion = emotion_result.get('emotion', 'unknown')
                        emoji = emotion_result.get('emoji', '❓')
                        emotion_confidence = emotion_result.get('confidence', 0.0)
                        emotion_text = f" {emoji} {emotion.title()}"
                        
                        # Utiliser la couleur spécifique à l'émotion
                        emotion_color = self.emotion_detector.get_emotion_color(emotion)
                    else:
                        emotion_text = " ❓ ?"
                        emotion_color = (128, 128, 128)
                except Exception as e:
                    emotion_text = " ❌ Err"
                    emotion_color = (64, 64, 64)
            
            # Déclencher les alertes sonores
            if name == "Inconnu":
                # Alerte pour visage inconnu + sauvegarde
                self.alert_system.on_unknown_face_detected(
                    face_image, frame, confidence, (x, y, w, h)
                )
                color = (0, 0, 255)  # Rouge pour inconnu
            else:
                # Alerte pour visage connu
                self.alert_system.on_known_face_detected(
                    name, confidence, face_image, (x, y, w, h)
                )
                color = (0, 255, 0)  # Vert pour connu
            
            # Mettre à jour la vérification visuelle (si activée)
            self.window.after(0, lambda: self.update_verification_panel(name, confidence))
            
            # Gérer la détection de cible si activée
            if name != "Inconnu":
                self.handle_target_detection(name)
            
            # Si émotions activées, utiliser la couleur de l'émotion pour le cadre
            if self.emotions_enabled and 'emotion_color' in locals():
                color = emotion_color
            
            # Dessiner le rectangle
            cv2.rectangle(processed_frame, (x, y), (x+w, y+h), color, 2)
            
            # Ajouter le label avec émotion
            label = f"{name} ({confidence:.2f}){emotion_text}"
            
            # Adapter la position du texte selon sa longueur
            text_y = y - 10 if y > 30 else y + h + 20
            cv2.putText(processed_frame, label, (x, text_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return processed_frame, face_count
    
    def process_folder_offline(self, frame):
        """Traite une frame en mode dossier offline."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.detector.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        processed_frame = frame.copy()
        face_count = len(faces)
        
        for (x, y, w, h) in faces:
            # Extraire le visage
            face_image = frame[y:y+h, x:x+w]
            
            # Reconnaissance avec le gestionnaire de dossier
            if self.faces_folder_manager:
                try:
                    name, confidence, similarity = self.faces_folder_manager.recognize_face(face_image, (x, y, w, h))
                except Exception as e:
                    print(f"Erreur recognize_face: {e}")
                    print(f"Type faces_folder_manager: {type(self.faces_folder_manager)}")
                    print(f"Has recognize_face: {hasattr(self.faces_folder_manager, 'recognize_face')}")
                    name, confidence, similarity = "Inconnu", 0.0, 0.0
            else:
                name, confidence, similarity = "Inconnu", 0.0, 0.0
            
            # Déclencher les alertes sonores
            if name != "Inconnu":
                # Visage reconnu dans le dossier
                color = (0, 255, 0)  # Vert
                if self.alert_system:
                    self.alert_system.play_sound("found")
                
                # Statistiques
                self.recognition_stats["recognized"] += 1
                if name not in self.recognition_stats["unique_people"]:
                    self.recognition_stats["unique_people"].add(name)
            else:
                # Visage non trouvé dans le dossier
                color = (0, 165, 255)  # Orange
                self.recognition_stats["unknown"] += 1
            
            # Mettre à jour la vérification visuelle (si activée) avec similarité
            self.window.after(0, lambda: self.update_verification_panel(name, confidence, similarity))
            
            # Gérer la détection de cible si activée
            if name != "Inconnu":
                self.handle_target_detection(name)
            
            # Dessiner le rectangle
            cv2.rectangle(processed_frame, (x, y), (x+w, y+h), color, 2)
            
            # Préparer le label avec icône du mode dossier
            if name != "Inconnu":
                label = f"📁 {name} ({similarity:.1f}%)"
            else:
                label = "📁 Inconnu"
            
            # Dessiner le label
            text_y = y - 10 if y > 30 else y + h + 20
            cv2.putText(processed_frame, label, (x, text_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return processed_frame, face_count
    
    def add_face_dialog(self):
        """Ouvre le dialogue pour ajouter un visage depuis un fichier."""
        file_path = filedialog.askopenfilename(
            title="Sélectionner une image",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")]
        )
        
        if not file_path:
            return
        
        name = self._get_unique_name("Entrez le nom de la personne:")
        if not name:
            return
        
        try:
            self.update_status("➕ Ajout en cours...")
            success = self.recognizer.add_face_to_database(file_path, name)
            
            if success:
                messagebox.showinfo("Succès", f"Visage '{name}' ajouté avec succès!")
                self.update_status("✅ Visage ajouté")
                self.update_known_faces_count()
            else:
                messagebox.showerror("Erreur", "Impossible d'ajouter le visage.\nVérifiez qu'un visage est visible dans l'image.")
                self.update_status("❌ Échec ajout")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'ajout:\n{str(e)}")
            self.update_status("❌ Erreur")
    
    def add_folder_dialog(self):
        """Dialogue pour ajouter plusieurs visages depuis un dossier."""
        folder_path = filedialog.askdirectory(
            title="📁 Sélectionnez un dossier contenant des photos"
        )
        
        if not folder_path:
            return
        
        # Compter les images dans le dossier
        import glob
        image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.gif']
        all_images = []
        for ext in image_extensions:
            all_images.extend(glob.glob(os.path.join(folder_path, ext)))
            all_images.extend(glob.glob(os.path.join(folder_path, ext.upper())))
        
        if not all_images:
            messagebox.showwarning(
                "Aucune image",
                f"📁 Aucune image trouvée dans:\n{folder_path}\n\n🖼️ Formats supportés: JPG, PNG, BMP, GIF"
            )
            return
        
        # Demander le nom de la personne pour TOUTES les images
        name = self._get_unique_name(
            f"👥 Entrez le nom pour les {len(all_images)} photos:\n(toutes les images seront associées à cette personne)"
        )
        if not name:
            return
        
        # Confirmation
        result = messagebox.askyesno(
            "Confirmation d'ajout",
            f"📁 Dossier: {os.path.basename(folder_path)}\n\n"
            f"🖼️ Images trouvées: {len(all_images)}\n"
            f"👥 Personne: {name}\n\n"
            f"✅ Continuer l'ajout de toutes ces images?"
        )
        
        if not result:
            return
        
        # Créer une fenêtre de progrès
        progress_window = ctk.CTkToplevel(self.window)
        progress_window.title(f"🔄 Ajout en cours - {name}")
        progress_window.geometry("400x200")
        progress_window.grab_set()
        
        # Widgets de progrès
        progress_label = ctk.CTkLabel(
            progress_window,
            text=f"📁 Ajout de {len(all_images)} images...",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        progress_label.pack(pady=20)
        
        current_label = ctk.CTkLabel(progress_window, text="Démarrage...")
        current_label.pack(pady=10)
        
        progress_bar = ctk.CTkProgressBar(progress_window, width=350)
        progress_bar.pack(pady=20)
        progress_bar.set(0)
        
        stats_label = ctk.CTkLabel(progress_window, text="")
        stats_label.pack(pady=5)
        
        # Traitement en arrière-plan
        def process_images():
            success_count = 0
            failed_images = []
            
            for i, image_path in enumerate(all_images):
                try:
                    # Mettre à jour l'interface
                    self.window.after(0, lambda: current_label.configure(
                        text=f"🖼️ {os.path.basename(image_path)}"
                    ))
                    self.window.after(0, lambda: progress_bar.set((i + 1) / len(all_images)))
                    self.window.after(0, lambda: stats_label.configure(
                        text=f"✅ Réussies: {success_count} | ❌ Échouées: {len(failed_images)}"
                    ))
                    
                    # Ajouter l'image
                    success = self.recognizer.add_face_to_database(image_path, name)
                    if success:
                        success_count += 1
                    else:
                        failed_images.append(os.path.basename(image_path))
                        
                    time.sleep(0.1)  # Petite pause pour l'affichage
                    
                except Exception as e:
                    failed_images.append(f"{os.path.basename(image_path)} (Erreur: {str(e)})")
            
            # Fermer la fenêtre de progrès
            self.window.after(0, progress_window.destroy)
            
            # Afficher les résultats
            if success_count > 0:
                self.window.after(0, self.update_known_faces_count)
                
            result_message = f"🎉 Ajout terminé!\n\n"
            result_message += f"✅ Images ajoutées avec succès: {success_count}\n"
            result_message += f"❌ Images échouées: {len(failed_images)}\n\n"
            result_message += f"👥 Personne: {name}"
            
            if failed_images and len(failed_images) < 10:
                result_message += f"\n\n❌ Échecs:\n" + "\n".join(failed_images[:5])
                if len(failed_images) > 5:
                    result_message += f"\n... et {len(failed_images) - 5} autres"
            
            self.window.after(0, lambda: messagebox.showinfo("Résultats", result_message))
            self.window.after(0, lambda: self.update_status(
                f"✅ {success_count} images ajoutées" if success_count > 0 else "❌ Aucune image ajoutée"
            ))
        
        # Lancer le traitement dans un thread séparé
        import threading
        process_thread = threading.Thread(target=process_images, daemon=True)
        process_thread.start()
    
    def capture_face_dialog(self):
        """Capture un visage directement depuis la caméra."""
        if not self.camera_active:
            messagebox.showwarning("Avertissement", "📹 Veuillez d'abord démarrer la caméra!")
            return
        
        # Demander le nom avec vérification de doublon
        name = self._get_unique_name("Entrez le nom pour le visage à capturer:")
        if not name:
            return
        
        # Créer une fenêtre de capture
        self._create_capture_window(name)
    
    def _get_unique_name(self, prompt):
        """Demande un nom en vérifiant qu'il n'existe pas déjà."""
        existing_names = set(name.lower() for name in self.recognizer.list_known_faces())
        
        while True:
            name = simpledialog.askstring("Nom", prompt)
            if not name:
                return None
            
            name = name.strip()
            if not name:
                messagebox.showerror("Erreur", "Le nom ne peut pas être vide!")
                continue
            
            if name.lower() in existing_names:
                result = messagebox.askyesno(
                    "Nom existant", 
                    f"Le nom '{name}' existe déjà dans la base de données.\n\nVoulez-vous:\n• OUI: Choisir un autre nom\n• NON: Ajouter quand même (remplacera l'ancien)"
                )
                if result:  # Oui, choisir un autre nom
                    continue
                else:  # Non, remplacer l'ancien
                    return name
            else:
                return name
    
    def _create_capture_window(self, name):
        """Crée une fenêtre pour capturer un visage."""
        # Fenêtre de capture
        capture_window = ctk.CTkToplevel(self.window)
        capture_window.title(f"📸 Capturer visage - {name}")
        capture_window.geometry("500x400")
        capture_window.grab_set()  # Fenêtre modale
        
        # Variables pour la capture
        self.capture_active = True
        self.capture_name = name
        self.capture_frame = None
        
        # Interface de capture
        title_label = ctk.CTkLabel(
            capture_window, 
            text=f"📸 Capture pour: {name}", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)
        
        instructions = ctk.CTkLabel(
            capture_window,
            text="Positionnez votre visage dans le cadre\net appuyez sur 'Capturer' quand vous êtes prêt",
            font=ctk.CTkFont(size=12)
        )
        instructions.pack(pady=5)
        
        # Zone d'aperçu
        preview_frame = ctk.CTkFrame(capture_window)
        preview_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.capture_label = ctk.CTkLabel(preview_frame, text="Aperçu caméra")
        self.capture_label.pack(expand=True)
        
        # Boutons
        button_frame = ctk.CTkFrame(capture_window)
        button_frame.pack(pady=10, fill="x")
        
        capture_btn = ctk.CTkButton(
            button_frame,
            text="📸 Capturer",
            command=lambda: self._capture_face(capture_window),
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="green",
            hover_color="darkgreen"
        )
        capture_btn.pack(side="left", padx=10, pady=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="❌ Annuler",
            command=lambda: self._close_capture_window(capture_window),
            height=40,
            fg_color="red",
            hover_color="darkred"
        )
        cancel_btn.pack(side="right", padx=10, pady=10)
        
        # Démarrer l'aperçu
        self._start_capture_preview()
        
        # Gestionnaire de fermeture
        capture_window.protocol("WM_DELETE_WINDOW", lambda: self._close_capture_window(capture_window))
    
    def _start_capture_preview(self):
        """Démarre l'aperçu pour la capture."""
        if self.capture_active and self.camera_active:
            try:
                ret, frame = self.cap.read()
                if ret:
                    self.capture_frame = frame.copy()
                    
                    # Redimensionner pour l'aperçu
                    display_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    display_frame = cv2.resize(display_frame, (400, 300))
                    
                    # Détecter les visages pour l'aperçu
                    faces = self.detector.detect_faces_in_frame(frame)
                    if faces:
                        # Redessiner sur la frame redimensionnée
                        scale_x = 400 / frame.shape[1]
                        scale_y = 300 / frame.shape[0]
                        for (x, y, w, h) in faces:
                            x_scaled = int(x * scale_x)
                            y_scaled = int(y * scale_y)
                            w_scaled = int(w * scale_x)
                            h_scaled = int(h * scale_y)
                            cv2.rectangle(display_frame, (x_scaled, y_scaled), 
                                        (x_scaled + w_scaled, y_scaled + h_scaled), (0, 255, 0), 2)
                            cv2.putText(display_frame, f"Visage détecté", (x_scaled, y_scaled-10), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    
                    image = Image.fromarray(display_frame)
                    photo = ImageTk.PhotoImage(image)
                    
                    if hasattr(self, 'capture_label') and self.capture_label.winfo_exists():
                        self.capture_label.configure(image=photo, text="")
                        self.capture_label.image = photo
                    
            except Exception as e:
                print(f"Erreur aperçu capture: {e}")
            
            # Programmer la prochaine mise à jour
            if self.capture_active:
                self.window.after(50, self._start_capture_preview)  # 20 FPS
    
    def _capture_face(self, capture_window):
        """Capture le visage actuel."""
        if self.capture_frame is None:
            messagebox.showerror("Erreur", "Aucune image à capturer!")
            return
        
        # Détecter les visages dans la frame actuelle
        faces = self.detector.detect_faces_in_frame(self.capture_frame)
        
        if not faces:
            messagebox.showerror("Erreur", "Aucun visage détecté!\nPositionnez-vous face à la caméra.")
            return
        
        try:
            # Créer un dossier temporaire pour la capture
            import tempfile
            import time
            
            timestamp = int(time.time())
            temp_path = f"data/temp_capture_{self.capture_name}_{timestamp}.jpg"
            
            # Sauvegarder la frame
            cv2.imwrite(temp_path, self.capture_frame)
            
            # Ajouter à la base de données
            self.update_status("📸 Capture en cours...")
            success = self.recognizer.add_face_to_database(temp_path, self.capture_name)
            
            if success:
                messagebox.showinfo("Succès", f"✅ Visage '{self.capture_name}' capturé et ajouté!")
                self.update_status("✅ Capture réussie")
                self.update_known_faces_count()
                self._close_capture_window(capture_window)
            else:
                messagebox.showerror("Erreur", "Échec de l'ajout du visage capturé.")
                self.update_status("❌ Échec capture")
            
            # Nettoyer le fichier temporaire
            try:
                import os
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except:
                pass
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la capture:\n{str(e)}")
            self.update_status("❌ Erreur capture")
    
    def _close_capture_window(self, capture_window):
        """Ferme la fenêtre de capture."""
        self.capture_active = False
        self.capture_name = None
        self.capture_frame = None
        capture_window.destroy()
    
    def show_alerts_dialog(self):
        """Affiche les statistiques des alertes sonores."""
        if not self.alert_system:
            messagebox.showinfo("Info", "Système d'alertes non initialisé.")
            return
        
        try:
            stats = self.alert_system.get_stats()
            
            # Créer une fenêtre pour les alertes
            dialog = ctk.CTkToplevel(self.window)
            dialog.title("🔊 Alertes Sonores - Statistiques")
            dialog.geometry("600x500")
            dialog.grab_set()  # Fenêtre modale
            
            # Titre
            title = ctk.CTkLabel(dialog, text="🔊 Système d'Alertes Sonores", 
                               font=ctk.CTkFont(size=18, weight="bold"))
            title.pack(pady=20)
            
            # Contenu
            textbox = ctk.CTkTextbox(dialog, height=350)
            textbox.pack(padx=20, pady=10, fill="both", expand=True)
            
            content = "ALERTES SONORES - RECONNAISSANCE FACIALE CERDO\n" + "="*55 + "\n\n"
            content += f"🔊 SONS JOUÉS:\n"
            content += f"  • Visages inconnus: {stats['unknown_faces']} alertes\n"
            content += f"  • Visages connus: {stats['known_faces']} alertes\n"
            content += f"  • Total alertes: {stats['unknown_faces'] + stats['known_faces']}\n\n"
            
            if stats['last_unknown']:
                content += f"⏰ Dernière alerte inconnu: {stats['last_unknown']}\n"
            if stats['last_known']:
                content += f"⏰ Dernière alerte connu: {stats['last_known']}\n"
            
            content += f"\n⏱️ Session active depuis: {stats['session_duration_minutes']:.1f} minutes\n\n"
            
            # Ratios
            if stats.get('unknown_ratio', 0) > 0 or stats.get('known_ratio', 0) > 0:
                content += f"📈 Ratio d'alertes:\n"
                content += f"  • Inconnus: {stats.get('unknown_ratio', 0):.1%}\n"
                content += f"  • Connus: {stats.get('known_ratio', 0):.1%}\n\n"
            
            content += "🎵 CARACTÉRISTIQUES SONORES:\n"
            content += "  • Visage INCONNU:\n"
            content += "    - Fréquence: 300 Hz (grave)\n"
            content += "    - Durée: 0.8 secondes (long)\n"
            content += "    - Volume: 50% (fort)\n"
            content += "    - Couleur: Rouge (⚠️ alerte)\n\n"
            content += "  • Visage CONNU:\n"
            content += "    - Fréquence: 800 Hz (aigu)\n"
            content += "    - Durée: 0.3 secondes (court)\n"
            content += "    - Volume: 30% (doux)\n"
            content += "    - Couleur: Vert (✅ confirmation)\n\n"
            
            content += f"💾 SAUVEGARDE AUTOMATIQUE:\n"
            content += f"  • Visages inconnus sauvés: {stats.get('total_saved_unknown', 0)}\n"
            content += f"  • Dossier: data/alerts/unknown_faces/\n"
            content += f"  • Format: YYYY-MM-DD/unknown_TIMESTAMP_face.jpg\n"
            content += f"  • Contexte: + fichier _context.jpg et _metadata.json\n\n"
            
            content += "🔧 CONFIGURATION:\n"
            if hasattr(self.alert_system, 'config'):
                config = self.alert_system.config
                content += f"  • Sauvegarde auto: {'On' if config.get('save_unknown_faces', True) else 'Off'}\n"
                content += f"  • Sons activés: {'On' if config.get('play_sounds', True) else 'Off'}\n"
                content += f"  • Délai entre alertes: {config.get('min_time_between_alerts', 2.0)}s\n"
                content += f"  • Qualité images: {config.get('image_quality', 90)}%\n"
            
            textbox.insert("1.0", content)
            textbox.configure(state="disabled")
            
            # Boutons d'action
            button_frame = ctk.CTkFrame(dialog)
            button_frame.pack(pady=10, fill="x", padx=20)
            
            test_sound_btn = ctk.CTkButton(
                button_frame, 
                text="🔊 Test Son Inconnu",
                command=lambda: self.alert_system.play_sound('unknown'),
                fg_color="red",
                hover_color="darkred"
            )
            test_sound_btn.pack(side="left", padx=5)
            
            test_known_btn = ctk.CTkButton(
                button_frame, 
                text="✅ Test Son Connu",
                command=lambda: self.alert_system.play_sound('known'),
                fg_color="green",
                hover_color="darkgreen"
            )
            test_known_btn.pack(side="left", padx=5)
            
            close_btn = ctk.CTkButton(
                button_frame,
                text="❌ Fermer",
                command=dialog.destroy
            )
            close_btn.pack(side="right", padx=5)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'affichage des alertes:\n{str(e)}")
    
    def show_faces_dialog(self):
        """Affiche la liste complète des visages avec aperçu et recherche."""
        faces = self.recognizer.list_known_faces()
        
        if not faces:
            messagebox.showinfo("Base de données", "👥 Aucun visage dans la base de données.\n\n➕ Utilisez les boutons d'ajout pour enregistrer des visages.")
            return
        
        # Créer une fenêtre de gestion complète
        self.faces_window = ctk.CTkToplevel(self.window)
        self.faces_window.title(f"👥 Gestionnaire de Visages - {len(faces)} personnes")
        self.faces_window.geometry("1000x700")
        self.faces_window.grab_set()
        
        # Configuration de la grille principale
        self.faces_window.grid_columnconfigure(1, weight=1)
        self.faces_window.grid_rowconfigure(1, weight=1)
        
        # === HEADER AVEC RECHERCHE ===
        header_frame = ctk.CTkFrame(self.faces_window)
        header_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text=f"👥 {len(faces)} Visages Enregistrés",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        # Barre de recherche
        search_frame = ctk.CTkFrame(header_frame)
        search_frame.grid(row=0, column=1, padx=20, pady=10, sticky="ew")
        search_frame.grid_columnconfigure(1, weight=1)
        
        search_label = ctk.CTkLabel(search_frame, text="🔍", font=ctk.CTkFont(size=16))
        search_label.grid(row=0, column=0, padx=(10, 5), pady=10)
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Rechercher un nom...",
            font=ctk.CTkFont(size=14),
            height=35
        )
        self.search_entry.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self._on_search_change)
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="🔎",
            width=40,
            height=35,
            command=self._search_faces
        )
        search_btn.grid(row=0, column=2, padx=(5, 10), pady=10)
        
        # === PANEL GAUCHE - LISTE DES VISAGES ===
        left_frame = ctk.CTkFrame(self.faces_window)
        left_frame.grid(row=1, column=0, padx=(10, 5), pady=(0, 10), sticky="nsew")
        left_frame.grid_rowconfigure(1, weight=1)
        
        # En-tête de la liste
        list_header = ctk.CTkLabel(
            left_frame,
            text="📋 LISTE DES PERSONNES",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        list_header.grid(row=0, column=0, padx=15, pady=15, sticky="w")
        
        # Liste scrollable
        self.faces_listbox = ctk.CTkScrollableFrame(
            left_frame,
            width=300,
            height=500,
            label_text=f"{len(faces)} personnes"
        )
        self.faces_listbox.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        
        # === PANEL DROIT - DÉTAILS ET APERCU ===
        right_frame = ctk.CTkFrame(self.faces_window)
        right_frame.grid(row=1, column=1, padx=(5, 10), pady=(0, 10), sticky="nsew")
        right_frame.grid_rowconfigure(1, weight=1)
        
        # En-tête des détails
        details_header = ctk.CTkLabel(
            right_frame,
            text="🔍 DÉTAILS ET APERÇU",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        details_header.grid(row=0, column=0, padx=15, pady=15, sticky="w")
        
        # Zone de détails scrollable
        self.details_frame = ctk.CTkScrollableFrame(
            right_frame,
            height=500,
            label_text="Sélectionnez une personne"
        )
        self.details_frame.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        
        # === BOUTONS D'ACTION ===
        buttons_frame = ctk.CTkFrame(self.faces_window)
        buttons_frame.grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")
        
        refresh_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Actualiser",
            command=self._refresh_faces_list,
            height=35
        )
        refresh_btn.pack(side="left", padx=10, pady=10)
        
        export_btn = ctk.CTkButton(
            buttons_frame,
            text="📤 Exporter Liste",
            command=self._export_faces_list,
            height=35
        )
        export_btn.pack(side="left", padx=10, pady=10)
        
        close_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Fermer",
            command=self.faces_window.destroy,
            height=35,
            fg_color="gray",
            hover_color="darkgray"
        )
        close_btn.pack(side="right", padx=10, pady=10)
        
        # Initialiser la liste
        self.all_faces_data = self._load_all_faces_data()
        self._populate_faces_list(self.all_faces_data)
    
    def _load_all_faces_data(self):
        """Charge toutes les données des visages avec métadonnées."""
        faces_data = []
        stats = self.recognizer.get_recognition_stats()
        
        for face_name in self.recognizer.list_known_faces():
            # Récupérer les données de la base
            face_info = {
                'name': face_name,
                'detections_count': stats.get(face_name, 0),
                'images': [],
                'first_added': None,
                'last_detection': None
            }
            
            # Chercher les images associées dans les données du recognizer
            for face_data in self.recognizer.known_face_data:
                if face_data['name'] == face_name:
                    if 'image_path' in face_data:
                        face_info['images'].append(face_data['image_path'])
            
            faces_data.append(face_info)
        
        return sorted(faces_data, key=lambda x: x['name'].lower())
    
    def _populate_faces_list(self, faces_data):
        """Remplit la liste des visages."""
        # Vider la liste actuelle
        for widget in self.faces_listbox.winfo_children():
            widget.destroy()
        
        if not faces_data:
            no_results = ctk.CTkLabel(
                self.faces_listbox,
                text="🔍 Aucun résultat",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            )
            no_results.pack(pady=20)
            return
        
        # Ajouter chaque visage
        for face_info in faces_data:
            self._create_face_list_item(face_info)
    
    def _create_face_list_item(self, face_info):
        """Crée un élément de liste pour un visage."""
        # Frame pour cet élément
        item_frame = ctk.CTkFrame(self.faces_listbox)
        item_frame.pack(fill="x", padx=5, pady=3)
        
        # Bouton cliquable pour sélectionner
        select_btn = ctk.CTkButton(
            item_frame,
            text=f"👥 {face_info['name']}\n📊 {face_info['detections_count']} détections",
            command=lambda f=face_info: self._select_face(f),
            height=50,
            font=ctk.CTkFont(size=13),
            anchor="w"
        )
        select_btn.pack(fill="x", padx=5, pady=5)
    
    def _select_face(self, face_info):
        """Affiche les détails d'un visage sélectionné."""
        # Vider les détails actuels
        for widget in self.details_frame.winfo_children():
            widget.destroy()
        
        # === EN-TÊTE DU PROFIL ===
        profile_header = ctk.CTkFrame(self.details_frame)
        profile_header.pack(fill="x", padx=10, pady=10)
        
        name_label = ctk.CTkLabel(
            profile_header,
            text=f"👥 {face_info['name']}",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        name_label.pack(pady=15)
        
        # === STATISTIQUES ===
        stats_frame = ctk.CTkFrame(self.details_frame)
        stats_frame.pack(fill="x", padx=10, pady=5)
        stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="📊 STATISTIQUES",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        stats_title.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Statistiques détaillées
        stat_labels = [
            (f"🔢 Détections totales: {face_info['detections_count']}", 0, 0),
            (f"🖼️ Images enregistrées: {len(face_info['images'])}", 0, 1),
            (f"📅 Première détection: {face_info.get('first_added', 'Inconnue')}", 1, 0),
            (f"⏰ Dernière détection: {face_info.get('last_detection', 'Inconnue')}", 1, 1)
        ]
        
        for text, row, col in stat_labels:
            label = ctk.CTkLabel(stats_frame, text=text, font=ctk.CTkFont(size=12))
            label.grid(row=row+1, column=col, padx=10, pady=5, sticky="w")
        
        # === GALERIE D'IMAGES ===
        if face_info['images']:
            gallery_frame = ctk.CTkFrame(self.details_frame)
            gallery_frame.pack(fill="x", padx=10, pady=10)
            
            gallery_title = ctk.CTkLabel(
                gallery_frame,
                text=f"🖼️ GALERIE ({len(face_info['images'])} images)",
                font=ctk.CTkFont(size=16, weight="bold")
            )
            gallery_title.pack(pady=10)
            
            # Grille d'images
            images_grid = ctk.CTkFrame(gallery_frame)
            images_grid.pack(fill="x", padx=10, pady=10)
            
            self._display_face_images(images_grid, face_info['images'])
        
        # === ACTIONS SUR CE VISAGE ===
        actions_frame = ctk.CTkFrame(self.details_frame)
        actions_frame.pack(fill="x", padx=10, pady=10)
        
        actions_title = ctk.CTkLabel(
            actions_frame,
            text="⚙️ ACTIONS",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        actions_title.pack(pady=10)
        
        actions_buttons = ctk.CTkFrame(actions_frame)
        actions_buttons.pack(pady=10)
        
        # Boutons d'action
        edit_btn = ctk.CTkButton(
            actions_buttons,
            text="✏️ Renommer",
            command=lambda: self._rename_face(face_info),
            height=35
        )
        edit_btn.pack(side="left", padx=5)
        
        delete_btn = ctk.CTkButton(
            actions_buttons,
            text="🗑️ Supprimer",
            command=lambda: self._delete_face(face_info),
            height=35,
            fg_color="red",
            hover_color="darkred"
        )
        delete_btn.pack(side="left", padx=5)
        
        view_folder_btn = ctk.CTkButton(
            actions_buttons,
            text="📁 Ouvrir Dossier",
            command=lambda: self._open_face_folder(face_info),
            height=35
        )
        view_folder_btn.pack(side="left", padx=5)
    
    def _display_face_images(self, parent, image_paths):
        """Affiche les images d'un visage dans une grille."""
        import math
        from PIL import Image, ImageTk
        
        cols = 3  # 3 images par ligne
        
        for i, image_path in enumerate(image_paths[:9]):  # Max 9 images
            row = i // cols
            col = i % cols
            
            try:
                if os.path.exists(image_path):
                    # Charger et redimensionner l'image
                    img = Image.open(image_path)
                    img = img.resize((100, 100), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    
                    # Frame pour cette image
                    img_frame = ctk.CTkFrame(parent)
                    img_frame.grid(row=row, column=col, padx=5, pady=5)
                    
                    # Label avec l'image
                    img_label = ctk.CTkLabel(
                        img_frame,
                        image=photo,
                        text=""
                    )
                    img_label.image = photo  # Garder référence
                    img_label.pack(padx=5, pady=5)
                    
                    # Nom du fichier
                    filename = os.path.basename(image_path)
                    name_label = ctk.CTkLabel(
                        img_frame,
                        text=filename[:15] + "..." if len(filename) > 15 else filename,
                        font=ctk.CTkFont(size=10)
                    )
                    name_label.pack()
                else:
                    # Image manquante
                    missing_frame = ctk.CTkFrame(parent)
                    missing_frame.grid(row=row, column=col, padx=5, pady=5)
                    
                    missing_label = ctk.CTkLabel(
                        missing_frame,
                        text="🔄\nImage\nmanquante",
                        width=100,
                        height=100,
                        font=ctk.CTkFont(size=10)
                    )
                    missing_label.pack(padx=5, pady=5)
                    
            except Exception as e:
                print(f"Erreur affichage image {image_path}: {e}")
        
        if len(image_paths) > 9:
            more_label = ctk.CTkLabel(
                parent,
                text=f"... et {len(image_paths) - 9} autres images",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            )
            more_label.grid(row=(9//cols), column=2, padx=5, pady=5)
    
    def _on_search_change(self, event):
        """Déclenché à chaque changement dans la recherche."""
        self._search_faces()
    
    def _search_faces(self):
        """Filtre les visages selon la recherche."""
        search_term = self.search_entry.get().lower().strip()
        
        if not search_term:
            # Afficher tous les visages
            filtered_data = self.all_faces_data
        else:
            # Filtrer par nom
            filtered_data = [
                face for face in self.all_faces_data 
                if search_term in face['name'].lower()
            ]
        
        self._populate_faces_list(filtered_data)
        
        # Mettre à jour le titre de la liste
        self.faces_listbox.configure(label_text=f"{len(filtered_data)} résultat(s)")
    
    def _refresh_faces_list(self):
        """Actualise la liste des visages."""
        self.all_faces_data = self._load_all_faces_data()
        self._search_faces()  # Réapplique le filtre de recherche
        self.update_status("🔄 Liste actualisée")
    
    def _export_faces_list(self):
        """Exporte la liste des visages."""
        try:
            file_path = filedialog.asksaveasfilename(
                title="Exporter la liste des visages",
                defaultextension=".txt",
                filetypes=[("Fichier texte", "*.txt"), ("CSV", "*.csv")]
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("LISTE DES VISAGES - RECONNAISSANCE FACIALE CERDO\n")
                    f.write("=" * 50 + "\n\n")
                    
                    for face_info in self.all_faces_data:
                        f.write(f"Nom: {face_info['name']}\n")
                        f.write(f"Détections: {face_info['detections_count']}\n")
                        f.write(f"Images: {len(face_info['images'])}\n")
                        f.write("-" * 30 + "\n\n")
                
                messagebox.showinfo("Export", f"📤 Liste exportée vers:\n{file_path}")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export:\n{str(e)}")
    
    def _rename_face(self, face_info):
        """Renomme un visage."""
        new_name = simpledialog.askstring(
            "Renommer",
            f"Nouveau nom pour '{face_info['name']}' :",
            initialvalue=face_info['name']
        )
        
        if new_name and new_name != face_info['name']:
            # TODO: Implémenter le renommage dans la base de données
            messagebox.showinfo("Info", "Fonctionnalité de renommage à implémenter")
    
    def _delete_face(self, face_info):
        """Supprime un visage."""
        result = messagebox.askyesno(
            "Supprimer",
            f"🗑️ Supprimer '{face_info['name']}' ?\n\n⚠️ Cette action est irréversible!"
        )
        
        if result:
            # TODO: Implémenter la suppression dans la base de données
            messagebox.showinfo("Info", "Fonctionnalité de suppression à implémenter")
    
    def _open_face_folder(self, face_info):
        """Ouvre le dossier contenant les images du visage."""
        if face_info['images']:
            folder_path = os.path.dirname(face_info['images'][0])
            try:
                os.startfile(folder_path)  # Windows
            except:
                messagebox.showinfo("Dossier", f"Dossier: {folder_path}")
    
    def train_from_folder_dialog(self):
        """Ouvre le dialogue pour entraîner à partir d'un dossier."""
        folder_path = filedialog.askdirectory(title="Sélectionner le dossier d'entraînement")
        
        if not folder_path:
            return
        
        result = messagebox.askyesno(
            "Entraînement",
            f"Entraîner à partir du dossier:\n{folder_path}\n\nStructure attendue:\ndossier/\n  personne1/\n    photo1.jpg\n  personne2/\n    photo1.jpg\n\nContinuer?"
        )
        
        if result:
            try:
                self.update_status("🎓 Entraînement...")
                self.recognizer.train_model(folder_path)
                messagebox.showinfo("Succès", "Entraînement terminé avec succès!")
                self.update_status("✅ Entraînement terminé")
                self.update_known_faces_count()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'entraînement:\n{str(e)}")
                self.update_status("❌ Erreur entraînement")
    
    def clear_database_dialog(self):
        """Dialogue pour vider la base de données."""
        result = messagebox.askyesno(
            "Confirmation",
            "⚠️ Êtes-vous sûr de vouloir vider la base de données?\n\nCette action est irréversible!"
        )
        
        if result:
            self.recognizer.clear_database()
            messagebox.showinfo("Succès", "Base de données vidée.")
            self.update_status("🗑️ Base vidée")
            self.update_known_faces_count()
    
    def show_system_info(self):
        """Affiche les informations système."""
        from utils import get_system_info
        
        info = get_system_info()
        message = "=== Informations Système ===\n\n"
        
        for key, value in info.items():
            formatted_key = key.replace('_', ' ').title()
            message += f"{formatted_key}: {value}\n"
        
        messagebox.showinfo("Informations Système", message)
    
    def change_appearance_mode_event(self, new_appearance_mode: str):
        """Change l'apparence de l'interface."""
        ctk.set_appearance_mode(new_appearance_mode.lower())
    
    def on_closing(self):
        """Gestionnaire de fermeture de l'application."""
        if self.camera_active:
            self.stop_camera()
        
        self.window.quit()
        self.window.destroy()
    
    def run(self):
        """Lance l'application."""
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.window.mainloop()


def main():
    """Fonction principale."""
    try:
        app = FacialRecognitionApp()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication fermée par l'utilisateur.")
    except Exception as e:
        print(f"Erreur fatale: {e}")
        messagebox.showerror("Erreur fatale", f"Une erreur critique s'est produite:\n{str(e)}")


if __name__ == "__main__":
    main()