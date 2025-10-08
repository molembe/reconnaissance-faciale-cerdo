#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script d'audit pour identifier les boutons manquants dans l'interface GUI.
"""

import re
from pathlib import Path

def extract_methods_with_dialog(file_path):
    """Extrait toutes les méthodes qui se terminent par _dialog."""
    methods = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Rechercher toutes les méthodes *_dialog
        pattern = r'def\s+(\w*_dialog)\s*\('
        matches = re.findall(pattern, content)
        methods.extend(matches)
        
        # Rechercher d'autres méthodes d'interface importantes
        important_patterns = [
            r'def\s+(show_\w+)\s*\(',
            r'def\s+(toggle_\w+)\s*\(',
            r'def\s+(train_\w+)\s*\(',
            r'def\s+(clear_\w+)\s*\(',
            r'def\s+(refresh_\w+)\s*\('
        ]
        
        for pattern in important_patterns:
            matches = re.findall(pattern, content)
            methods.extend(matches)
            
    except Exception as e:
        print(f"Erreur lecture {file_path}: {e}")
    
    return sorted(set(methods))

def extract_button_commands(file_path):
    """Extrait toutes les commandes de boutons utilisées."""
    commands = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Rechercher toutes les commandes dans les boutons
        pattern = r'command=self\.(\w+)'
        matches = re.findall(pattern, content)
        commands.extend(matches)
        
    except Exception as e:
        print(f"Erreur lecture {file_path}: {e}")
    
    return sorted(set(commands))

def main():
    gui_file = Path("gui_modern.py")
    
    if not gui_file.exists():
        print("❌ Fichier gui_modern.py non trouvé")
        return
    
    print("🔍 AUDIT DES BOUTONS - Reconnaissance Faciale Cerdo")
    print("=" * 60)
    
    # 1. Extraire toutes les méthodes disponibles
    all_methods = extract_methods_with_dialog(gui_file)
    print(f"\n📋 Méthodes disponibles ({len(all_methods)}) :")
    for method in all_methods:
        print(f"  ✅ {method}")
    
    # 2. Extraire toutes les commandes utilisées dans les boutons
    button_commands = extract_button_commands(gui_file)
    print(f"\n🔘 Commandes utilisées dans les boutons ({len(button_commands)}) :")
    for command in button_commands:
        print(f"  🔘 {command}")
    
    # 3. Trouver les méthodes non utilisées (potentiels boutons manquants)
    unused_methods = set(all_methods) - set(button_commands)
    if unused_methods:
        print(f"\n⚠️  MÉTHODES SANS BOUTONS ({len(unused_methods)}) :")
        for method in sorted(unused_methods):
            print(f"  ❌ {method} - BOUTON MANQUANT ?")
    else:
        print(f"\n✅ Toutes les méthodes ont des boutons correspondants")
    
    # 4. Vérifier les boutons qui appellent des méthodes inexistantes
    missing_methods = set(button_commands) - set(all_methods)
    if missing_methods:
        print(f"\n🔴 BOUTONS AVEC MÉTHODES MANQUANTES ({len(missing_methods)}) :")
        for method in sorted(missing_methods):
            print(f"  🔴 {method} - MÉTHODE MANQUANTE !")
    
    print(f"\n📊 RÉSUMÉ :")
    print(f"  • Méthodes totales: {len(all_methods)}")
    print(f"  • Boutons connectés: {len(button_commands)}")
    print(f"  • Boutons manquants: {len(unused_methods)}")
    print(f"  • Méthodes manquantes: {len(missing_methods)}")
    
    if unused_methods:
        print(f"\n🔧 ACTIONS RECOMMANDÉES :")
        for method in sorted(unused_methods):
            button_name = method.replace('_dialog', '').replace('_', ' ').title()
            print(f"  • Ajouter bouton '{button_name}' pour {method}")

if __name__ == "__main__":
    main()