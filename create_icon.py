#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Générateur d'icône MG pour Wabata Setup
======================================

Crée un icône professionnel avec les initiales MG
Format .ico compatible Windows

Auteur: Hopper Cerly
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_mg_icon():
    """Crée un icône avec les initiales MG"""
    
    # Configurations d'icône
    sizes = [16, 32, 48, 64, 128, 256]  # Tailles multiples pour .ico
    background_color = "#2E3440"  # Bleu foncé moderne
    text_color = "#88C0D0"  # Bleu clair
    border_color = "#5E81AC"  # Bleu moyen
    
    images = []
    
    for size in sizes:
        # Créer image avec transparence
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Dessiner cercle de fond
        margin = max(2, size // 16)
        circle_coords = [margin, margin, size - margin - 1, size - margin - 1]
        draw.ellipse(circle_coords, fill=background_color, outline=border_color, width=max(1, size // 32))
        
        # Calculer taille de police
        font_size = max(8, int(size * 0.35))
        
        # Essayer de charger une police système
        try:
            # Tentative avec police Windows
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            try:
                # Fallback vers police par défaut
                font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", font_size)
            except:
                try:
                    # Autre tentative
                    font = ImageFont.truetype("calibri.ttf", font_size)
                except:
                    # Police par défaut PIL
                    font = ImageFont.load_default()
        
        # Texte "MG"
        text = "MG"
        
        # Calculer position pour centrer le texte
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (size - text_width) // 2
        y = (size - text_height) // 2 - max(1, size // 32)
        
        # Effet d'ombre
        shadow_offset = max(1, size // 64)
        if shadow_offset > 0:
            draw.text((x + shadow_offset, y + shadow_offset), text, 
                     fill=(0, 0, 0, 128), font=font)
        
        # Texte principal
        draw.text((x, y), text, fill=text_color, font=font)
        
        images.append(img)
        
        print(f"✅ Taille {size}x{size} générée")
    
    # Sauvegarder comme fichier .ico multi-tailles
    icon_path = "wabata_icon.ico"
    images[0].save(icon_path, format='ICO', sizes=[(img.width, img.height) for img in images])
    
    print(f"🎯 Icône créé: {icon_path}")
    
    # Créer aussi une version PNG pour prévisualisation
    png_path = "wabata_icon_preview.png"
    images[-1].save(png_path, format='PNG')  # Plus grande taille pour preview
    print(f"👁️ Prévisualisation: {png_path}")
    
    return icon_path

def create_alternative_mg_icon():
    """Version alternative avec style différent"""
    
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Style gradient moderne
    # Fond carré arrondi
    corner_radius = size // 8
    square_coords = [10, 10, size - 10, size - 10]
    
    # Créer effet de dégradé manuel
    for i in range(size - 20):
        alpha = int(255 * (1 - i / (size - 20)) * 0.8)
        color = (46, 52, 64, alpha)  # Bleu foncé avec transparence
        draw.rectangle([10 + i//4, 10 + i//4, size - 10 - i//4, size - 10 - i//4], 
                      fill=color)
    
    # Bordure moderne
    draw.rounded_rectangle(square_coords, radius=corner_radius, 
                          outline=(94, 129, 172, 255), width=3)
    
    # Texte MG avec effet moderne
    try:
        font = ImageFont.truetype("arial.ttf", 80)
    except:
        font = ImageFont.load_default()
    
    text = "MG"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - 5
    
    # Effet néon
    for offset in range(5, 0, -1):
        alpha = int(255 * (offset / 5) * 0.3)
        glow_color = (136, 192, 208, alpha)
        draw.text((x + offset, y + offset), text, fill=glow_color, font=font)
    
    # Texte principal
    draw.text((x, y), text, fill=(136, 192, 208, 255), font=font)
    
    # Sauvegarder version alternative
    alt_path = "wabata_icon_alt.ico"
    img.save(alt_path, format='ICO')
    
    print(f"🎨 Icône alternatif: {alt_path}")
    return alt_path

def main():
    """Fonction principale"""
    print("🎨 Création des icônes MG pour Wabata...")
    print("=" * 50)
    
    # Vérifier PIL
    try:
        from PIL import Image, ImageDraw, ImageFont
        print("✅ Pillow détecté")
    except ImportError:
        print("❌ Pillow manquant. Installation...")
        import subprocess
        subprocess.run(["pip", "install", "pillow"])
    
    # Créer icônes
    icon1 = create_mg_icon()
    print()
    icon2 = create_alternative_mg_icon()
    
    print("\n" + "=" * 50)
    print("🎉 Icônes créés avec succès!")
    print(f"📁 Fichiers générés:")
    print(f"   • wabata_icon.ico (principal)")
    print(f"   • wabata_icon_alt.ico (alternatif)")  
    print(f"   • wabata_icon_preview.png (prévisualisation)")
    print("\n🎯 Prêt pour création de wabata.exe!")

if __name__ == "__main__":
    main()