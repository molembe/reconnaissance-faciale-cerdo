#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script utilitaire pour gérer les images dans l'application de reconnaissance faciale.
Permet d'organiser facilement les images entre data/ et faces_database/.

Author: Hopper Cerly
Date: 2025-10-08
"""

import os
import shutil
from pathlib import Path
import sys

def list_known_faces():
    """Liste toutes les images dans data/known_faces."""
    known_faces_dir = Path("data/known_faces")
    if not known_faces_dir.exists():
        print("❌ Le dossier data/known_faces n'existe pas")
        return []
    
    images = []
    for file in known_faces_dir.iterdir():
        if file.is_file() and file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
            images.append(file)
    
    print(f"📁 Trouvé {len(images)} images dans data/known_faces:")
    for i, img in enumerate(images, 1):
        size_mb = img.stat().st_size / (1024*1024)
        print(f"  {i:2}. {img.name} ({size_mb:.1f} MB)")
    
    return images

def list_faces_database():
    """Liste toutes les personnes dans faces_database."""
    faces_db_dir = Path("faces_database")
    if not faces_db_dir.exists():
        print("❌ Le dossier faces_database n'existe pas")
        return {}
    
    persons = {}
    for person_dir in faces_db_dir.iterdir():
        if person_dir.is_dir() and not person_dir.name.startswith('.'):
            images = []
            for file in person_dir.iterdir():
                if file.is_file() and file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                    images.append(file)
            persons[person_dir.name] = images
    
    print(f"👥 Trouvé {len(persons)} personnes dans faces_database:")
    for person, images in persons.items():
        print(f"  📁 {person}: {len(images)} images")
        for img in images:
            size_mb = img.stat().st_size / (1024*1024)
            print(f"    - {img.name} ({size_mb:.1f} MB)")
    
    return persons

def move_to_faces_database(image_path, person_name):
    """Déplace une image vers faces_database/person_name/."""
    faces_db_dir = Path("faces_database")
    person_dir = faces_db_dir / person_name
    
    # Créer le dossier de la personne si nécessaire
    person_dir.mkdir(parents=True, exist_ok=True)
    
    # Copier l'image
    source = Path(image_path)
    destination = person_dir / source.name
    
    try:
        shutil.copy2(source, destination)
        print(f"✅ Image copiée: {source.name} → {person_name}/")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la copie: {e}")
        return False

def organize_known_faces():
    """Assistant pour organiser les images de data/known_faces vers faces_database."""
    print("🎯 Assistant d'Organisation des Images\n")
    
    # Lister les images existantes
    images = list_known_faces()
    if not images:
        return
    
    print("\n" + "="*50)
    
    # Pour chaque image, demander où la placer
    for img in images:
        print(f"\n📸 Image: {img.name}")
        print("Options:")
        print("  1. Créer/ajouter à une personne")
        print("  2. Ignorer cette image")
        print("  3. Arrêter l'organisation")
        
        choice = input("Votre choix (1-3): ").strip()
        
        if choice == "1":
            person_name = input("Nom de la personne (ex: John_Doe): ").strip()
            if person_name:
                success = move_to_faces_database(img, person_name)
                if success:
                    # Optionnel: supprimer l'original
                    remove = input("Supprimer l'image originale? (y/N): ").strip().lower()
                    if remove == 'y':
                        try:
                            img.unlink()
                            print(f"🗑️ Image originale supprimée")
                        except Exception as e:
                            print(f"❌ Erreur suppression: {e}")
        elif choice == "2":
            print("⏭️ Image ignorée")
            continue
        elif choice == "3":
            print("🛑 Organisation arrêtée")
            break
        else:
            print("❌ Choix invalide")

def create_person_folder():
    """Crée un nouveau dossier pour une personne."""
    person_name = input("Nom de la nouvelle personne (ex: John_Doe): ").strip()
    
    if not person_name:
        print("❌ Nom requis")
        return
    
    faces_db_dir = Path("faces_database")
    person_dir = faces_db_dir / person_name
    
    if person_dir.exists():
        print(f"❌ Le dossier {person_name} existe déjà")
        return
    
    try:
        person_dir.mkdir(parents=True, exist_ok=True)
        print(f"✅ Dossier créé: faces_database/{person_name}/")
        print(f"💡 Ajoutez maintenant des photos dans ce dossier")
    except Exception as e:
        print(f"❌ Erreur création dossier: {e}")

def show_statistics():
    """Affiche les statistiques des images."""
    print("📊 Statistiques des Images\n")
    
    # Statistiques data/known_faces
    known_faces = list_known_faces()
    total_size_known = sum(img.stat().st_size for img in known_faces) / (1024*1024)
    
    print(f"\n🗂️ data/known_faces:")
    print(f"  Images: {len(known_faces)}")
    print(f"  Taille totale: {total_size_known:.1f} MB")
    
    # Statistiques faces_database
    print(f"\n📁 faces_database:")
    persons = list_faces_database()
    total_images_db = sum(len(images) for images in persons.values())
    total_size_db = 0
    
    for images in persons.values():
        total_size_db += sum(img.stat().st_size for img in images)
    total_size_db /= (1024*1024)
    
    print(f"  Personnes: {len(persons)}")
    print(f"  Images: {total_images_db}")
    print(f"  Taille totale: {total_size_db:.1f} MB")
    
    print(f"\n🎯 Total général:")
    print(f"  Images: {len(known_faces) + total_images_db}")
    print(f"  Taille: {total_size_known + total_size_db:.1f} MB")

def main():
    """Menu principal."""
    while True:
        print("\n" + "="*60)
        print("🎭 Gestionnaire d'Images - Reconnaissance Faciale Cerdo")
        print("="*60)
        print()
        print("1. 📊 Voir les statistiques")
        print("2. 📋 Lister data/known_faces")
        print("3. 👥 Lister faces_database")
        print("4. 🎯 Organiser les images (data → faces_database)")
        print("5. 📁 Créer un dossier personne")
        print("6. 🚪 Quitter")
        print()
        
        choice = input("Votre choix (1-6): ").strip()
        
        if choice == "1":
            show_statistics()
        elif choice == "2":
            list_known_faces()
        elif choice == "3":
            list_faces_database()
        elif choice == "4":
            organize_known_faces()
        elif choice == "5":
            create_person_folder()
        elif choice == "6":
            print("👋 Au revoir!")
            break
        else:
            print("❌ Choix invalide")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Au revoir!")
    except Exception as e:
        print(f"\n❌ Erreur: {e}")