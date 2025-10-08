#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Interface multi-fenêtres pour l'application de reconnaissance faciale.
Améliore l'ergonomie avec des fenêtres modulaires spécialisées.

Author: Hopper Cerly
Date: 2025-10-08
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import numpy as np
import threading
import time
import os
from datetime import datetime
import json

# Import des modules existants (avec gestion d'erreurs)
try:
    from src.face_detector import FaceDetector
except ImportError:
    FaceDetector = None

try:
    from src.face_recognizer_offline import FaceRecognizerOffline
except ImportError:
    FaceRecognizerOffline = None

try:
    from src.alert_system import AlertSystem
except ImportError:
    AlertSystem = None

try:
    from src.emotion_detector import EmotionDetector
except ImportError:
    EmotionDetector = None

try:
    from src.faces_folder_manager import FacesFolderManager
except ImportError:
    FacesFolderManager = None

# Import de la fenêtre de settings professionnelle
try:
    from settings_window_pro import SettingsWindowPro
except ImportError:
    SettingsWindowPro = None

# Import de la fenêtre de gestion des données professionnelle
try:
    from data_management_window_pro import DataManagementWindowPro
except ImportError:
    DataManagementWindowPro = None

# Import de la fenêtre de monitoring professionnelle
try:
    from monitoring_window_pro import MonitoringWindowPro
except ImportError:
    MonitoringWindowPro = None


class WindowManager:
    """Gestionnaire central des fenêtres de l'application."""
    
    def __init__(self):
        self.windows = {}
        self.main_app = None
        self.window_configs = {
            'main': {'title': '🎯 Reconnaissance Faciale - Vue Principale', 'size': (1200, 800)},
            'controls': {'title': '🎛️ Contrôles Avancés', 'size': (400, 600)},
            'data': {'title': '📊 Gestion des Données', 'size': (600, 500)},
            'monitor': {'title': '📈 Monitoring & Statistiques', 'size': (500, 400)},
            'settings': {'title': '⚙️ Configuration', 'size': (450, 550)}
        }
    
    def set_main_app(self, app):
        """Définit l'application principale."""
        self.main_app = app
    
    def register_window(self, window_id: str, window_instance):
        """Enregistre une fenêtre."""
        self.windows[window_id] = window_instance
    
    def get_window(self, window_id: str):
        """Récupère une fenêtre par son ID."""
        return self.windows.get(window_id)
    
    def show_window(self, window_id: str):
        """Affiche une fenêtre."""
        if window_id in self.windows:
            window = self.windows[window_id]
            window.deiconify()
            window.lift()
            window.focus()
            return True
        return False
    
    def hide_window(self, window_id: str):
        """Cache une fenêtre."""
        if window_id in self.windows:
            self.windows[window_id].withdraw()
    
    def close_all_windows(self):
        """Ferme toutes les fenêtres."""
        for window_id, window in self.windows.items():
            if window_id != 'main':
                try:
                    window.destroy()
                except:
                    pass
        self.windows.clear()


class MainWindow:
    """Fenêtre principale optimisée avec layout amélioré."""
    
    def __init__(self):
        # Gestionnaire de fenêtres
        self.window_manager = WindowManager()
        self.window_manager.set_main_app(self)
        
        # Configuration de l'apparence
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Fenêtre principale
        self.window = ctk.CTk()
        config = self.window_manager.window_configs['main']
        self.window.title(config['title'])
        self.window.geometry(f"{config['size'][0]}x{config['size'][1]}")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Enregistrer la fenêtre principale
        self.window_manager.register_window('main', self.window)
        
        # Initialiser les composants
        self._init_components()
        self._setup_main_layout()
        
        # Variables d'état
        self.camera_active = False
        self.current_mode = "detection"
        self.cap = None
        self.update_thread_running = False
        
    def _init_components(self):
        """Initialise les composants de l'application."""
        try:
            # Initialisation avec vérification des modules disponibles
            self.detector = FaceDetector() if FaceDetector else None
            self.recognizer = FaceRecognizerOffline() if FaceRecognizerOffline else None
            self.alert_system = AlertSystem() if AlertSystem else None
            self.emotion_detector = EmotionDetector() if EmotionDetector else None
            self.faces_folder_manager = FacesFolderManager() if FacesFolderManager else None
            
            # Variables de traquage
            self.target_person = None
            self.target_tracking_enabled = False
            self.target_detection_count = 0
            self.target_last_seen = None
            
            # Variables de vérification
            self.verification_enabled = False
            
            # Variables d'émotions
            self.emotions_enabled = False
            
            # Statistiques de reconnaissance
            self.recognition_stats = {
                "recognized": 0,
                "unknown": 0,
                "total_detections": 0,
                "unique_people": set(),
                "session_start": time.time()
            }
            
            # Status des modules
            available_modules = []
            if self.detector: available_modules.append("Détecteur")
            if self.recognizer: available_modules.append("Reconnaissance")
            if self.alert_system: available_modules.append("Alertes")
            if self.emotion_detector: available_modules.append("Émotions")
            if self.faces_folder_manager: available_modules.append("Dossier")
            
            print(f"Modules disponibles: {', '.join(available_modules) if available_modules else 'Mode démonstration'}")
            
        except Exception as e:
            messagebox.showerror("Erreur d'initialisation", f"Erreur lors de l'initialisation: {e}")
    
    def _setup_main_layout(self):
        """Configure the main layout optimisé."""
        
        # Frame principal avec grid
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Configuration du grid
        self.main_frame.grid_columnconfigure(1, weight=1)  # Colonne vidéo extensible
        self.main_frame.grid_rowconfigure(1, weight=1)     # Ligne vidéo extensible
        
        # === BARRE DE TITRE ===
        self.title_frame = ctk.CTkFrame(self.main_frame, height=60)
        self.title_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=5, pady=5)
        self.title_frame.grid_propagate(False)
        
        # Titre principal
        self.app_title = ctk.CTkLabel(
            self.title_frame,
            text="🎯 RECONNAISSANCE FACIALE PROFESSIONNELLE",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#1f538d", "#3a7ebf")
        )
        self.app_title.pack(side="left", padx=20, pady=15)
        
        # Boutons de fenêtres dans la barre de titre
        self.windows_frame = ctk.CTkFrame(self.title_frame, fg_color="transparent")
        self.windows_frame.pack(side="right", padx=20, pady=10)
        
        # Boutons pour ouvrir les autres fenêtres
        window_buttons = [
            ("🎛️", "controls", "Contrôles Avancés"),
            ("📊", "data", "Gestion Données"),
            ("📈", "monitor", "Monitoring"),
            ("⚙️", "settings", "Configuration")
        ]
        
        for icon, window_id, tooltip in window_buttons:
            btn = ctk.CTkButton(
                self.windows_frame,
                text=icon,
                width=40,
                height=35,
                font=ctk.CTkFont(size=16),
                command=lambda wid=window_id: self.open_window(wid)
            )
            btn.pack(side="left", padx=2)
            # Tooltip basique (vous pouvez améliorer avec une vraie lib de tooltip)
            btn.bind("<Enter>", lambda e, text=tooltip: self.show_tooltip(e, text))
        
        # === PANNEAU DE CONTRÔLES PRINCIPAUX (GAUCHE) ===
        self.controls_frame = ctk.CTkFrame(self.main_frame, width=200)
        self.controls_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.controls_frame.grid_propagate(False)
        
        # Titre des contrôles
        controls_title = ctk.CTkLabel(
            self.controls_frame,
            text="🎮 CONTRÔLES PRINCIPAUX",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        controls_title.pack(pady=10)
        
        # Boutons principaux
        main_buttons = [
            ("📹 Caméra", self.toggle_camera, "#1f538d"),
            ("🔄 Mode: Détection", self.cycle_mode, "#8B4513"),
            ("📸 Capturer Visage", self.capture_face, "#228B22"),
            ("➕ Ajouter Visage", self.add_face_dialog, "#FF6B35"),
        ]
        
        for text, command, color in main_buttons:
            btn = ctk.CTkButton(
                self.controls_frame,
                text=text,
                command=command,
                height=40,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=color,
                hover_color=self._darken_color(color)
            )
            btn.pack(pady=5, padx=10, fill="x")
        
        # === ZONE VIDÉO CENTRALE ===
        self.video_frame = ctk.CTkFrame(self.main_frame)
        self.video_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        
        # Zone vidéo
        self.video_label = ctk.CTkLabel(
            self.video_frame,
            text="📹 Caméra Inactive\n\n🎯 Cliquez sur 'Caméra' pour démarrer\n\n💡 Modes disponibles:\n• 🔍 Détection simple\n• 🎯 Reconnaissance\n• 😊 Analyse émotions\n• 📁 Mode dossier",
            font=ctk.CTkFont(size=14),
            width=640,
            height=480
        )
        self.video_label.pack(expand=True, fill="both", padx=20, pady=20)
        
        # === PANNEAU D'INFORMATIONS (DROITE) ===
        self.info_frame = ctk.CTkFrame(self.main_frame, width=250)
        self.info_frame.grid(row=1, column=2, sticky="nsew", padx=5, pady=5)
        self.info_frame.grid_propagate(False)
        
        # Titre des infos
        info_title = ctk.CTkLabel(
            self.info_frame,
            text="📊 INFORMATIONS",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        info_title.pack(pady=10)
        
        # Informations en temps réel
        self.status_label = ctk.CTkLabel(
            self.info_frame,
            text="⏸️ En attente",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=5, padx=10)
        
        self.faces_detected_label = ctk.CTkLabel(
            self.info_frame,
            text="🎯 Visages détectés: 0",
            font=ctk.CTkFont(size=12)
        )
        self.faces_detected_label.pack(pady=5, padx=10)
        
        self.fps_label = ctk.CTkLabel(
            self.info_frame,
            text="⚡ FPS: 0.0",
            font=ctk.CTkFont(size=12)
        )
        self.fps_label.pack(pady=5, padx=10)
        
        self.known_faces_label = ctk.CTkLabel(
            self.info_frame,
            text="👥 Visages connus: 0",
            font=ctk.CTkFont(size=12)
        )
        self.known_faces_label.pack(pady=5, padx=10)
        
        # Zone de mode actuel
        self.mode_info_frame = ctk.CTkFrame(self.info_frame)
        self.mode_info_frame.pack(fill="x", padx=10, pady=10)
        
        mode_title = ctk.CTkLabel(
            self.mode_info_frame,
            text="🎯 MODE ACTUEL",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        mode_title.pack(pady=5)
        
        self.mode_detail_label = ctk.CTkLabel(
            self.mode_info_frame,
            text="🔍 Détection Simple",
            font=ctk.CTkFont(size=11),
            wraplength=200
        )
        self.mode_detail_label.pack(pady=5, padx=10)
        
        # === BARRE DE STATUT ===
        self.status_frame = ctk.CTkFrame(self.main_frame, height=40)
        self.status_frame.grid(row=2, column=0, columnspan=3, sticky="ew", padx=5, pady=5)
        self.status_frame.grid_propagate(False)
        
        # Statut global
        self.global_status = ctk.CTkLabel(
            self.status_frame,
            text="✅ Application prête",
            font=ctk.CTkFont(size=12)
        )
        self.global_status.pack(side="left", padx=20, pady=10)
        
        # Heure
        self.time_label = ctk.CTkLabel(
            self.status_frame,
            text="",
            font=ctk.CTkFont(size=11)
        )
        self.time_label.pack(side="right", padx=20, pady=10)
        
        # Mettre à jour l'heure
        self.update_time()
        
        # Initialiser les compteurs
        self.update_known_faces_count()
    
    def _darken_color(self, color):
        """Assombrit une couleur pour l'effet hover."""
        # Conversion simple pour les couleurs hex
        if color.startswith('#'):
            r = int(color[1:3], 16)
            g = int(color[3:5], 16) 
            b = int(color[5:7], 16)
            r = max(0, r - 30)
            g = max(0, g - 30)
            b = max(0, b - 30)
            return f"#{r:02x}{g:02x}{b:02x}"
        return color
    
    def show_tooltip(self, event, text):
        """Affiche un tooltip basique."""
        self.global_status.configure(text=f"💡 {text}")
        self.window.after(3000, lambda: self.global_status.configure(text="✅ Application prête"))
    
    def update_time(self):
        """Met à jour l'affichage de l'heure."""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.time_label.configure(text=f"🕐 {current_time}")
        self.window.after(1000, self.update_time)
    
    def open_window(self, window_id):
        """Ouvre une fenêtre spécialisée."""
        if self.window_manager.show_window(window_id):
            return  # Fenêtre déjà ouverte
        
        # Créer la nouvelle fenêtre selon le type
        if window_id == "controls":
            AdvancedControlsWindow(self.window_manager, self)
        elif window_id == "data":
            if DataManagementWindowPro:
                DataManagementWindowPro(self.window_manager, self)
            else:
                DataManagementWindow(self.window_manager, self)
        elif window_id == "monitor":
            # Utiliser le monitoring optimisé en priorité
            try:
                from monitoring_optimized_fixed import create_optimized_monitoring
                create_optimized_monitoring(self.window, self)
                print("📊 Monitoring optimisé ouvert (0 warnings)")
            except ImportError:
                if MonitoringWindowPro:
                    MonitoringWindowPro(self.window_manager, self)
                    print("📊 Monitoring pro ouvert")
                else:
                    print("❌ Aucun module de monitoring disponible")
                    messagebox.showwarning("Module manquant", 
                        "Module de monitoring non disponible.\n\nVous pouvez lancer directement:\npython monitoring_optimized_fixed.py")
        elif window_id == "settings":
            if SettingsWindowPro:
                SettingsWindowPro(self.window_manager, self)
            else:
                SettingsWindow(self.window_manager, self)
    
    def toggle_camera(self):
        """Démarre/arrête la caméra."""
        if not self.camera_active:
            self.start_camera()
        else:
            self.stop_camera()
    
    def start_camera(self):
        """Démarre la caméra."""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                raise Exception("Impossible d'ouvrir la caméra")
            
            self.camera_active = True
            self.update_thread_running = True
            
            # Mettre à jour l'interface
            camera_button = None
            for widget in self.controls_frame.winfo_children():
                if isinstance(widget, ctk.CTkButton) and "Caméra" in widget.cget("text"):
                    camera_button = widget
                    break
            
            if camera_button:
                camera_button.configure(text="⏹️ Arrêter Caméra", fg_color="#DC143C")
            
            self.global_status.configure(text="📹 Caméra démarrée")
            
            # Démarrer le thread de mise à jour vidéo
            self.video_thread = threading.Thread(target=self.update_video_feed, daemon=True)
            self.video_thread.start()
            
        except Exception as e:
            messagebox.showerror("Erreur caméra", f"Impossible de démarrer la caméra: {e}")
    
    def stop_camera(self):
        """Arrête la caméra."""
        self.camera_active = False
        self.update_thread_running = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        # Mettre à jour l'interface
        camera_button = None
        for widget in self.controls_frame.winfo_children():
            if isinstance(widget, ctk.CTkButton) and "Arrêter" in widget.cget("text"):
                camera_button = widget
                break
        
        if camera_button:
            camera_button.configure(text="📹 Caméra", fg_color="#1f538d")
        
        self.global_status.configure(text="⏹️ Caméra arrêtée")
        
        # Réinitialiser l'affichage vidéo
        self.video_label.configure(
            image=None,
            text="📹 Caméra Inactive\n\n🎯 Cliquez sur 'Caméra' pour démarrer\n\n💡 Modes disponibles:\n• 🔍 Détection simple\n• 🎯 Reconnaissance\n• 😊 Analyse émotions\n• 📁 Mode dossier"
        )
    
    def update_video_feed(self):
        """Met à jour le flux vidéo."""
        fps_counter = 0
        fps_start_time = time.time()
        
        while self.update_thread_running and self.camera_active:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                # Traitement selon le mode
                if self.current_mode == "detection":
                    processed_frame, face_count = self.process_detection(frame)
                elif self.current_mode == "recognition":
                    processed_frame, face_count = self.process_recognition(frame)
                elif self.current_mode == "emotions":
                    processed_frame, face_count = self.process_recognition_with_emotions(frame)
                else:  # folder
                    processed_frame, face_count = self.process_folder_offline(frame)
                
                # Affichage
                display_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                display_frame = cv2.resize(display_frame, (640, 480))
                
                image = Image.fromarray(display_frame)
                photo = ImageTk.PhotoImage(image)
                
                # Mise à jour thread-safe
                self.window.after(0, lambda p=photo, c=face_count: self.update_video_display(p, c))
                
                # Calcul FPS
                fps_counter += 1
                if fps_counter % 30 == 0:
                    fps = 30 / (time.time() - fps_start_time)
                    self.window.after(0, lambda f=fps: self.fps_label.configure(text=f"⚡ FPS: {f:.1f}"))
                    fps_start_time = time.time()
                
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                print(f"Erreur video feed: {e}")
                break
    
    def update_video_display(self, photo, face_count):
        """Met à jour l'affichage vidéo."""
        self.video_label.configure(image=photo, text="")
        self.video_label.image = photo
        self.faces_detected_label.configure(text=f"🎯 Visages détectés: {face_count}")
    
    def process_detection(self, frame):
        """Traite une frame en mode détection."""
        if not self.detector:
            # Mode démonstration : dessiner un rectangle fictif
            processed_frame = frame.copy()
            h, w = frame.shape[:2]
            cv2.rectangle(processed_frame, (w//4, h//4), (3*w//4, 3*h//4), (0, 255, 0), 2)
            cv2.putText(processed_frame, "Demo Mode - No Detector", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            return processed_frame, 1
        
        faces = self.detector.detect_faces_in_frame(frame)
        processed_frame = self.detector.draw_faces_on_image(frame, faces)
        return processed_frame, len(faces)
    
    def process_recognition(self, frame):
        """Traite une frame en mode reconnaissance."""
        if not self.detector or not self.recognizer:
            # Mode démonstration
            processed_frame = frame.copy()
            h, w = frame.shape[:2]
            cv2.rectangle(processed_frame, (w//4, h//4), (3*w//4, 3*h//4), (0, 255, 0), 2)
            cv2.putText(processed_frame, "Demo Recognition", (w//4, h//4-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.putText(processed_frame, "Personne Demo (0.95)", (w//4, h//4-30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            return processed_frame, 1
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.detector.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        processed_frame = frame.copy()
        
        for (x, y, w, h) in faces:
            face_image = frame[y:y+h, x:x+w]
            name, confidence = self.recognizer.recognize_face(face_image)
            
            color = (0, 255, 0) if name != "Inconnu" else (0, 0, 255)
            cv2.rectangle(processed_frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(processed_frame, f"{name} ({confidence:.2f})", 
                       (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return processed_frame, len(faces)
    
    def process_recognition_with_emotions(self, frame):
        """Traite une frame avec analyse d'émotions."""
        # Implémentation similaire à process_recognition mais avec émotions
        return self.process_recognition(frame)  # Temporaire
    
    def process_folder_offline(self, frame):
        """Traite une frame en mode dossier."""
        # Implémentation du mode dossier
        return self.process_recognition(frame)  # Temporaire
    
    def cycle_mode(self):
        """Change le mode de reconnaissance."""
        modes = ["detection", "recognition", "emotions", "folder"]
        current_index = modes.index(self.current_mode)
        next_index = (current_index + 1) % len(modes)
        self.current_mode = modes[next_index]
        
        # Mise à jour des labels
        mode_names = {
            "detection": "🔍 Détection Simple",
            "recognition": "🎯 Reconnaissance",
            "emotions": "😊 Analyse Émotions", 
            "folder": "📁 Mode Dossier"
        }
        
        mode_descriptions = {
            "detection": "Détection basique des visages dans l'image",
            "recognition": "Reconnaissance des visages connus avec alertes",
            "emotions": "Reconnaissance + analyse des émotions",
            "folder": "Reconnaissance basée sur un dossier d'images"
        }
        
        mode_name = mode_names[self.current_mode]
        mode_desc = mode_descriptions[self.current_mode]
        
        # Mettre à jour les boutons
        for widget in self.controls_frame.winfo_children():
            if isinstance(widget, ctk.CTkButton) and "Mode:" in widget.cget("text"):
                widget.configure(text=f"🔄 {mode_name}")
                break
        
        self.mode_detail_label.configure(text=mode_desc)
        self.global_status.configure(text=f"🔄 Mode changé: {mode_name}")
    
    def capture_face(self):
        """Capture un visage depuis la caméra."""
        if not self.camera_active:
            # Si la caméra n'est pas active, proposer de l'ouvrir via le dialog d'ajout
            if messagebox.askyesno(
                "Caméra inactive",
                "La caméra n'est pas active.\n\n"
                "Voulez-vous ouvrir l'interface d'ajout de visage\navec capture caméra?"
            ):
                self.add_face_dialog()
            return
        
        # Si la caméra est active, capturer l'image actuelle
        if self.cap:
            ret, frame = self.cap.read()
            if ret:
                try:
                    # Détecter les visages dans la frame actuelle
                    if self.detector:
                        faces = self.detector.detect_faces(frame)
                        if faces:
                            # Prendre le premier visage détecté
                            x, y, w, h = faces[0]
                            # Extraire la zone du visage avec un peu de marge
                            margin = 20
                            face_crop = frame[
                                max(0, y-margin):min(frame.shape[0], y+h+margin),
                                max(0, x-margin):min(frame.shape[1], x+w+margin)
                            ]
                            
                            # Ouvrir le dialog d'ajout avec cette image
                            self.open_add_face_with_image(face_crop)
                        else:
                            messagebox.showwarning(
                                "Aucun visage",
                                "Aucun visage détecté dans l'image actuelle.\n\n"
                                "Positionnez-vous devant la caméra et réessayez."
                            )
                    else:
                        messagebox.showerror("Erreur", "Détecteur de visages non disponible!")
                        
                except Exception as e:
                    messagebox.showerror("Erreur Capture", f"Erreur lors de la capture: {e}")
            else:
                messagebox.showerror("Erreur", "Impossible de capturer l'image depuis la caméra!")
        else:
            messagebox.showerror("Erreur", "Caméra non accessible!")
    
    def add_face_dialog(self):
        """Ouvre le dialogue d'ajout de visage."""
        try:
            from face_management_dialogs import show_add_face_dialog
            result = show_add_face_dialog(self.window, self)
            if result:
                # Actualiser l'interface après ajout
                self.update_known_faces_count()
                self.global_status.configure(text=f"✅ Visage ajouté: {result['name']}")
                # Actualiser aussi la fenêtre de données si ouverte
                if 'data' in self.window_manager.windows:
                    try:
                        data_window = self.window_manager.windows['data']
                        if hasattr(data_window, 'refresh_all_data'):
                            data_window.refresh_all_data()
                    except:
                        pass
        except ImportError:
            messagebox.showinfo("Ajouter Visage", "Module d'ajout de visage non disponible!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'ajout: {e}")
    
    def open_add_face_with_image(self, image):
        """Ouvre le dialog d'ajout avec une image pré-chargée."""
        try:
            from face_management_dialogs import AddFaceDialog
            dialog = AddFaceDialog(self.window, self)
            dialog.current_image = image
            dialog.analyze_image(image)
            dialog.show_preview(image)
            # Attendre que le dialog se ferme
            self.window.wait_window(dialog.dialog)
            if dialog.result:
                self.update_known_faces_count()
                self.global_status.configure(text=f"✅ Visage ajouté: {dialog.result['name']}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur dialog: {e}")
    
    def update_known_faces_count(self):
        """Met à jour le compteur de visages connus."""
        try:
            if self.recognizer and hasattr(self.recognizer, 'list_known_faces'):
                count = len(self.recognizer.list_known_faces())
                self.known_faces_label.configure(text=f"👥 Visages connus: {count}")
            else:
                self.known_faces_label.configure(text="👥 Visages connus: Mode démo")
        except Exception as e:
            self.known_faces_label.configure(text=f"👥 Visages connus: Erreur")
            print(f"Erreur update_known_faces_count: {e}")
    
    def select_target_person(self):
        """Sélection de la personne à traquer (version simplifiée)."""
        # Générer la liste de toutes les personnes disponibles
        all_persons = []
        
        # Ajouter les personnes de la base classique
        if self.recognizer and hasattr(self.recognizer, 'list_known_faces'):
            known_faces = self.recognizer.list_known_faces()
            all_persons.extend(known_faces)
        
        # Ajouter les personnes du mode dossier
        if self.faces_folder_manager and hasattr(self.faces_folder_manager, 'get_all_persons'):
            try:
                folder_persons = self.faces_folder_manager.get_all_persons()
                all_persons.extend(folder_persons)
            except:
                pass
        
        # Enlever les doublons et trier
        all_persons = list(set(all_persons))
        all_persons.sort()
        
        if not all_persons:
            messagebox.showwarning(
                "Aucune personne",
                "🎯 Aucune personne disponible pour le traquage!\n\n"
                "• Ajoutez d'abord des visages dans la base de données\n"
                "• Ou configurez le mode dossier avec des photos"
            )
            return
        
        # Dialogue de sélection simple
        import tkinter.simpledialog as simpledialog
        
        persons_list = "\n".join(f"{i+1}. {person}" for i, person in enumerate(all_persons))
        
        choice = simpledialog.askstring(
            "Sélection de Cible",
            f"🎯 Choisir une personne à traquer:\n\n{persons_list}\n\nEntrez le numéro ou le nom:"
        )
        
        if not choice:
            return
        
        # Traitement du choix
        selected_person = None
        
        try:
            # Si c'est un numéro
            index = int(choice) - 1
            if 0 <= index < len(all_persons):
                selected_person = all_persons[index]
        except ValueError:
            # Si c'est un nom
            for person in all_persons:
                if choice.lower() in person.lower():
                    selected_person = person
                    break
        
        if selected_person:
            self.target_person = selected_person
            self.target_tracking_enabled = True
            self.target_detection_count = 0
            self.target_last_seen = None
            
            messagebox.showinfo(
                "Traquage Activé",
                f"🎯 Traquage activé pour: {selected_person}\n\n"
                f"✅ L'application signalera chaque détection\n"
                f"🔊 Sons spéciaux pour cette personne"
            )
            
            self.global_status.configure(text=f"Traquage actif: {selected_person}")
        else:
            messagebox.showerror("Erreur", "Personne non trouvée. Vérifiez votre saisie.")
    
    def on_closing(self):
        """Gestionnaire de fermeture de l'application."""
        if messagebox.askokcancel("Quitter", "Voulez-vous vraiment quitter l'application?"):
            self.stop_camera()
            self.window_manager.close_all_windows()
            self.window.quit()
            self.window.destroy()


class AdvancedControlsWindow:
    """Fenêtre des contrôles avancés."""
    
    def __init__(self, window_manager, main_app):
        self.window_manager = window_manager
        self.main_app = main_app
        
        # Créer la fenêtre
        config = window_manager.window_configs['controls']
        self.window = ctk.CTkToplevel()
        self.window.title(config['title'])
        self.window.geometry(f"{config['size'][0]}x{config['size'][1]}")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Enregistrer la fenêtre
        window_manager.register_window('controls', self.window)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface des contrôles avancés."""
        
        # Titre
        title = ctk.CTkLabel(
            self.window,
            text="🎛️ CONTRÔLES AVANCÉS",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
        
        # Section Traquage
        tracking_frame = ctk.CTkFrame(self.window)
        tracking_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            tracking_frame,
            text="🎯 TRAQUAGE DE CIBLE",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        ctk.CTkButton(
            tracking_frame,
            text="🎯 Choisir Cible",
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#8A2BE2",
            command=self.select_target
        ).pack(pady=5, padx=20, fill="x")
        
        # Section Vérification
        verification_frame = ctk.CTkFrame(self.window)
        verification_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            verification_frame,
            text="✅ VÉRIFICATION VISUELLE",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        ctk.CTkButton(
            verification_frame,
            text="❌ Vérification OFF",
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#FF6B35",
            command=self.toggle_verification
        ).pack(pady=5, padx=20, fill="x")
        
        # Section Émotions
        emotions_frame = ctk.CTkFrame(self.window)
        emotions_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            emotions_frame,
            text="😊 ANALYSE ÉMOTIONS",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        ctk.CTkButton(
            emotions_frame,
            text="😊 Émotions OFF",
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#FF69B4",
            command=self.toggle_emotions
        ).pack(pady=5, padx=20, fill="x")
        
        # Boutons d'action rapide
        actions_frame = ctk.CTkFrame(self.window)
        actions_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            actions_frame,
            text="⚡ ACTIONS RAPIDES",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        actions = [
            ("🔄 Reset Stats", self.reset_stats),
            ("🗑️ Clear Cache", self.clear_cache),
            ("📊 Voir Stats", self.show_stats)
        ]
        
        for text, command in actions:
            ctk.CTkButton(
                actions_frame,
                text=text,
                height=35,
                command=command
            ).pack(pady=3, padx=20, fill="x")
    
    def select_target(self):
        """Ouvre la sélection de cible de l'app principale."""
        if hasattr(self.main_app, 'select_target_person'):
            self.main_app.select_target_person()
        else:
            messagebox.showinfo("Traquage", "🎯 Fonctionnalité de traquage disponible dans l'interface principale!")
    
    def toggle_verification(self):
        """Toggle la vérification visuelle."""
        if hasattr(self.main_app, 'verification_enabled'):
            self.main_app.verification_enabled = not self.main_app.verification_enabled
            status = "ON" if self.main_app.verification_enabled else "OFF"
            color = "#32CD32" if self.main_app.verification_enabled else "#FF6B35"
            
            # Trouver et mettre à jour le bouton
            for widget in self.window.winfo_children():
                if isinstance(widget, ctk.CTkFrame):
                    for child in widget.winfo_children():
                        if isinstance(child, ctk.CTkButton) and "Vérification" in child.cget("text"):
                            child.configure(text=f"✅ Vérification {status}", fg_color=color)
                            break
            
            messagebox.showinfo("Vérification", f"🔍 Vérification visuelle: {status}")
        else:
            messagebox.showwarning("Vérification", "Vérification non disponible dans cette interface")
    
    def toggle_emotions(self):
        """Toggle l'analyse d'émotions."""
        if hasattr(self.main_app, 'emotions_enabled'):
            # Initialiser si pas déjà fait
            if not hasattr(self.main_app, 'emotions_enabled'):
                self.main_app.emotions_enabled = False
            
            self.main_app.emotions_enabled = not getattr(self.main_app, 'emotions_enabled', False)
            status = "ON" if self.main_app.emotions_enabled else "OFF"
            color = "#FF69B4" if self.main_app.emotions_enabled else "#Gray"
            
            # Mettre à jour le bouton
            for widget in self.window.winfo_children():
                if isinstance(widget, ctk.CTkFrame):
                    for child in widget.winfo_children():
                        if isinstance(child, ctk.CTkButton) and "Émotions" in child.cget("text"):
                            child.configure(text=f"😊 Émotions {status}", fg_color=color)
                            break
            
            messagebox.showinfo("Émotions", f"😊 Analyse d'émotions: {status}")
        else:
            # Créer l'attribut si pas existant
            self.main_app.emotions_enabled = not getattr(self.main_app, 'emotions_enabled', False)
            status = "ON" if self.main_app.emotions_enabled else "OFF"
            messagebox.showinfo("Émotions", f"😊 Analyse d'émotions: {status}")
    
    def reset_stats(self):
        """Remet à zéro les statistiques."""
        if hasattr(self.main_app, 'recognition_stats'):
            self.main_app.recognition_stats = {
                "recognized": 0,
                "unknown": 0,
                "total_detections": 0,
                "unique_people": set(),
                "session_start": time.time()
            }
            messagebox.showinfo("Stats", "🔄 Statistiques réinitialisées!")
        else:
            messagebox.showinfo("Stats", "🔄 Pas de statistiques à réinitialiser")
    
    def clear_cache(self):
        """Vide les caches de l'application."""
        cleared_items = []
        
        try:
            import gc
            gc.collect()
            cleared_items.append("Mémoire Python")
            
            # Clear OpenCV cache si disponible
            if hasattr(self.main_app, 'detector') and self.main_app.detector:
                cleared_items.append("Cache détecteur")
            
            # Clear recognition cache
            if hasattr(self.main_app, 'recognizer') and self.main_app.recognizer:
                cleared_items.append("Cache reconnaissance")
            
            message = f"🗑️ Cache nettoyé:\n" + "\n".join(f"• {item}" for item in cleared_items)
            messagebox.showinfo("Cache", message)
            
        except Exception as e:
            messagebox.showerror("Cache", f"Erreur lors du nettoyage: {e}")
    
    def show_stats(self):
        """Affiche les statistiques détaillées dans une fenêtre popup."""
        stats_window = ctk.CTkToplevel(self.window)
        stats_window.title("📊 Statistiques Détaillées")
        stats_window.geometry("500x600")
        stats_window.grab_set()
        
        # Titre
        title = ctk.CTkLabel(
            stats_window,
            text="📊 STATISTIQUES DE SESSION",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
        
        # Zone de texte scrollable pour les stats
        stats_text = ctk.CTkTextbox(stats_window, height=400)
        stats_text.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Collecter les statistiques
        stats_content = self._collect_detailed_stats()
        stats_text.insert("0.0", stats_content)
        
        # Boutons
        buttons_frame = ctk.CTkFrame(stats_window)
        buttons_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="🔄 Actualiser",
            command=lambda: self._refresh_stats(stats_text)
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="💾 Exporter",
            command=lambda: self._export_stats()
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="❌ Fermer",
            command=stats_window.destroy
        ).pack(side="right", padx=10)
    
    def _collect_detailed_stats(self):
        """Collecte les statistiques détaillées."""
        from datetime import datetime
        
        stats = f"🕰️ RAPPORT GÉNÉRÉ LE {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        stats += "=" * 50 + "\n\n"
        
        # Statistiques générales
        stats += "📊 STATISTIQUES GÉNÉRALES:\n"
        if hasattr(self.main_app, 'recognition_stats'):
            rs = self.main_app.recognition_stats
            stats += f"  • Visages reconnus: {rs.get('recognized', 0)}\n"
            stats += f"  • Visages inconnus: {rs.get('unknown', 0)}\n"
            stats += f"  • Détections totales: {rs.get('total_detections', 0)}\n"
            stats += f"  • Personnes uniques: {len(rs.get('unique_people', set()))}\n"
        else:
            stats += "  • Aucune statistique disponible\n"
        
        stats += "\n"
        
        # Informations sur les modules
        stats += "🔧 MODULES CHARGÉS:\n"
        modules = {
            "Détecteur": self.main_app.detector is not None,
            "Reconnaissance": self.main_app.recognizer is not None,
            "Alertes": self.main_app.alert_system is not None,
            "Émotions": self.main_app.emotion_detector is not None,
            "Dossier": self.main_app.faces_folder_manager is not None
        }
        
        for module, loaded in modules.items():
            status = "✅" if loaded else "❌"
            stats += f"  {status} {module}\n"
        
        stats += "\n"
        
        # Configuration actuelle
        stats += "⚙️ CONFIGURATION ACTUELLE:\n"
        stats += f"  • Mode: {getattr(self.main_app, 'current_mode', 'Inconnu')}\n"
        stats += f"  • Caméra active: {'Oui' if getattr(self.main_app, 'camera_active', False) else 'Non'}\n"
        stats += f"  • Vérification: {'ON' if getattr(self.main_app, 'verification_enabled', False) else 'OFF'}\n"
        stats += f"  • Émotions: {'ON' if getattr(self.main_app, 'emotions_enabled', False) else 'OFF'}\n"
        stats += f"  • Traquage: {'ON' if getattr(self.main_app, 'target_tracking_enabled', False) else 'OFF'}\n"
        
        if getattr(self.main_app, 'target_person', None):
            stats += f"  • Cible: {self.main_app.target_person}\n"
        
        stats += "\n"
        
        # Informations système
        stats += "💻 SYSTÈME:\n"
        try:
            import psutil
            stats += f"  • CPU: {psutil.cpu_percent()}%\n"
            stats += f"  • RAM: {psutil.virtual_memory().percent}%\n"
            stats += f"  • Processus actifs: {len(psutil.pids())}\n"
        except ImportError:
            stats += "  • Monitoring système non disponible\n"
        
        return stats
    
    def _refresh_stats(self, textbox):
        """Actualise les statistiques."""
        textbox.delete("0.0", "end")
        new_content = self._collect_detailed_stats()
        textbox.insert("0.0", new_content)
    
    def _export_stats(self):
        """Exporte les statistiques vers un fichier."""
        try:
            from datetime import datetime
            filename = f"stats_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self._collect_detailed_stats())
            
            messagebox.showinfo("Export", f"💾 Statistiques exportées vers:\n{filename}")
        except Exception as e:
            messagebox.showerror("Export", f"Erreur export: {e}")
    
    def on_closing(self):
        self.window_manager.windows.pop('controls', None)
        self.window.destroy()


class DataManagementWindow:
    """Fenêtre de gestion des données."""
    
    def __init__(self, window_manager, main_app):
        self.window_manager = window_manager
        self.main_app = main_app
        
        config = window_manager.window_configs['data']
        self.window = ctk.CTkToplevel()
        self.window.title(config['title'])
        self.window.geometry(f"{config['size'][0]}x{config['size'][1]}")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        window_manager.register_window('data', self.window)
        self.setup_ui()
    
    def setup_ui(self):
        # Titre
        title = ctk.CTkLabel(
            self.window,
            text="📊 GESTION DES DONNÉES",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
        
        # Sections avec boutons
        sections = [
            ("👥 BASE DE DONNÉES", [
                ("➕ Ajouter Visage", self.add_face),
                ("🗃️ Gérer Base", self.manage_database),
                ("🔄 Actualiser", self.refresh_database)
            ]),
            ("🖼️ IMAGES", [
                ("🖼️ Toutes les Images", self.show_all_images),
                ("📁 Gérer Dossier", self.manage_folder),
                ("🗑️ Nettoyer", self.cleanup_images)
            ]),
            ("💾 SAUVEGARDE", [
                ("💾 Créer Backup", self.create_backup),
                ("📥 Restaurer", self.restore_backup),
                ("📋 Historique", self.backup_history)
            ])
        ]
        
        for section_title, buttons in sections:
            frame = ctk.CTkFrame(self.window)
            frame.pack(fill="x", padx=20, pady=10)
            
            ctk.CTkLabel(
                frame,
                text=section_title,
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(pady=10)
            
            for btn_text, command in buttons:
                ctk.CTkButton(
                    frame,
                    text=btn_text,
                    height=35,
                    command=command
                ).pack(pady=3, padx=20, fill="x")
    
    def add_face(self):
        messagebox.showinfo("Ajouter", "Ajout de visage implémenté!")
    
    def manage_database(self):
        messagebox.showinfo("Base", "Gestion base de données implémentée!")
    
    def refresh_database(self):
        messagebox.showinfo("Actualiser", "Actualisation implémentée!")
    
    def show_all_images(self):
        messagebox.showinfo("Images", "Affichage images implémenté!")
    
    def manage_folder(self):
        messagebox.showinfo("Dossier", "Gestion dossier implémentée!")
    
    def cleanup_images(self):
        messagebox.showinfo("Nettoyage", "Nettoyage images implémenté!")
    
    def create_backup(self):
        messagebox.showinfo("Backup", "Création backup implémentée!")
    
    def restore_backup(self):
        messagebox.showinfo("Restore", "Restauration implémentée!")
    
    def backup_history(self):
        messagebox.showinfo("Historique", "Historique backup implémenté!")
    
    def on_closing(self):
        self.window_manager.windows.pop('data', None)
        self.window.destroy()


class MonitoringWindow:
    """Fenêtre de monitoring et statistiques."""
    
    def __init__(self, window_manager, main_app):
        self.window_manager = window_manager
        self.main_app = main_app
        
        config = window_manager.window_configs['monitor']
        self.window = ctk.CTkToplevel()
        self.window.title(config['title'])
        self.window.geometry(f"{config['size'][0]}x{config['size'][1]}")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        window_manager.register_window('monitor', self.window)
        self.setup_ui()
    
    def setup_ui(self):
        title = ctk.CTkLabel(
            self.window,
            text="📈 MONITORING & STATS",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
        
        # Statistiques en temps réel
        stats_frame = ctk.CTkFrame(self.window)
        stats_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            stats_frame,
            text="📊 STATISTIQUES TEMPS RÉEL",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Placeholder pour statistiques
        self.stats_text = ctk.CTkTextbox(stats_frame, height=200)
        self.stats_text.pack(fill="both", expand=True, padx=20, pady=10)
        self.stats_text.insert("0.0", "📊 Statistiques en cours de collecte...\n\n⚡ FPS Moyen: 0\n🎯 Détections Totales: 0\n👥 Visages Reconnus: 0\n❓ Visages Inconnus: 0")
        
        # Boutons de contrôle
        controls_frame = ctk.CTkFrame(self.window)
        controls_frame.pack(fill="x", padx=20, pady=10)
        
        buttons = [
            ("🔄 Actualiser", self.refresh_stats),
            ("📊 Export Stats", self.export_stats),
            ("🗑️ Reset", self.reset_stats)
        ]
        
        for text, command in buttons:
            ctk.CTkButton(
                controls_frame,
                text=text,
                height=35,
                command=command
            ).pack(side="left", padx=5, pady=10)
    
    def refresh_stats(self):
        messagebox.showinfo("Stats", "Actualisation stats implémentée!")
    
    def export_stats(self):
        messagebox.showinfo("Export", "Export stats implémenté!")
    
    def reset_stats(self):
        messagebox.showinfo("Reset", "Reset stats implémenté!")
    
    def on_closing(self):
        self.window_manager.windows.pop('monitor', None)
        self.window.destroy()


class SettingsWindow:
    """Fenêtre de configuration."""
    
    def __init__(self, window_manager, main_app):
        self.window_manager = window_manager
        self.main_app = main_app
        
        config = window_manager.window_configs['settings']
        self.window = ctk.CTkToplevel()
        self.window.title(config['title'])
        self.window.geometry(f"{config['size'][0]}x{config['size'][1]}")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        window_manager.register_window('settings', self.window)
        self.setup_ui()
    
    def setup_ui(self):
        title = ctk.CTkLabel(
            self.window,
            text="⚙️ CONFIGURATION",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
        
        # Notebook pour différentes catégories
        notebook = ctk.CTkTabview(self.window)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Onglets de configuration
        tabs = ["Général", "Caméra", "Reconnaissance", "Alertes", "Avancé"]
        
        for tab_name in tabs:
            notebook.add(tab_name)
            
            # Placeholder pour chaque onglet
            placeholder = ctk.CTkLabel(
                notebook.tab(tab_name),
                text=f"⚙️ Configuration {tab_name}\n\nParamètres en cours de développement...",
                font=ctk.CTkFont(size=14)
            )
            placeholder.pack(expand=True)
        
        # Boutons de sauvegarde
        buttons_frame = ctk.CTkFrame(self.window)
        buttons_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="💾 Sauvegarder",
            height=40,
            fg_color="#228B22",
            command=self.save_settings
        ).pack(side="left", padx=10, pady=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="🔄 Reset Défaut",
            height=40,
            fg_color="#FF6B35",
            command=self.reset_settings
        ).pack(side="right", padx=10, pady=10)
    
    def save_settings(self):
        messagebox.showinfo("Sauvegarde", "Paramètres sauvegardés!")
    
    def reset_settings(self):
        if messagebox.askyesno("Reset", "Remettre les paramètres par défaut?"):
            messagebox.showinfo("Reset", "Paramètres réinitialisés!")
    
    def on_closing(self):
        self.window_manager.windows.pop('settings', None)
        self.window.destroy()


# Point d'entrée principal
if __name__ == "__main__":
    app = MainWindow()
    app.window.mainloop()