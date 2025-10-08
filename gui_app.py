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
        self.current_mode = "detection"  # "detection" ou "recognition"
        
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
        self.mode_label = ctk.CTkLabel(self.sidebar_frame, text="Mode:", font=ctk.CTkFont(size=14, weight="bold"))\n        self.mode_label.grid(row=3, column=0, padx=20, pady=(20, 5), sticky="w")\n        \n        self.mode_var = ctk.StringVar(value="detection")\n        self.mode_detection = ctk.CTkRadioButton(\n            self.sidebar_frame,\n            text="🔍 Détection simple",\n            variable=self.mode_var,\n            value="detection",\n            command=self.change_mode\n        )\n        self.mode_detection.grid(row=4, column=0, padx=20, pady=5, sticky="w")\n        \n        self.mode_recognition = ctk.CTkRadioButton(\n            self.sidebar_frame,\n            text="🧠 Reconnaissance",\n            variable=self.mode_var,\n            value="recognition",\n            command=self.change_mode\n        )\n        self.mode_recognition.grid(row=5, column=0, padx=20, pady=5, sticky="w")\n        \n        # Séparateur\n        self.separator = ctk.CTkFrame(self.sidebar_frame, height=2)\n        self.separator.grid(row=6, column=0, padx=20, pady=20, sticky="ew")\n        \n        # Gestion de la base de données\n        self.db_label = ctk.CTkLabel(self.sidebar_frame, text="Base de données:", font=ctk.CTkFont(size=14, weight="bold"))\n        self.db_label.grid(row=7, column=0, padx=20, pady=(10, 5), sticky="w")\n        \n        self.add_face_button = ctk.CTkButton(\n            self.sidebar_frame,\n            text="➕ Ajouter Visage",\n            command=self.add_face_dialog,\n            height=32\n        )\n        self.add_face_button.grid(row=8, column=0, padx=20, pady=5, sticky="ew")\n        \n        self.list_faces_button = ctk.CTkButton(\n            self.sidebar_frame,\n            text="📋 Liste Visages",\n            command=self.show_faces_dialog,\n            height=32\n        )\n        self.list_faces_button.grid(row=9, column=0, padx=20, pady=5, sticky="ew")\n        \n        self.train_button = ctk.CTkButton(\n            self.sidebar_frame,\n            text="🎓 Entraîner Dossier",\n            command=self.train_from_folder_dialog,\n            height=32\n        )\n        self.train_button.grid(row=10, column=0, padx=20, pady=5, sticky="ew")\n        \n        self.clear_db_button = ctk.CTkButton(\n            self.sidebar_frame,\n            text="🗑️ Vider BDD",\n            command=self.clear_database_dialog,\n            height=32,\n            fg_color="transparent",\n            text_color=("gray10", "gray90"),\n            hover_color=("gray80", "gray20")\n        )\n        self.clear_db_button.grid(row=11, column=0, padx=20, pady=5, sticky="ew")\n        \n        # Informations système\n        self.system_button = ctk.CTkButton(\n            self.sidebar_frame,\n            text="ℹ️ Infos Système",\n            command=self.show_system_info,\n            height=32,\n            fg_color="transparent",\n            text_color=("gray10", "gray90"),\n            hover_color=("gray80", "gray20")\n        )\n        self.system_button.grid(row=12, column=0, padx=20, pady=5, sticky="ew")\n        \n        # Switch d'apparence\n        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Apparence:", anchor="w")\n        self.appearance_mode_label.grid(row=13, column=0, padx=20, pady=(20, 0), sticky="w")\n        \n        self.appearance_mode_optionmenu = ctk.CTkOptionMenu(\n            self.sidebar_frame,\n            values=["Dark", "Light", "System"],\n            command=self.change_appearance_mode_event\n        )\n        self.appearance_mode_optionmenu.grid(row=14, column=0, padx=20, pady=(10, 20), sticky="ew")\n        \n    def create_main_panel(self):\n        """Crée le panneau principal avec l'affichage vidéo."""\n        self.main_frame = ctk.CTkFrame(self.window)\n        self.main_frame.grid(row=0, column=1, padx=(20, 20), pady=(20, 10), sticky="nsew")\n        self.main_frame.grid_columnconfigure(0, weight=1)\n        self.main_frame.grid_rowconfigure(0, weight=1)\n        \n        # Zone d'affichage vidéo\n        self.video_frame = ctk.CTkFrame(self.main_frame)\n        self.video_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")\n        self.video_frame.grid_columnconfigure(0, weight=1)\n        self.video_frame.grid_rowconfigure(0, weight=1)\n        \n        # Label pour la vidéo\n        self.video_label = ctk.CTkLabel(\n            self.video_frame,\n            text="📹 Appuyez sur 'Démarrer Caméra' pour commencer\\n\\n🎯 Mode: Détection de visages\\n\\n💡 Ajoutez des visages à la base de données\\npour utiliser la reconnaissance",\n            font=ctk.CTkFont(size=16),\n            text_color="gray50"\n        )\n        self.video_label.grid(row=0, column=0, padx=20, pady=20)\n        \n    def create_info_panel(self):\n        """Crée le panneau d'informations en bas."""\n        self.info_frame = ctk.CTkFrame(self.window, height=100)\n        self.info_frame.grid(row=1, column=1, padx=(20, 20), pady=(10, 20), sticky="ew")\n        self.info_frame.grid_columnconfigure((0, 1, 2), weight=1)\n        \n        # Statistiques\n        self.faces_detected_label = ctk.CTkLabel(\n            self.info_frame,\n            text="🎯 Visages détectés: 0",\n            font=ctk.CTkFont(size=14)\n        )\n        self.faces_detected_label.grid(row=0, column=0, padx=20, pady=10)\n        \n        self.known_faces_label = ctk.CTkLabel(\n            self.info_frame,\n            text="🧠 Visages connus: 0",\n            font=ctk.CTkFont(size=14)\n        )\n        self.known_faces_label.grid(row=0, column=1, padx=20, pady=10)\n        \n        self.fps_label = ctk.CTkLabel(\n            self.info_frame,\n            text="⚡ FPS: 0",\n            font=ctk.CTkFont(size=14)\n        )\n        self.fps_label.grid(row=0, column=2, padx=20, pady=10)\n        \n    def init_recognition_components(self):\n        """Initialise les composants de reconnaissance faciale."""\n        try:\n            create_directories("data")\n            self.detector = FaceDetector()\n            self.recognizer = FaceRecognizerOffline()\n            \n            self.update_status("✅ Composants initialisés")\n            self.update_known_faces_count()\n            \n        except Exception as e:\n            self.update_status(f"❌ Erreur: {str(e)}")\n            messagebox.showerror("Erreur", f"Impossible d'initialiser les composants:\\n{str(e)}")\n    \n    def update_status(self, status):\n        """Met à jour le statut affiché."""\n        self.status_label.configure(text=f"📱 Status: {status}")\n        self.window.update()\n    \n    def update_known_faces_count(self):\n        """Met à jour le nombre de visages connus."""\n        if self.recognizer:\n            count = len(self.recognizer.list_known_faces())\n            self.known_faces_label.configure(text=f"🧠 Visages connus: {count}")\n    \n    def change_mode(self):\n        """Change le mode de fonctionnement."""\n        self.current_mode = self.mode_var.get()\n        mode_text = "🔍 Détection" if self.current_mode == "detection" else "🧠 Reconnaissance"\n        \n        if self.current_mode == "recognition" and len(self.recognizer.list_known_faces()) == 0:\n            messagebox.showwarning(\n                "Avertissement", \n                "Aucun visage dans la base de données!\\nAjoutez d'abord des visages pour utiliser la reconnaissance."\n            )\n            self.mode_var.set("detection")\n            self.current_mode = "detection"\n            return\n            \n        self.update_status(f"Mode: {mode_text}")\n    \n    def toggle_camera(self):\n        """Active/désactive la caméra."""\n        if not self.camera_active:\n            self.start_camera()\n        else:\n            self.stop_camera()\n    \n    def start_camera(self):\n        """Démarre la caméra."""\n        cameras = get_camera_list()\n        \n        if not cameras:\n            messagebox.showerror("Erreur", "Aucune caméra détectée!")\n            return\n        \n        try:\n            self.cap = cv2.VideoCapture(cameras[0])\n            if not self.cap.isOpened():\n                raise RuntimeError("Impossible d'ouvrir la caméra")\n            \n            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)\n            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)\n            \n            self.camera_active = True\n            self.update_thread_running = True\n            self.camera_button.configure(text="⏹️ Arrêter Caméra", fg_color="red", hover_color="darkred")\n            self.update_status("📹 Caméra active")\n            \n            # Démarrer le thread de mise à jour\n            self.update_thread = threading.Thread(target=self.update_video_feed, daemon=True)\n            self.update_thread.start()\n            \n        except Exception as e:\n            messagebox.showerror("Erreur", f"Impossible de démarrer la caméra:\\n{str(e)}")\n            self.update_status("❌ Erreur caméra")\n    \n    def stop_camera(self):\n        """Arrête la caméra."""\n        self.camera_active = False\n        self.update_thread_running = False\n        \n        if self.cap:\n            self.cap.release()\n            self.cap = None\n        \n        self.camera_button.configure(text="📹 Démarrer Caméra", fg_color="#1f538d", hover_color="#14375e")\n        self.update_status("⏹️ Caméra arrêtée")\n        \n        # Réinitialiser l'affichage\n        self.video_label.configure(\n            image=None,\n            text="📹 Appuyez sur 'Démarrer Caméra' pour commencer\\n\\n🎯 Mode: Détection de visages\\n\\n💡 Ajoutez des visages à la base de données\\npour utiliser la reconnaissance"\n        )\n    \n    def update_video_feed(self):\n        """Met à jour le flux vidéo (thread séparé)."""\n        fps_counter = 0\n        fps_start_time = time.time()\n        \n        while self.update_thread_running and self.camera_active:\n            try:\n                ret, frame = self.cap.read()\n                if not ret:\n                    break\n                \n                # Traitement de l'image\n                if self.current_mode == "detection":\n                    processed_frame, face_count = self.process_detection(frame)\n                else:\n                    processed_frame, face_count = self.process_recognition(frame)\n                \n                # Convertir pour affichage\n                display_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)\n                display_frame = cv2.resize(display_frame, (640, 480))\n                \n                image = Image.fromarray(display_frame)\n                photo = ImageTk.PhotoImage(image)\n                \n                # Mettre à jour l'interface (thread-safe)\n                self.window.after(0, lambda: self.update_video_display(photo, face_count))\n                \n                # Calcul FPS\n                fps_counter += 1\n                if fps_counter % 30 == 0:  # Mise à jour FPS toutes les 30 frames\n                    fps = 30 / (time.time() - fps_start_time)\n                    self.window.after(0, lambda: self.fps_label.configure(text=f"⚡ FPS: {fps:.1f}"))\n                    fps_start_time = time.time()\n                \n                # Petite pause pour éviter la surcharge\n                time.sleep(0.033)  # ~30 FPS\n                \n            except Exception as e:\n                print(f"Erreur dans update_video_feed: {e}")\n                break\n    \n    def update_video_display(self, photo, face_count):\n        """Met à jour l'affichage vidéo (thread principal)."""\n        self.video_label.configure(image=photo, text="")\n        self.video_label.image = photo  # Garder une référence\n        self.faces_detected_label.configure(text=f"🎯 Visages détectés: {face_count}")\n    \n    def process_detection(self, frame):\n        """Traite une frame en mode détection."""\n        faces = self.detector.detect_faces_in_frame(frame)\n        processed_frame = self.detector.draw_faces_on_image(frame, faces)\n        return processed_frame, len(faces)\n    \n    def process_recognition(self, frame):\n        """Traite une frame en mode reconnaissance."""\n        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)\n        faces = self.detector.face_cascade.detectMultiScale(gray, 1.3, 5)\n        \n        processed_frame = frame.copy()\n        face_count = len(faces)\n        \n        for (x, y, w, h) in faces:\n            # Extraire et reconnaître le visage\n            face_image = frame[y:y+h, x:x+w]\n            name, confidence = self.recognizer.recognize_face(face_image)\n            \n            # Couleur selon le résultat\n            color = (0, 255, 0) if name != "Inconnu" else (0, 0, 255)\n            \n            # Dessiner le rectangle\n            cv2.rectangle(processed_frame, (x, y), (x+w, y+h), color, 2)\n            \n            # Ajouter le label\n            label = f"{name} ({confidence:.2f})"\n            cv2.putText(processed_frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)\n        \n        return processed_frame, face_count\n    \n    def add_face_dialog(self):\n        """Ouvre le dialogue pour ajouter un visage."""\n        file_path = filedialog.askopenfilename(\n            title="Sélectionner une image",\n            filetypes=[(\"Images\", \"*.jpg *.jpeg *.png *.bmp\")]\n        )\n        \n        if not file_path:\n            return\n        \n        name = simpledialog.askstring(\"Nom\", \"Entrez le nom de la personne:\")\n        if not name:\n            return\n        \n        try:\n            self.update_status("➕ Ajout en cours...")\n            success = self.recognizer.add_face_to_database(file_path, name)\n            \n            if success:\n                messagebox.showinfo("Succès", f"Visage '{name}' ajouté avec succès!")\n                self.update_status("✅ Visage ajouté")\n                self.update_known_faces_count()\n            else:\n                messagebox.showerror("Erreur", "Impossible d'ajouter le visage.\\nVérifiez qu'un visage est visible dans l'image.")\n                self.update_status("❌ Échec ajout")\n        except Exception as e:\n            messagebox.showerror("Erreur", f"Erreur lors de l'ajout:\\n{str(e)}")\n            self.update_status("❌ Erreur")\n    \n    def show_faces_dialog(self):\n        """Affiche la liste des visages connus."""\n        faces = self.recognizer.list_known_faces()\n        stats = self.recognizer.get_recognition_stats()\n        \n        if not faces:\n            messagebox.showinfo("Base de données", "Aucun visage dans la base de données.")\n            return\n        \n        message = f"Visages connus ({len(faces)}):\\n\\n"\n        for face in faces:\n            count = stats.get(face, 0)\n            message += f"• {face} ({count} détections)\\n"\n        \n        messagebox.showinfo("Base de données", message)\n    \n    def train_from_folder_dialog(self):\n        """Ouvre le dialogue pour entraîner à partir d'un dossier."""\n        folder_path = filedialog.askdirectory(title="Sélectionner le dossier d'entraînement")\n        \n        if not folder_path:\n            return\n        \n        result = messagebox.askyesno(\n            "Entraînement",\n            f"Entraîner à partir du dossier:\\n{folder_path}\\n\\nStructure attendue:\\ndossier/\\n  personne1/\\n    photo1.jpg\\n  personne2/\\n    photo1.jpg\\n\\nContinuer?\"\n        )\n        \n        if result:\n            try:\n                self.update_status("🎓 Entraînement...")\n                self.recognizer.train_model(folder_path)\n                messagebox.showinfo("Succès", "Entraînement terminé avec succès!")\n                self.update_status("✅ Entraînement terminé")\n                self.update_known_faces_count()\n            except Exception as e:\n                messagebox.showerror("Erreur", f"Erreur lors de l'entraînement:\\n{str(e)}")\n                self.update_status("❌ Erreur entraînement")\n    \n    def clear_database_dialog(self):\n        """Dialogue pour vider la base de données."""\n        result = messagebox.askyesno(\n            "Confirmation",\n            "⚠️ Êtes-vous sûr de vouloir vider la base de données?\\n\\nCette action est irréversible!"\n        )\n        \n        if result:\n            self.recognizer.clear_database()\n            messagebox.showinfo("Succès", "Base de données vidée.")\n            self.update_status("🗑️ Base vidée")\n            self.update_known_faces_count()\n    \n    def show_system_info(self):\n        """Affiche les informations système."""\n        from utils import get_system_info\n        \n        info = get_system_info()\n        message = "=== Informations Système ===\\n\\n"\n        \n        for key, value in info.items():\n            formatted_key = key.replace('_', ' ').title()\n            message += f"{formatted_key}: {value}\\n"\n        \n        messagebox.showinfo("Informations Système", message)\n    \n    def change_appearance_mode_event(self, new_appearance_mode: str):\n        \"\"\"Change l'apparence de l'interface.\"\"\"\n        ctk.set_appearance_mode(new_appearance_mode.lower())\n    \n    def on_closing(self):\n        \"\"\"Gestionnaire de fermeture de l'application.\"\"\"\n        if self.camera_active:\n            self.stop_camera()\n        \n        self.window.quit()\n        self.window.destroy()\n    \n    def run(self):\n        \"\"\"Lance l'application.\"\"\"\n        self.window.protocol(\"WM_DELETE_WINDOW\", self.on_closing)\n        self.window.mainloop()\n\n\ndef main():\n    \"\"\"Fonction principale.\"\"\"\n    try:\n        app = FacialRecognitionApp()\n        app.run()\n    except KeyboardInterrupt:\n        print(\"\\nApplication fermée par l'utilisateur.\")\n    except Exception as e:\n        print(f\"Erreur fatale: {e}\")\n        messagebox.showerror(\"Erreur fatale\", f\"Une erreur critique s'est produite:\\n{str(e)}\")\n\n\nif __name__ == \"__main__\":\n    main()