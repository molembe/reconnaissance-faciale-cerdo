#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Interfaces complètes pour la gestion des visages.
Dialogs pour ajouter, modifier, supprimer et gérer les visages de reconnaissance.

Author: Hopper Cerly  
Date: 2025-10-08
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import cv2
from PIL import Image, ImageTk
import os
import shutil
from pathlib import Path
import threading
import time
from typing import List, Optional, Tuple
import numpy as np


class AddFaceDialog:
    """Dialog pour ajouter un nouveau visage."""
    
    def __init__(self, parent, main_app):
        self.parent = parent
        self.main_app = main_app
        self.result = None
        
        # Variables d'état
        self.current_image = None
        self.face_preview = None
        self.camera_active = False
        self.cap = None
        
        # Créer la fenêtre
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("➕ Ajouter un Nouveau Visage")
        self.dialog.geometry("900x650")
        self.dialog.minsize(800, 600)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Centrer la fenêtre avant de configurer l'UI
        self.center_window()
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface utilisateur avec design amélioré."""
        
        # Header avec dégradé visuel
        header_frame = ctk.CTkFrame(self.dialog, fg_color=("#1f538d", "#14375e"), corner_radius=15)
        header_frame.pack(fill="x", padx=15, pady=15)
        
        # Titre principal avec style amélioré
        title = ctk.CTkLabel(
            header_frame,
            text="➕ AJOUTER UN NOUVEAU VISAGE",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("white", "white")
        )
        title.pack(pady=15)
        
        # Sous-titre informatif
        subtitle = ctk.CTkLabel(
            header_frame,
            text="Choisissez une méthode d'ajout et renseignez les informations",
            font=ctk.CTkFont(size=12),
            text_color=("#E0E0E0", "#B0B0B0")
        )
        subtitle.pack(pady=(0, 10))
        
        # Frame principal avec deux colonnes et design moderne
        main_frame = ctk.CTkFrame(self.dialog, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        main_frame.grid_columnconfigure((0, 1), weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        
        # === COLONNE GAUCHE: SÉLECTION IMAGE ===
        left_frame = ctk.CTkFrame(main_frame, corner_radius=12, fg_color=("#f0f0f0", "#2b2b2b"))
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=0)
        
        # Méthodes d'ajout avec style amélioré
        methods_label = ctk.CTkLabel(
            left_frame,
            text="📸 MÉTHODES D'AJOUT",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#1f538d", "#4a9eff")
        )
        methods_label.pack(pady=(15, 10))
        
        # Boutons de méthodes avec design moderne
        methods_buttons = [
            ("📁 Choisir Image", self.select_image_file, "#4CAF50", "#45a049", "Sélectionner depuis l'ordinateur"),
            ("📷 Capturer Caméra", self.capture_from_camera, "#2196F3", "#1976D2", "Prendre une photo en temps réel"),
            ("📂 Dossier Multiple", self.select_multiple_images, "#FF9800", "#F57C00", "Traitement en lot"),
            ("🎯 Capturer Zone", self.capture_face_region, "#9C27B0", "#7B1FA2", "Sélection précise de zone")
        ]
        
        for text, command, color, hover_color, tooltip in methods_buttons:
            btn = ctk.CTkButton(
                left_frame,
                text=text,
                height=45,
                fg_color=color,
                hover_color=hover_color,
                command=command,
                corner_radius=8,
                font=ctk.CTkFont(size=13, weight="bold"),
                cursor="hand2"
            )
            btn.pack(fill="x", padx=20, pady=6)
            
            # Tooltip simple (peut être amélioré avec une vraie tooltip)
            btn._tooltip_text = tooltip
        
        # Zone de prévisualisation avec cadre moderne
        preview_label = ctk.CTkLabel(
            left_frame,
            text="🖼️ APERÇU",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#1f538d", "#4a9eff")
        )
        preview_label.pack(pady=(25, 10))
        
        # Conteneur pour la prévisualisation
        preview_container = ctk.CTkFrame(left_frame, corner_radius=10)
        preview_container.pack(padx=20, pady=10, fill="x")
        
        self.preview_label = ctk.CTkLabel(
            preview_container,
            text="Aucune image sélectionnée\n\n📸 Utilisez l'une des méthodes\nci-dessus pour ajouter une image",
            width=320,
            height=220,
            fg_color=("#f5f5f5", "#2b2b2b"),
            corner_radius=8,
            font=ctk.CTkFont(size=12),
            text_color=("gray50", "gray60")
        )
        self.preview_label.pack(padx=15, pady=15)
        
        # === COLONNE DROITE: INFORMATIONS ===
        right_frame = ctk.CTkFrame(main_frame, corner_radius=12, fg_color=("#f0f0f0", "#2b2b2b"))
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=0)
        
        # Informations sur la personne avec style amélioré
        info_label = ctk.CTkLabel(
            right_frame,
            text="👤 INFORMATIONS PERSONNE",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#1f538d", "#4a9eff")
        )
        info_label.pack(pady=(15, 10))
        
        # Nom de la personne avec design moderne
        name_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        name_frame.pack(fill="x", padx=20, pady=12)
        
        name_label = ctk.CTkLabel(
            name_frame, 
            text="Nom complet: *",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#333333", "#cccccc")
        )
        name_label.pack(anchor="w", padx=5, pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            name_frame,
            placeholder_text="Ex: Jean Dupont",
            height=35,
            corner_radius=8,
            font=ctk.CTkFont(size=12)
        )
        self.name_entry.pack(fill="x", padx=5, pady=(0, 5))
        
        # Description optionnelle avec style amélioré
        desc_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        desc_frame.pack(fill="x", padx=20, pady=12)
        
        desc_label = ctk.CTkLabel(
            desc_frame, 
            text="Description (optionnel):",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#333333", "#cccccc")
        )
        desc_label.pack(anchor="w", padx=5, pady=(0, 5))
        
        self.description_entry = ctk.CTkTextbox(
            desc_frame,
            height=90,
            corner_radius=8,
            font=ctk.CTkFont(size=11)
        )
        self.description_entry.pack(fill="x", padx=5, pady=(0, 5))
        self.description_entry.insert("0.0", "Ajoutez ici des informations supplémentaires...")
        
        # Gestion du focus pour le placeholder
        def on_focus_in(event):
            if self.description_entry.get("0.0", "end").strip() == "Ajoutez ici des informations supplémentaires...":
                self.description_entry.delete("0.0", "end")
        
        def on_focus_out(event):
            if not self.description_entry.get("0.0", "end").strip():
                self.description_entry.insert("0.0", "Ajoutez ici des informations supplémentaires...")
        
        self.description_entry.bind("<FocusIn>", on_focus_in)
        self.description_entry.bind("<FocusOut>", on_focus_out)
        
        # Options avancées avec design moderne
        options_frame = ctk.CTkFrame(right_frame, corner_radius=10, fg_color=("#e8f4fd", "#1a1a1a"))
        options_frame.pack(fill="x", padx=20, pady=12)
        
        options_label = ctk.CTkLabel(
            options_frame,
            text="⚙️ OPTIONS",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#1f538d", "#4a9eff")
        )
        options_label.pack(pady=(10, 8))
        
        # Cases à cocher avec style moderne
        self.auto_enhance = ctk.BooleanVar(value=True)
        enhance_cb = ctk.CTkCheckBox(
            options_frame,
            text="Amélioration automatique",
            variable=self.auto_enhance,
            font=ctk.CTkFont(size=12),
            corner_radius=6
        )
        enhance_cb.pack(anchor="w", padx=15, pady=4)
        
        self.detect_multiple = ctk.BooleanVar(value=False)
        multi_cb = ctk.CTkCheckBox(
            options_frame,
            text="Détecter plusieurs visages",
            variable=self.detect_multiple,
            font=ctk.CTkFont(size=12),
            corner_radius=6
        )
        multi_cb.pack(anchor="w", padx=15, pady=4)
        
        self.add_to_folder = ctk.BooleanVar(value=True)
        folder_cb = ctk.CTkCheckBox(
            options_frame,
            text="Ajouter au dossier physique",
            variable=self.add_to_folder,
            font=ctk.CTkFont(size=12),
            corner_radius=6
        )
        folder_cb.pack(anchor="w", padx=15, pady=(4, 10))
        
        # Informations détectées avec design moderne
        detection_frame = ctk.CTkFrame(right_frame, corner_radius=10, fg_color=("#fff3cd", "#2d2d2d"))
        detection_frame.pack(fill="x", padx=20, pady=12)
        
        detection_label = ctk.CTkLabel(
            detection_frame,
            text="🔍 DÉTECTION",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#856404", "#ffc107")
        )
        detection_label.pack(pady=(10, 8))
        
        self.detection_info = ctk.CTkLabel(
            detection_frame,
            text="Aucune image analysée",
            justify="left",
            anchor="w",
            font=ctk.CTkFont(size=11),
            text_color=("#6c757d", "#adb5bd")
        )
        self.detection_info.pack(fill="x", padx=15, pady=(0, 10))
        
        # === BOUTONS D'ACTION ===
        actions_frame = ctk.CTkFrame(self.dialog, fg_color="transparent")
        actions_frame.pack(fill="x", padx=15, pady=(10, 20))
        
        # Séparateur visuel
        separator = ctk.CTkFrame(actions_frame, height=2, fg_color=("#e0e0e0", "#404040"))
        separator.pack(fill="x", pady=(0, 15))
        
        # Boutons principaux avec design moderne
        button_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        button_frame.pack()
        
        # Bouton principal Ajouter
        add_btn = ctk.CTkButton(
            button_frame,
            text="✅ Ajouter le Visage",
            width=140,
            height=45,
            fg_color="#4CAF50",
            hover_color="#45a049",
            command=self.add_face,
            font=ctk.CTkFont(size=14, weight="bold"),
            corner_radius=10,
            cursor="hand2"
        )
        add_btn.pack(side="left", padx=8)
        
        # Bouton Reset
        reset_btn = ctk.CTkButton(
            button_frame,
            text="🔄 Reset",
            width=110,
            height=45,
            fg_color="#FF9800",
            hover_color="#F57C00",
            command=self.reset_form,
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=10,
            cursor="hand2"
        )
        reset_btn.pack(side="left", padx=8)
        
        # Bouton Annuler
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="❌ Annuler",
            width=110,
            height=45,
            fg_color="#6c757d",
            hover_color="#5a6268",
            command=self.on_closing,
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=10,
            cursor="hand2"
        )
        cancel_btn.pack(side="left", padx=8)
    
    def center_window(self):
        """Centre la fenêtre sur l'écran avec positionnement amélioré."""
        self.dialog.update_idletasks()
        
        # Dimensions de la fenêtre
        window_width = 900
        window_height = 650
        
        # Dimensions de l'écran
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        
        # Calcul du positionnement (un peu plus haut que le centre)
        x = (screen_width - window_width) // 2
        y = max(50, (screen_height - window_height) // 2 - 50)
        
        # Appliquer la géométrie
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # S'assurer que la fenêtre reste dans les limites de l'écran
        if x < 0:
            x = 10
        if y < 0:
            y = 10
        if x + window_width > screen_width:
            x = screen_width - window_width - 10
        if y + window_height > screen_height:
            y = screen_height - window_height - 10
            
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    def select_image_file(self):
        """Sélectionne une image depuis le système de fichiers."""
        file_types = [
            ("Images", "*.jpg *.jpeg *.png *.bmp *.tiff"),
            ("JPEG", "*.jpg *.jpeg"),
            ("PNG", "*.png"),
            ("Tous", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="Sélectionner une image",
            filetypes=file_types
        )
        
        if file_path:
            self.load_image(file_path)
    
    def capture_from_camera(self):
        """Ouvre une interface de capture depuis la caméra."""
        if self.camera_active:
            self.stop_camera()
        else:
            self.start_camera_capture()
    
    def select_multiple_images(self):
        """Sélectionne plusieurs images pour traitement en lot."""
        file_types = [
            ("Images", "*.jpg *.jpeg *.png *.bmp *.tiff"),
            ("Tous", "*.*")
        ]
        
        file_paths = filedialog.askopenfilenames(
            title="Sélectionner plusieurs images",
            filetypes=file_types
        )
        
        if file_paths:
            self.process_multiple_images(file_paths)
    
    def capture_face_region(self):
        """Capture une région spécifique du visage."""
        if not self.current_image:
            # Démarrer la caméra pour capturer
            self.start_region_capture_camera()
        else:
            # Utiliser l'image actuelle pour sélectionner la zone
            self.select_region_from_current_image()
    
    def start_region_capture_camera(self):
        """Démarre la capture caméra pour sélection de zone."""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Erreur", "Impossible d'accéder à la caméra!")
                return
            
            self.camera_active = True
            self.create_region_selection_window()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur caméra: {e}")
    
    def create_region_selection_window(self):
        """Crée la fenêtre de sélection de région."""
        self.region_window = ctk.CTkToplevel(self.dialog)
        self.region_window.title("🎯 Sélection de Zone")
        self.region_window.geometry("900x800")
        self.region_window.protocol("WM_DELETE_WINDOW", self.stop_region_capture)
        
        # Instructions
        instructions = ctk.CTkLabel(
            self.region_window,
            text="🎯 SÉLECTION DE ZONE DE VISAGE",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        instructions.pack(pady=10)
        
        instructions_text = ctk.CTkLabel(
            self.region_window,
            text="1. Positionnez votre visage devant la caméra\n"
                 "2. Cliquez sur 'Figer Image' pour stopper la vidéo\n"
                 "3. Cliquez et faites glisser pour sélectionner la zone\n"
                 "4. Cliquez sur 'Valider Zone' pour confirmer",
            justify="left"
        )
        instructions_text.pack(pady=5)
        
        # Zone vidéo
        self.region_label = ctk.CTkLabel(
            self.region_window,
            text="Initialisation caméra...",
            width=640,
            height=480,
            fg_color="black"
        )
        self.region_label.pack(pady=10)
        
        # Variables pour la sélection
        self.selection_active = False
        self.frozen_frame = None
        self.start_x = self.start_y = 0
        self.end_x = self.end_y = 0
        
        # Bind des événements souris
        self.region_label.bind("<Button-1>", self.start_selection)
        self.region_label.bind("<B1-Motion>", self.update_selection)
        self.region_label.bind("<ButtonRelease-1>", self.end_selection)
        
        # Contrôles
        controls_frame = ctk.CTkFrame(self.region_window)
        controls_frame.pack(pady=10)
        
        self.freeze_button = ctk.CTkButton(
            controls_frame,
            text="📷 Figer Image",
            width=120,
            height=40,
            fg_color="#2196F3",
            command=self.freeze_frame
        )
        self.freeze_button.pack(side="left", padx=10)
        
        self.validate_button = ctk.CTkButton(
            controls_frame,
            text="✅ Valider Zone",
            width=120,
            height=40,
            fg_color="#4CAF50",
            command=self.validate_region,
            state="disabled"
        )
        self.validate_button.pack(side="left", padx=10)
        
        ctk.CTkButton(
            controls_frame,
            text="🔄 Reset",
            width=100,
            height=40,
            fg_color="#FF9800",
            command=self.reset_selection
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            controls_frame,
            text="❌ Fermer",
            width=100,
            height=40,
            fg_color="gray",
            command=self.stop_region_capture
        ).pack(side="left", padx=10)
        
        # Zone d'info sélection
        self.selection_info = ctk.CTkLabel(
            self.region_window,
            text="Aucune zone sélectionnée",
            font=ctk.CTkFont(size=12)
        )
        self.selection_info.pack(pady=5)
        
        # Démarrer le flux vidéo
        self.update_region_feed()
    
    def update_region_feed(self):
        """Met à jour le flux vidéo pour sélection de région."""
        if self.camera_active and self.cap and not self.frozen_frame:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.resize(frame, (640, 480))
                self.current_frame = frame.copy()
                
                # Détecter et dessiner les visages
                if hasattr(self.main_app, 'detector') and self.main_app.detector:
                    faces = self.main_app.detector.detect_faces(frame)
                    for (x, y, w, h) in faces:
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(frame, "Visage", (x, y-10), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Convertir et afficher
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(pil_image)
                
                self.region_label.configure(image=photo, text="")
                self.region_label.image = photo
        
        if hasattr(self, 'region_window') and self.region_window.winfo_exists():
            self.region_window.after(30, self.update_region_feed)
    
    def freeze_frame(self):
        """Figé l'image actuelle pour sélection."""
        if hasattr(self, 'current_frame'):
            self.frozen_frame = self.current_frame.copy()
            self.freeze_button.configure(text="📷 Image Figée", state="disabled")
            self.selection_info.configure(text="Image figée - Sélectionnez une zone avec la souris")
            
            # Afficher l'image figée
            frame_rgb = cv2.cvtColor(self.frozen_frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)
            photo = ImageTk.PhotoImage(pil_image)
            self.region_label.configure(image=photo)
            self.region_label.image = photo
    
    def start_selection(self, event):
        """Démarre la sélection de zone."""
        if self.frozen_frame is not None:
            self.start_x = event.x
            self.start_y = event.y
            self.selection_active = True
    
    def update_selection(self, event):
        """Met à jour la sélection en temps réel."""
        if self.selection_active and self.frozen_frame is not None:
            self.end_x = event.x
            self.end_y = event.y
            
            # Redessiner l'image avec le rectangle de sélection
            display_frame = self.frozen_frame.copy()
            
            # Convertir les coordonnées tkinter vers opencv
            x1, y1 = min(self.start_x, self.end_x), min(self.start_y, self.end_y)
            x2, y2 = max(self.start_x, self.end_x), max(self.start_y, self.end_y)
            
            # Dessiner le rectangle de sélection
            cv2.rectangle(display_frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
            cv2.putText(display_frame, "Zone sélectionnée", (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
            
            # Afficher
            frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)
            photo = ImageTk.PhotoImage(pil_image)
            self.region_label.configure(image=photo)
            self.region_label.image = photo
            
            # Mettre à jour les infos
            width = abs(x2 - x1)
            height = abs(y2 - y1)
            self.selection_info.configure(
                text=f"Zone: {width}x{height}px | Position: ({x1}, {y1})"
            )
    
    def end_selection(self, event):
        """Termine la sélection de zone."""
        if self.selection_active:
            self.selection_active = False
            self.validate_button.configure(state="normal")
    
    def validate_region(self):
        """Valide la zone sélectionnée et l'utilise."""
        if self.frozen_frame is not None and hasattr(self, 'start_x'):
            # Extraire la zone sélectionnée
            x1, y1 = min(self.start_x, self.end_x), min(self.start_y, self.end_y)
            x2, y2 = max(self.start_x, self.end_x), max(self.start_y, self.end_y)
            
            # Vérifier que la zone est valide
            if abs(x2 - x1) < 20 or abs(y2 - y1) < 20:
                messagebox.showwarning(
                    "Zone trop petite",
                    "La zone sélectionnée est trop petite.\n"
                    "Sélectionnez une zone plus grande."
                )
                return
            
            # Extraire la région
            region = self.frozen_frame[y1:y2, x1:x2]
            
            # Utiliser cette région comme image courante
            self.current_image = region
            self.analyze_image(region)
            self.show_preview(region)
            
            # Fermer la fenêtre de capture
            self.stop_region_capture()
            
            messagebox.showinfo(
                "Zone Capturée",
                "✅ Zone de visage capturée avec succès!\n\n"
                "Vous pouvez maintenant saisir le nom\n"
                "et ajouter ce visage à la base."
            )
    
    def reset_selection(self):
        """Remet à zéro la sélection."""
        self.frozen_frame = None
        self.selection_active = False
        self.freeze_button.configure(text="📷 Figer Image", state="normal")
        self.validate_button.configure(state="disabled")
        self.selection_info.configure(text="Sélection remise à zéro - Figez une nouvelle image")
    
    def stop_region_capture(self):
        """Arrête la capture de région."""
        self.camera_active = False
        if self.cap:
            self.cap.release()
            self.cap = None
        
        if hasattr(self, 'region_window'):
            self.region_window.destroy()
    
    def select_region_from_current_image(self):
        """Sélectionne une région depuis l'image actuelle."""
        messagebox.showinfo(
            "Sélection sur Image",
            "🖼️ Cette fonctionnalité permettra de sélectionner\n"
            "une zone directement sur l'image chargée.\n\n"
            "Pour l'instant, utilisez la capture caméra\n"
            "pour la sélection interactive de zone."
        )
    
    def load_image(self, file_path: str):
        """Charge et analyse une image."""
        try:
            # Charger l'image avec OpenCV
            image = cv2.imread(file_path)
            if image is None:
                messagebox.showerror("Erreur", "Impossible de charger l'image!")
                return
            
            self.current_image = image
            
            # Détecter les visages
            self.analyze_image(image)
            
            # Afficher la prévisualisation
            self.show_preview(image)
            
            # Auto-remplir le nom si possible
            filename = Path(file_path).stem
            if not self.name_entry.get():
                self.name_entry.delete(0, 'end')
                self.name_entry.insert(0, filename.replace('_', ' ').title())
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement de l'image:\n{e}")
    
    def analyze_image(self, image):
        """Analyse l'image pour détecter les visages."""
        try:
            # Utiliser le détecteur de l'application principale si disponible
            if hasattr(self.main_app, 'detector') and self.main_app.detector:
                faces = self.main_app.detector.detect_faces(image)
                
                face_count = len(faces)
                if face_count == 0:
                    info_text = "⚠️ Aucun visage détecté"
                elif face_count == 1:
                    info_text = "✅ 1 visage détecté"
                    # Calculer la taille et position
                    x, y, w, h = faces[0]
                    info_text += f"\nTaille: {w}x{h}px"
                    info_text += f"\nPosition: ({x}, {y})"
                else:
                    info_text = f"✅ {face_count} visages détectés"
                    if not self.detect_multiple.get():
                        info_text += "\n⚠️ Mode multi-visage désactivé"
                
                # Ajouter infos sur l'image
                h, w = image.shape[:2]
                info_text += f"\n📐 Image: {w}x{h}px"
                
                self.detection_info.configure(text=info_text)
            else:
                self.detection_info.configure(text="❌ Détecteur non disponible")
                
        except Exception as e:
            self.detection_info.configure(text=f"❌ Erreur analyse: {str(e)[:30]}...")
    
    def show_preview(self, image):
        """Affiche la prévisualisation de l'image."""
        try:
            # Redimensionner pour la prévisualisation
            h, w = image.shape[:2]
            target_width = 280
            target_height = 180
            
            # Calculer le ratio
            ratio = min(target_width/w, target_height/h)
            new_w = int(w * ratio)
            new_h = int(h * ratio)
            
            # Redimensionner
            preview_image = cv2.resize(image, (new_w, new_h))
            
            # Convertir pour Tkinter
            preview_image_rgb = cv2.cvtColor(preview_image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(preview_image_rgb)
            photo = ImageTk.PhotoImage(pil_image)
            
            # Afficher
            self.preview_label.configure(image=photo, text="")
            self.preview_label.image = photo  # Référence pour éviter garbage collection
            
        except Exception as e:
            self.preview_label.configure(text=f"Erreur aperçu:\n{e}")
    
    def start_camera_capture(self):
        """Démarre la capture depuis la caméra."""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Erreur", "Impossible d'accéder à la caméra!")
                return
            
            self.camera_active = True
            
            # Créer fenêtre de capture
            self.create_camera_window()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur caméra: {e}")
    
    def create_camera_window(self):
        """Crée la fenêtre de capture caméra."""
        self.camera_window = ctk.CTkToplevel(self.dialog)
        self.camera_window.title("📷 Capture Caméra")
        self.camera_window.geometry("800x700")
        self.camera_window.protocol("WM_DELETE_WINDOW", self.stop_camera)
        
        # Instructions
        instructions = ctk.CTkLabel(
            self.camera_window,
            text="📷 CAPTURE DEPUIS LA CAMÉRA",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        instructions.pack(pady=10)
        
        # Zone vidéo
        self.camera_label = ctk.CTkLabel(
            self.camera_window,
            text="Initialisation caméra...",
            width=640,
            height=480,
            fg_color="black"
        )
        self.camera_label.pack(pady=10)
        
        # Contrôles
        controls_frame = ctk.CTkFrame(self.camera_window)
        controls_frame.pack(pady=10)
        
        ctk.CTkButton(
            controls_frame,
            text="📸 Capturer",
            width=120,
            height=40,
            fg_color="#4CAF50",
            command=self.capture_current_frame
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            controls_frame,
            text="❌ Fermer",
            width=100,
            height=40,
            fg_color="gray",
            command=self.stop_camera
        ).pack(side="left", padx=10)
        
        # Démarrer le flux vidéo
        self.update_camera_feed()
    
    def update_camera_feed(self):
        """Met à jour le flux vidéo de la caméra."""
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                # Redimensionner si nécessaire
                frame = cv2.resize(frame, (640, 480))
                
                # Détecter et dessiner les visages
                if hasattr(self.main_app, 'detector') and self.main_app.detector:
                    faces = self.main_app.detector.detect_faces(frame)
                    for (x, y, w, h) in faces:
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(frame, "Visage detecte", (x, y-10), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Convertir pour Tkinter
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(pil_image)
                
                self.camera_label.configure(image=photo, text="")
                self.camera_label.image = photo
            
            # Programmer la prochaine mise à jour
            self.camera_window.after(30, self.update_camera_feed)
    
    def capture_current_frame(self):
        """Capture l'image actuelle de la caméra."""
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                self.current_image = frame
                self.analyze_image(frame)
                self.show_preview(frame)
                
                # Fermer la caméra
                self.stop_camera()
                
                messagebox.showinfo("Capture", "✅ Image capturée avec succès!")
    
    def stop_camera(self):
        """Arrête la capture caméra."""
        self.camera_active = False
        if self.cap:
            self.cap.release()
            self.cap = None
        
        if hasattr(self, 'camera_window'):
            self.camera_window.destroy()
    
    def process_multiple_images(self, file_paths: List[str]):
        """Traite plusieurs images en lot."""
        if not file_paths:
            return
        
        # Dialog de traitement en lot
        batch_dialog = ctk.CTkToplevel(self.dialog)
        batch_dialog.title("📂 Traitement par Lot")
        batch_dialog.geometry("600x400")
        batch_dialog.transient(self.dialog)
        batch_dialog.grab_set()
        
        # Titre
        title = ctk.CTkLabel(
            batch_dialog,
            text=f"📂 TRAITEMENT DE {len(file_paths)} IMAGES",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=20)
        
        # Zone de progression
        progress_frame = ctk.CTkFrame(batch_dialog)
        progress_frame.pack(fill="x", padx=20, pady=10)
        
        self.batch_progress = ctk.CTkProgressBar(progress_frame)
        self.batch_progress.pack(fill="x", padx=20, pady=10)
        
        self.batch_status = ctk.CTkLabel(progress_frame, text="Préparation...")
        self.batch_status.pack(pady=5)
        
        # Résultats
        results_frame = ctk.CTkFrame(batch_dialog)
        results_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.batch_results = ctk.CTkTextbox(results_frame, height=200)
        self.batch_results.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Boutons
        buttons_frame = ctk.CTkFrame(batch_dialog)
        buttons_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="▶️ Démarrer",
            command=lambda: self.start_batch_processing(file_paths, batch_dialog)
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="❌ Fermer",
            fg_color="gray",
            command=batch_dialog.destroy
        ).pack(side="right", padx=10)
    
    def start_batch_processing(self, file_paths: List[str], dialog):
        """Démarre le traitement en lot."""
        def process_batch():
            total = len(file_paths)
            successful = 0
            failed = 0
            
            self.batch_results.delete("0.0", "end")
            self.batch_results.insert("0.0", "Début du traitement...\n\n")
            
            for i, file_path in enumerate(file_paths):
                try:
                    # Mettre à jour la progression
                    progress = (i + 1) / total
                    self.batch_progress.set(progress)
                    self.batch_status.configure(text=f"Traitement {i+1}/{total}: {Path(file_path).name}")
                    
                    # Traiter l'image
                    image = cv2.imread(file_path)
                    if image is None:
                        raise Exception("Image invalide")
                    
                    # Analyser
                    faces_found = 0
                    if hasattr(self.main_app, 'detector') and self.main_app.detector:
                        faces = self.main_app.detector.detect_faces(image)
                        faces_found = len(faces)
                    
                    # Log du résultat
                    filename = Path(file_path).name
                    result_text = f"✅ {filename}: {faces_found} visage(s) détecté(s)\n"
                    self.batch_results.insert("end", result_text)
                    self.batch_results.see("end")
                    
                    successful += 1
                    time.sleep(0.1)  # Pause pour la fluidité
                    
                except Exception as e:
                    filename = Path(file_path).name
                    result_text = f"❌ {filename}: Erreur - {e}\n"
                    self.batch_results.insert("end", result_text)
                    self.batch_results.see("end")
                    failed += 1
            
            # Résumé final
            self.batch_progress.set(1.0)
            self.batch_status.configure(text="✅ Traitement terminé!")
            
            summary = f"\n📊 RÉSUMÉ:\n"
            summary += f"✅ Réussies: {successful}\n"
            summary += f"❌ Échouées: {failed}\n"
            summary += f"📁 Total: {total}\n"
            
            self.batch_results.insert("end", summary)
            self.batch_results.see("end")
        
        # Lancer dans un thread
        thread = threading.Thread(target=process_batch, daemon=True)
        thread.start()
    
    def add_face(self):
        """Ajoute le visage à la base de données."""
        # Vérifier les données requises
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Erreur", "Veuillez entrer un nom!")
            return
        
        if self.current_image is None:
            messagebox.showerror("Erreur", "Aucune image sélectionnée!")
            return
        
        try:
            # Créer le dossier de destination
            faces_dir = Path("faces")
            person_dir = faces_dir / name
            person_dir.mkdir(parents=True, exist_ok=True)
            
            # Générer un nom de fichier unique
            timestamp = int(time.time())
            filename = f"{name}_{timestamp}.jpg"
            file_path = person_dir / filename
            
            # Sauvegarder l'image
            success = cv2.imwrite(str(file_path), self.current_image)
            if not success:
                raise Exception("Impossible de sauvegarder l'image")
            
            # Ajouter la description si fournie
            description = self.description_entry.get("0.0", "end").strip()
            if description:
                desc_file = person_dir / f"{name}_info.txt"
                with open(desc_file, 'w', encoding='utf-8') as f:
                    f.write(f"Nom: {name}\n")
                    f.write(f"Date d'ajout: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"Description: {description}\n")
            
            # Recharger la base de reconnaissance si possible
            if hasattr(self.main_app, 'recognizer') and self.main_app.recognizer:
                try:
                    # Recharger la base
                    self.main_app.recognizer.load_faces()
                    messagebox.showinfo(
                        "Succès!",
                        f"✅ Visage ajouté avec succès!\n\n"
                        f"👤 Nom: {name}\n"
                        f"📁 Dossier: {person_dir}\n"
                        f"📄 Fichier: {filename}\n\n"
                        f"🔄 Base de reconnaissance mise à jour!"
                    )
                except:
                    messagebox.showinfo(
                        "Partiellement Réussi",
                        f"✅ Visage sauvegardé!\n\n"
                        f"👤 Nom: {name}\n"
                        f"📁 Dossier: {person_dir}\n"
                        f"📄 Fichier: {filename}\n\n"
                        f"⚠️ Redémarrez l'app pour voir le changement"
                    )
            else:
                messagebox.showinfo(
                    "Sauvegardé",
                    f"✅ Visage sauvegardé!\n\n"
                    f"👤 Nom: {name}\n"
                    f"📁 Dossier: {person_dir}\n"
                    f"📄 Fichier: {filename}"
                )
            
            self.result = {"name": name, "file_path": str(file_path)}
            self.on_closing()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'ajout:\n{e}")
    
    def reset_form(self):
        """Remet le formulaire à zéro avec confirmation."""
        from tkinter import messagebox
        
        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment effacer toutes les données saisies ?"):
            # Reset des champs
            self.name_entry.delete(0, 'end')
            self.description_entry.delete("0.0", "end")
            self.description_entry.insert("0.0", "Ajoutez ici des informations supplémentaires...")
            
            # Reset de l'image
            self.current_image = None
            self.preview_label.configure(
                image=None, 
                text="Aucune image sélectionnée\n\n📸 Utilisez l'une des méthodes\nci-dessus pour ajouter une image"
            )
            self.detection_info.configure(text="Aucune image analysée")
            
            # Reset des options
            self.auto_enhance.set(True)
            self.detect_multiple.set(False)
            self.add_to_folder.set(True)
            
            messagebox.showinfo("Reset", "✅ Formulaire remis à zéro avec succès !")
    
    def on_closing(self):
        """Gestionnaire de fermeture."""
        if self.camera_active:
            self.stop_camera()
        
        self.dialog.destroy()


def show_add_face_dialog(parent, main_app):
    """Fonction utilitaire pour afficher le dialog d'ajout de visage."""
    dialog = AddFaceDialog(parent, main_app)
    parent.wait_window(dialog.dialog)
    return dialog.result


# Test standalone
if __name__ == "__main__":
    # Test du dialog
    import sys
    sys.path.append(".")
    
    class DummyMainApp:
        def __init__(self):
            # Simuler le détecteur
            class DummyDetector:
                def detect_faces(self, image):
                    # Retourner des faces factices pour test
                    h, w = image.shape[:2]
                    return [(w//4, h//4, w//2, h//2)]  # Face au centre
            
            self.detector = DummyDetector()
    
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.title("Test Add Face Dialog")
    root.geometry("400x300")
    
    dummy_app = DummyMainApp()
    
    def test_dialog():
        result = show_add_face_dialog(root, dummy_app)
        if result:
            print(f"Résultat: {result}")
    
    btn = ctk.CTkButton(root, text="Test Add Face Dialog", command=test_dialog)
    btn.pack(expand=True)
    
    root.mainloop()