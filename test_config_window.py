#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test rapide pour la fenêtre de configuration professionnelle.

Author: Hopper Cerly
Date: 2025-10-08
"""

import tkinter as tk
import customtkinter as ctk
from settings_window_pro import SettingsWindowPro


class DummyWindowManager:
    def __init__(self):
        self.windows = {}
        self.window_configs = {
            'settings': {'title': '⚙️ Configuration Professionnelle - Test', 'size': (800, 700)}
        }
    
    def register_window(self, window_id, window_instance):
        self.windows[window_id] = window_instance
        print(f"✅ Fenêtre '{window_id}' enregistrée")


class DummyMainApp:
    def __init__(self):
        self.emotions_enabled = False
        self.target_tracking_enabled = False
        self.verification_enabled = False


def test_settings_window():
    """Test de la fenêtre de configuration professionnelle."""
    
    print("🧪 TEST DE LA FENÊTRE DE CONFIGURATION PROFESSIONNELLE")
    print("="*60)
    
    # Configuration apparence
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # Fenêtre principale masquée
    root = ctk.CTk()
    root.withdraw()
    
    try:
        # Créer les dummy objets
        window_manager = DummyWindowManager()
        main_app = DummyMainApp()
        
        print("📝 Création des objets de test... OK")
        
        # Créer la fenêtre de configuration
        print("🏗️ Création de la fenêtre de configuration...")
        settings_window = SettingsWindowPro(window_manager, main_app)
        
        print("✅ Fenêtre créée avec succès!")
        
        # Information sur les fonctionnalités
        print()
        print("🎯 FONCTIONNALITÉS DISPONIBLES :")
        print("  • 👤 Gestion complète des profils (création, suppression, duplication)")
        print("  • 📋 9 onglets de configuration (Général, Caméra, Reconnaissance, etc.)")
        print("  • 💾 Sauvegarde et chargement de configuration")
        print("  • 📤📥 Import/Export de configurations")
        print("  • ↩️ Reset aux valeurs par défaut")
        print("  • 🔄 Rechargement dynamique")
        
        print()
        print("💡 CONSEIL : Testez les différents profils et onglets !")
        print("🔄 La fenêtre se fermera automatiquement quand vous cliquerez sur [X]")
        print()
        
        # Lancer la mainloop
        root.mainloop()
        
    except Exception as e:
        print(f"❌ ERREUR : {e}")
        import traceback
        traceback.print_exc()
    
    print("🏁 Test terminé")


if __name__ == "__main__":
    test_settings_window()