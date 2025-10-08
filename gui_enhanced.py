#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Interface graphique améliorée avec base de données SQLite et système d'alertes.

Author: Hopper Cerly
Date: 2025-09-28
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
from face_recognizer_enhanced import FaceRecognizerEnhanced
from utils import get_camera_list, create_directories

# Configuration de l'apparence
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class FacialRecognitionAppEnhanced:
    """Application améliorée avec SQLite et alertes sonores."""
    
    def __init__(self):
        """Initialise l'application."""
        self.window = ctk.CTk()
        self.window.title("🚀 Reconnaissance Faciale Cerdo - Version Pro")
        self.window.geometry("1400x900")
        self.window.resizable(True, True)
        
        # Variables
        self.camera_active = False
        self.cap = None
        self.detector = None
        self.recognizer = None
        self.current_mode = "detection"
        
        # Interface
        self.setup_ui()
        
        # Initialiser les composants
        self.init_recognition_components()
        
        # Thread de mise à jour
        self.update_thread_running = False
        
    def setup_ui(self):
        """Configure l'interface utilisateur."""
        # Configuration de la grille
        self.window.grid_columnconfigure(1, weight=1)
        self.window.grid_rowconfigure(0, weight=1)
        
        # Panels
        self.create_sidebar()
        self.create_main_panel()
        self.create_info_panel()
        
    def create_sidebar(self):
        """Crée le panneau latéral."""
        self.sidebar_frame = ctk.CTkFrame(self.window, width=300, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(10, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="🚀 Reconnaissance\nFaciale Cerdo PRO",
            font=ctk.CTkFont(size=22, weight="bold"),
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
        
        # Bouton caméra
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
            text="🧠 Reconnaissance + Alertes",
            variable=self.mode_var,
            value="recognition",
            command=self.change_mode
        )
        self.mode_recognition.grid(row=5, column=0, padx=20, pady=5, sticky="w")
        
        # Séparateur
        self.separator = ctk.CTkFrame(self.sidebar_frame, height=2)
        self.separator.grid(row=6, column=0, padx=20, pady=20, sticky="ew")
        
        # Base de données
        self.db_label = ctk.CTkLabel(self.sidebar_frame, text="Base de données SQLite:", font=ctk.CTkFont(size=14, weight="bold"))
        self.db_label.grid(row=7, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.add_face_button = ctk.CTkButton(
            self.sidebar_frame,
            text="➕ Ajouter Visage",
            command=self.add_face_dialog,
            height=32
        )
        self.add_face_button.grid(row=8, column=0, padx=20, pady=5, sticky="ew")
        
        self.list_faces_button = ctk.CTkButton(
            self.sidebar_frame,
            text="📋 Liste Visages",
            command=self.show_faces_dialog,
            height=32
        )
        self.list_faces_button.grid(row=9, column=0, padx=20, pady=5, sticky="ew")
        
        self.train_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🎓 Entraîner Dossier",
            command=self.train_from_folder_dialog,
            height=32
        )
        self.train_button.grid(row=10, column=0, padx=20, pady=5, sticky="ew")
        
        # Alertes
        self.alerts_label = ctk.CTkLabel(self.sidebar_frame, text="Système d'alertes:", font=ctk.CTkFont(size=14, weight="bold"))
        self.alerts_label.grid(row=11, column=0, padx=20, pady=(20, 5), sticky="w")
        
        self.view_alerts_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🚨 Voir Alertes",
            command=self.view_alerts_dialog,
            height=32
        )
        self.view_alerts_button.grid(row=12, column=0, padx=20, pady=5, sticky="ew")
        
        self.export_button = ctk.CTkButton(
            self.sidebar_frame,
            text="📊 Exporter Données",
            command=self.export_data_dialog,
            height=32
        )
        self.export_button.grid(row=13, column=0, padx=20, pady=5, sticky="ew")
        
        # Actions
        self.clear_db_button = ctk.CTkButton(
            self.sidebar_frame,
            text="🗑️ Vider BDD",
            command=self.clear_database_dialog,
            height=32,
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray80", "gray20")
        )
        self.clear_db_button.grid(row=14, column=0, padx=20, pady=5, sticky="ew")
        
        # Informations
        self.system_button = ctk.CTkButton(
            self.sidebar_frame,
            text="ℹ️ Infos Système",
            command=self.show_system_info,
            height=32,
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray80", "gray20")
        )
        self.system_button.grid(row=15, column=0, padx=20, pady=5, sticky="ew")
        
        # Apparence
        self.appearance_label = ctk.CTkLabel(self.sidebar_frame, text="Apparence:", anchor="w")
        self.appearance_label.grid(row=16, column=0, padx=20, pady=(20, 0), sticky="w")
        
        self.appearance_optionmenu = ctk.CTkOptionMenu(
            self.sidebar_frame,
            values=["Dark", "Light", "System"],
            command=self.change_appearance_mode_event
        )
        self.appearance_optionmenu.grid(row=17, column=0, padx=20, pady=(10, 20), sticky="ew")
        
    def create_main_panel(self):
        """Crée le panneau principal."""
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.grid(row=0, column=1, padx=(20, 20), pady=(20, 10), sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Zone vidéo
        self.video_frame = ctk.CTkFrame(self.main_frame)
        self.video_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.video_frame.grid_columnconfigure(0, weight=1)
        self.video_frame.grid_rowconfigure(0, weight=1)
        
        # Label vidéo
        self.video_label = ctk.CTkLabel(
            self.video_frame,
            text="🚀 Reconnaissance Faciale Pro avec SQLite et Alertes\n\n📹 Appuyez sur 'Démarrer Caméra'\n\n🎯 Mode détection: Détecte les visages\n🧠 Mode reconnaissance: Identifie + Sons + Sauvegarde automatique\n\n💾 Base de données SQLite pour stockage professionnel\n🔊 Alertes sonores différenciées (connu/inconnu)\n📸 Sauvegarde automatique des visages inconnus",
            font=ctk.CTkFont(size=16),
            text_color="gray50"
        )
        self.video_label.grid(row=0, column=0, padx=20, pady=20)
        
    def create_info_panel(self):
        """Crée le panneau d'informations."""
        self.info_frame = ctk.CTkFrame(self.window, height=120)
        self.info_frame.grid(row=1, column=1, padx=(20, 20), pady=(10, 20), sticky="ew")
        self.info_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Statistiques étendues
        self.faces_detected_label = ctk.CTkLabel(
            self.info_frame,
            text="🎯 Visages détectés: 0",
            font=ctk.CTkFont(size=14)
        )
        self.faces_detected_label.grid(row=0, column=0, padx=15, pady=10)
        
        self.known_faces_label = ctk.CTkLabel(
            self.info_frame,
            text="🧠 Visages en BDD: 0",
            font=ctk.CTkFont(size=14)
        )
        self.known_faces_label.grid(row=0, column=1, padx=15, pady=10)
        
        self.alerts_label = ctk.CTkLabel(
            self.info_frame,
            text="🚨 Alertes: 0",
            font=ctk.CTkFont(size=14)
        )
        self.alerts_label.grid(row=0, column=2, padx=15, pady=10)
        
        self.fps_label = ctk.CTkLabel(
            self.info_frame,
            text="⚡ FPS: 0",
            font=ctk.CTkFont(size=14)
        )
        self.fps_label.grid(row=0, column=3, padx=15, pady=10)
        
        # Ligne 2 - Statistiques supplémentaires
        self.session_label = ctk.CTkLabel(
            self.info_frame,
            text="📊 Session: Inactive",
            font=ctk.CTkFont(size=12)
        )
        self.session_label.grid(row=1, column=0, padx=15, pady=5)
        
        self.unknown_count_label = ctk.CTkLabel(
            self.info_frame,
            text="❓ Inconnus: 0",
            font=ctk.CTkFont(size=12)
        )
        self.unknown_count_label.grid(row=1, column=1, padx=15, pady=5)
        
        self.known_count_label = ctk.CTkLabel(
            self.info_frame,
            text="✅ Connus: 0",
            font=ctk.CTkFont(size=12)
        )
        self.known_count_label.grid(row=1, column=2, padx=15, pady=5)
        
        self.db_size_label = ctk.CTkLabel(
            self.info_frame,
            text="💾 BDD: 0 MB",
            font=ctk.CTkFont(size=12)
        )
        self.db_size_label.grid(row=1, column=3, padx=15, pady=5)
        
    def init_recognition_components(self):
        """Initialise les composants de reconnaissance."""
        try:
            create_directories("data")
            self.detector = FaceDetector()
            self.recognizer = FaceRecognizerEnhanced()
            
            self.update_status("✅ Système Pro initialisé")
            self.update_interface_stats()
            
        except Exception as e:
            self.update_status(f"❌ Erreur: {str(e)}")
            messagebox.showerror("Erreur", f"Impossible d'initialiser:\n{str(e)}")
    
    def update_status(self, status):
        """Met à jour le statut."""
        self.status_label.configure(text=f"📱 Status: {status}")
        self.window.update()
    
    def update_interface_stats(self):
        """Met à jour toutes les statistiques de l'interface."""
        if self.recognizer:
            try:
                # Statistiques détaillées
                stats = self.recognizer.get_detailed_stats()
                
                # Base de données
                db_stats = stats['database']
                self.known_faces_label.configure(text=f"🧠 Visages en BDD: {db_stats['total_persons']}")
                
                # Alertes
                alert_stats = stats['alerts']
                total_alerts = alert_stats['unknown_faces'] + alert_stats['known_faces']
                self.alerts_label.configure(text=f"🚨 Alertes: {total_alerts}")
                
                # Session
                session_stats = stats['session']
                if self.recognizer.current_session_id:
                    self.session_label.configure(text=f"📊 Session: {self.recognizer.current_session_id}")
                    self.unknown_count_label.configure(text=f"❓ Inconnus: {session_stats['unknown_faces']}")
                    self.known_count_label.configure(text=f"✅ Connus: {session_stats['known_faces']}")
                else:
                    self.session_label.configure(text="📊 Session: Inactive")
                
                # Taille de la base de données
                db_info = self.recognizer.db.get_database_info()
                db_size = db_info['database_size_mb']
                self.db_size_label.configure(text=f"💾 BDD: {db_size:.2f} MB")
                
            except Exception as e:
                self.update_status(f"Erreur stats: {str(e)}")
    
    def change_mode(self):
        """Change le mode de fonctionnement."""
        self.current_mode = self.mode_var.get()
        
        if self.current_mode == "recognition" and len(self.recognizer.list_known_faces()) == 0:
            messagebox.showwarning(
                "Avertissement", 
                "🚨 Aucun visage dans la base de données!\n\nAjoutez des visages pour utiliser la reconnaissance avec alertes."
            )
            self.mode_var.set("detection")
            self.current_mode = "detection"
            return
        
        mode_text = "🔍 Détection" if self.current_mode == "detection" else "🧠 Reconnaissance + Alertes"
        self.update_status(f"Mode: {mode_text}")
        
        # Configurer les alertes selon le mode
        if hasattr(self.recognizer, 'alert_system'):
            self.recognizer.alert_system.configure(
                play_sounds=(self.current_mode == "recognition"),
                save_unknown_faces=(self.current_mode == "recognition")
            )
    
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
            
            # Démarrer une session de reconnaissance si en mode reconnaissance
            if self.current_mode == "recognition":
                self.recognizer.start_recognition_session('gui_recognition')
                self.update_status("🚨 Reconnaissance active avec alertes")
            else:
                self.update_status("📹 Détection simple active")
            
            # Thread de mise à jour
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
        
        # Terminer la session
        if hasattr(self.recognizer, 'current_session_id') and self.recognizer.current_session_id:
            self.recognizer.end_recognition_session()
        
        self.camera_button.configure(text="📹 Démarrer Caméra", fg_color="#1f538d", hover_color="#14375e")
        self.update_status("⏹️ Caméra arrêtée")
        
        # Réinitialiser l'affichage
        self.video_label.configure(
            image=None,
            text="🚀 Reconnaissance Faciale Pro avec SQLite et Alertes\n\n📹 Appuyez sur 'Démarrer Caméra'\n\n🎯 Mode détection: Détecte les visages\n🧠 Mode reconnaissance: Identifie + Sons + Sauvegarde automatique\n\n💾 Base de données SQLite pour stockage professionnel\n🔊 Alertes sonores différenciées (connu/inconnu)\n📸 Sauvegarde automatique des visages inconnus"
        )
        
        # Mettre à jour les stats finales
        self.update_interface_stats()
    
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
                else:
                    processed_frame, face_count = self.process_recognition(frame)
                
                # Affichage
                display_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                display_frame = cv2.resize(display_frame, (640, 480))
                
                image = Image.fromarray(display_frame)
                photo = ImageTk.PhotoImage(image)
                
                # Mise à jour interface (thread-safe)
                self.window.after(0, lambda p=photo, c=face_count: self.update_video_display(p, c))
                
                # FPS
                fps_counter += 1
                if fps_counter % 30 == 0:
                    fps = 30 / (time.time() - fps_start_time)
                    self.window.after(0, lambda f=fps: self.fps_label.configure(text=f"⚡ FPS: {f:.1f}"))
                    fps_start_time = time.time()
                
                # Mise à jour stats périodique
                if fps_counter % 60 == 0:  # Toutes les 60 frames
                    self.window.after(0, self.update_interface_stats)
                
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                print(f"Erreur vidéo: {e}")
                break
    
    def update_video_display(self, photo, face_count):
        """Met à jour l'affichage vidéo."""
        self.video_label.configure(image=photo, text="")
        self.video_label.image = photo
        self.faces_detected_label.configure(text=f"🎯 Visages détectés: {face_count}")
    
    def process_detection(self, frame):
        """Traite une frame en mode détection."""
        faces = self.detector.detect_faces_in_frame(frame)
        processed_frame = self.detector.draw_faces_on_image(frame, faces)
        return processed_frame, len(faces)
    
    def process_recognition(self, frame):
        """Traite une frame en mode reconnaissance avec alertes."""
        # Utiliser la méthode du recognizer enhanced qui gère les alertes
        results = self.recognizer._process_frame_recognition(frame, save_alerts=True)
        
        # Dessiner les résultats
        processed_frame = frame.copy()
        for result in results:
            x, y, w, h = result['location']
            name = result['name']
            confidence = result['confidence']
            
            color = (0, 255, 0) if name != "Inconnu" else (0, 0, 255)
            cv2.rectangle(processed_frame, (x, y), (x+w, y+h), color, 2)
            
            label = f"{name} ({confidence:.2f})"
            cv2.putText(processed_frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return processed_frame, len(results)
    
    def add_face_dialog(self):
        """Dialogue pour ajouter un visage."""
        file_path = filedialog.askopenfilename(
            title="Sélectionner une image",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")]
        )
        
        if not file_path:
            return
        
        name = simpledialog.askstring("Nom", "Entrez le nom de la personne:")
        if not name:
            return
        
        try:
            self.update_status("➕ Ajout en cours...")
            success = self.recognizer.add_face_to_database(file_path, name)
            
            if success:
                messagebox.showinfo("Succès", f"✅ Visage '{name}' ajouté à la base SQLite!")
                self.update_status("✅ Visage ajouté")
                self.update_interface_stats()
            else:
                messagebox.showerror("Erreur", "❌ Impossible d'ajouter le visage.\nVérifiez qu'un visage est visible dans l'image.")
                self.update_status("❌ Échec ajout")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'ajout:\n{str(e)}")
            self.update_status("❌ Erreur")
    
    def show_faces_dialog(self):
        """Affiche la liste des visages."""
        try:
            faces = self.recognizer.list_known_faces()
            stats = self.recognizer.get_recognition_stats()
            
            if not faces:
                messagebox.showinfo("Base de données SQLite", "Aucun visage dans la base de données.")
                return
            
            # Créer une fenêtre personnalisée
            dialog = ctk.CTkToplevel(self.window)
            dialog.title("🗃️ Base de données SQLite - Visages connus")
            dialog.geometry("500x400")
            
            # Label titre
            title = ctk.CTkLabel(dialog, text=f"💾 {len(faces)} visages dans la base SQLite", 
                               font=ctk.CTkFont(size=16, weight="bold"))
            title.pack(pady=20)
            
            # Zone de texte
            textbox = ctk.CTkTextbox(dialog, height=300)
            textbox.pack(padx=20, pady=10, fill="both", expand=True)
            
            # Contenu
            content = "Visages enregistrés:\n" + "="*40 + "\n\n"
            for i, face in enumerate(faces, 1):
                count = stats.get(face, 0)
                content += f"{i:2d}. {face} ({count} détections)\n"
            
            textbox.insert("1.0", content)
            textbox.configure(state="disabled")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la lecture de la base:\n{str(e)}")
    
    def train_from_folder_dialog(self):
        """Dialogue pour entraîner à partir d'un dossier."""
        folder_path = filedialog.askdirectory(title="Sélectionner le dossier d'entraînement")
        
        if not folder_path:
            return
        
        result = messagebox.askyesno(
            "Entraînement SQLite",
            f"📚 Entraîner à partir du dossier:\n{folder_path}\n\n🗂️ Structure attendue:\ndossier/\n  personne1/\n    photo1.jpg\n  personne2/\n    photo1.jpg\n\n💾 Les données seront stockées en SQLite.\n\nContinuer?"
        )
        
        if result:
            try:
                self.update_status("🎓 Entraînement SQLite...")
                self.recognizer.train_model(folder_path)
                messagebox.showinfo("Succès", "✅ Entraînement terminé!\nDonnées stockées en base SQLite.")
                self.update_status("✅ Entraînement terminé")
                self.update_interface_stats()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'entraînement:\n{str(e)}")
                self.update_status("❌ Erreur entraînement")
    
    def view_alerts_dialog(self):
        """Affiche les alertes."""
        try:
            stats = self.recognizer.get_detailed_stats()
            alert_stats = stats['alerts']
            
            # Créer une fenêtre pour les alertes
            dialog = ctk.CTkToplevel(self.window)
            dialog.title("🚨 Système d'alertes")
            dialog.geometry("600x500")
            
            # Titre
            title = ctk.CTkLabel(dialog, text="🚨 Statistiques des alertes", 
                               font=ctk.CTkFont(size=18, weight="bold"))
            title.pack(pady=20)
            
            # Contenu
            textbox = ctk.CTkTextbox(dialog, height=350)
            textbox.pack(padx=20, pady=10, fill="both", expand=True)
            
            content = "SYSTÈME D'ALERTES CERDO\n" + "="*50 + "\n\n"
            content += f"🔊 Sons joués pour visages inconnus: {alert_stats['unknown_faces']}\n"
            content += f"✅ Sons joués pour visages connus: {alert_stats['known_faces']}\n"
            content += f"📸 Images d'inconnus sauvegardées: {alert_stats['total_saved_unknown']}\n\n"
            
            if alert_stats['last_unknown']:
                content += f"🕐 Dernière alerte inconnu: {alert_stats['last_unknown']}\n"
            if alert_stats['last_known']:
                content += f"🕐 Dernière alerte connu: {alert_stats['last_known']}\n"
            
            content += f"\n⏱️ Session active depuis: {alert_stats['session_duration_minutes']:.1f} minutes\n\n"
            
            # Ratios
            if alert_stats['unknown_ratio'] > 0 or alert_stats['known_ratio'] > 0:
                content += f"📊 Ratio inconnus: {alert_stats['unknown_ratio']:.1%}\n"
                content += f"📊 Ratio connus: {alert_stats['known_ratio']:.1%}\n\n"
            
            content += "🔊 SONS DIFFÉRENCIÉS:\n"
            content += "• Visage inconnu: Bip grave et long (300 Hz, 0.8s)\n"
            content += "• Visage connu: Bip aigu et court (800 Hz, 0.3s)\n\n"
            
            content += "📁 SAUVEGARDE AUTOMATIQUE:\n"
            content += "• Dossier: data/alerts/unknown_faces/\n"
            content += "• Format: YYYY-MM-DD/unknown_TIMESTAMP_face.jpg\n"
            content += "• Contexte: YYYY-MM-DD/unknown_TIMESTAMP_context.jpg\n"
            content += "• Métadonnées: JSON avec horodatage et infos\n"
            
            textbox.insert("1.0", content)
            textbox.configure(state="disabled")
            
            # Boutons d'action
            button_frame = ctk.CTkFrame(dialog)
            button_frame.pack(pady=10, fill="x", padx=20)
            
            cleanup_btn = ctk.CTkButton(
                button_frame, 
                text="🧹 Nettoyer anciennes alertes",
                command=lambda: self.cleanup_alerts()
            )
            cleanup_btn.pack(side="left", padx=10)
            
            export_btn = ctk.CTkButton(
                button_frame,
                text="📤 Exporter résumé",
                command=lambda: self.export_alerts()
            )
            export_btn.pack(side="right", padx=10)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la lecture des alertes:\n{str(e)}")
    
    def cleanup_alerts(self):
        """Nettoie les anciennes alertes."""
        try:
            self.recognizer.alert_system.cleanup_old_alerts()
            messagebox.showinfo("Nettoyage", "🧹 Anciennes alertes nettoyées!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du nettoyage:\n{str(e)}")
    
    def export_alerts(self):
        """Exporte le résumé des alertes."""
        try:
            file_path = filedialog.asksaveasfilename(
                title="Exporter résumé des alertes",
                defaultextension=".json",
                filetypes=[("JSON", "*.json")]
            )
            
            if file_path:
                self.recognizer.alert_system.export_alerts_summary(file_path)
                messagebox.showinfo("Export", f"📤 Résumé exporté vers:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export:\n{str(e)}")
    
    def export_data_dialog(self):
        """Dialogue pour exporter les données."""
        try:
            file_path = filedialog.asksaveasfilename(
                title="Exporter données SQLite",
                defaultextension=".json",
                filetypes=[("JSON", "*.json")]
            )
            
            if file_path:
                self.update_status("📤 Export en cours...")
                self.recognizer.export_data(file_path)
                messagebox.showinfo("Export", f"✅ Données exportées:\n{file_path}\n{file_path.replace('.json', '_alerts.json')}")
                self.update_status("✅ Export terminé")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export:\n{str(e)}")
            self.update_status("❌ Erreur export")
    
    def clear_database_dialog(self):
        """Dialogue pour vider la base de données."""
        result = messagebox.askyesno(
            "Confirmation",
            "⚠️ ATTENTION!\n\nVider la base de données SQLite?\n\n🗑️ Cette action supprimera:\n• Tous les visages connus\n• Tous les encodages\n• Toutes les statistiques\n• Toutes les sessions\n\n❌ Cette action est IRRÉVERSIBLE!"
        )
        
        if result:
            try:
                self.recognizer.clear_database()
                messagebox.showinfo("Succès", "🗑️ Base de données SQLite vidée.")
                self.update_status("🗑️ Base vidée")
                self.update_interface_stats()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors du vidage:\n{str(e)}")
    
    def show_system_info(self):
        """Affiche les informations système."""
        try:
            from utils import get_system_info
            
            info = get_system_info()
            db_info = self.recognizer.db.get_database_info()
            
            message = "=== INFORMATIONS SYSTÈME ===\n\n"
            message += "🖥️ SYSTÈME:\n"
            for key, value in info.items():
                formatted_key = key.replace('_', ' ').title()
                message += f"  {formatted_key}: {value}\n"
            
            message += f"\n💾 BASE DE DONNÉES SQLite:\n"
            message += f"  Chemin: {db_info['database_path']}\n"
            message += f"  Taille: {db_info['database_size_mb']:.2f} MB\n"
            message += f"  Tables: {', '.join(db_info.get('tables', []))}\n"
            
            if 'records_count' in db_info:
                message += f"\n📊 ENREGISTREMENTS:\n"
                for table, count in db_info['records_count'].items():
                    message += f"  {table}: {count}\n"
            
            messagebox.showinfo("Informations Système", message)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur système:\n{str(e)}")
    
    def change_appearance_mode_event(self, new_appearance_mode: str):
        """Change l'apparence."""
        ctk.set_appearance_mode(new_appearance_mode.lower())
    
    def on_closing(self):
        """Gestionnaire de fermeture."""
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
        app = FacialRecognitionAppEnhanced()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication fermée par l'utilisateur.")
    except Exception as e:
        print(f"Erreur fatale: {e}")
        messagebox.showerror("Erreur fatale", f"Une erreur critique s'est produite:\n{str(e)}")


if __name__ == "__main__":
    main()