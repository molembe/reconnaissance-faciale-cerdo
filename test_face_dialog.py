"""
Script de test pour la nouvelle interface d'ajout de visages
===========================================================

Test rapide de la nouvelle interface améliorée
"""

import customtkinter as ctk
from face_management_dialogs import show_add_face_dialog

class DummyMainApp:
    """Application factice pour tester le dialog"""
    
    def __init__(self):
        # Simuler le détecteur
        class DummyDetector:
            def detect_faces(self, image):
                # Retourner des faces factices pour test
                h, w = image.shape[:2]
                return [(w//4, h//4, w//2, h//2)]  # Face au centre
        
        self.detector = DummyDetector()
        self.recognizer = None

def test_dialog():
    """Test de la nouvelle interface"""
    print("🧪 Test de la nouvelle interface d'ajout de visages")
    
    # Configuration CustomTkinter
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # Fenêtre principale de test
    root = ctk.CTk()
    root.title("🧪 Test Interface Améliorée")
    root.geometry("500x300")
    
    # Application factice
    dummy_app = DummyMainApp()
    
    def open_dialog():
        """Ouvre le dialog d'ajout"""
        result = show_add_face_dialog(root, dummy_app)
        if result:
            print(f"✅ Résultat: {result}")
        else:
            print("❌ Dialog annulé")
    
    # Interface de test
    title_label = ctk.CTkLabel(
        root,
        text="🧪 TEST INTERFACE AMÉLIORÉE",
        font=ctk.CTkFont(size=20, weight="bold")
    )
    title_label.pack(pady=30)
    
    info_label = ctk.CTkLabel(
        root,
        text="Nouvelle interface d'ajout de visages avec :\n\n"
             "✅ Positionnement corrigé (plus haut)\n"
             "✅ Design moderne et coloré\n"
             "✅ Interface plus large (900x650)\n"
             "✅ Boutons stylisés\n"
             "✅ Sections bien organisées",
        font=ctk.CTkFont(size=12),
        justify="left"
    )
    info_label.pack(pady=20)
    
    # Bouton de test
    test_btn = ctk.CTkButton(
        root,
        text="🚀 Tester la Nouvelle Interface",
        width=250,
        height=50,
        font=ctk.CTkFont(size=16, weight="bold"),
        fg_color="#4CAF50",
        hover_color="#45a049",
        command=open_dialog
    )
    test_btn.pack(pady=30)
    
    # Bouton fermer
    close_btn = ctk.CTkButton(
        root,
        text="❌ Fermer",
        width=100,
        height=35,
        fg_color="gray",
        command=root.destroy
    )
    close_btn.pack(pady=10)
    
    print("📱 Interface de test lancée")
    root.mainloop()

if __name__ == "__main__":
    test_dialog()