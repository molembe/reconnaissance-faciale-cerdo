#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Setup script pour Reconnaissance Faciale CERDO
==============================================

Application professionnelle de reconnaissance faciale avec interface moderne
et monitoring temps réel des performances système.

Auteur: Hopper Cerly
Version: 2.1.0
"""

from setuptools import setup, find_packages
import os
import sys

# Vérification version Python
if sys.version_info < (3, 8):
    sys.exit("❌ Python 3.8 ou supérieur requis")

# Lecture du README
def read_readme():
    """Lit le fichier README pour la description longue"""
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return """
    # Reconnaissance Faciale CERDO
    
    Application professionnelle de reconnaissance faciale avec:
    - Interface moderne CustomTkinter
    - Monitoring temps réel CPU/RAM/FPS
    - Base de données locale des visages
    - API REST optionnelle
    - Notifications système
    """

# Lecture des requirements
def read_requirements():
    """Lit le fichier requirements.txt"""
    req_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(req_path):
        with open(req_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Filtrer les commentaires et lignes vides
        requirements = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                # Gérer les conditions de plateforme
                if ';' in line:
                    requirements.append(line)
                else:
                    requirements.append(line)
        return requirements
    return []

# Configuration du package
setup(
    # === INFORMATIONS BASIQUES ===
    name="reconnaissance-faciale-cerdo",
    version="2.1.0",
    description="Application professionnelle de reconnaissance faciale avec monitoring temps réel",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    
    # === AUTEUR & CONTACT ===
    author="Hopper Cerly",
    author_email="hopper.cerly@example.com",  # À modifier
    maintainer="Hopper Cerly",
    
    # === URLs PROJECT ===
    url="https://github.com/HopperCerly/reconnaissance-faciale-cerdo",  # À modifier
    project_urls={
        "Documentation": "https://github.com/HopperCerly/reconnaissance-faciale-cerdo/docs",
        "Source Code": "https://github.com/HopperCerly/reconnaissance-faciale-cerdo",
        "Bug Tracker": "https://github.com/HopperCerly/reconnaissance-faciale-cerdo/issues",
    },
    
    # === CLASSIFICATION ===
    classifiers=[
        # Statut de développement
        "Development Status :: 4 - Beta",
        
        # Public visé
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Intended Audience :: End Users/Desktop",
        
        # Licence
        "License :: OSI Approved :: MIT License",
        
        # Systèmes supportés
        "Operating System :: OS Independent",
        "Operating System :: Microsoft :: Windows :: Windows 10",
        "Operating System :: Microsoft :: Windows :: Windows 11",
        "Operating System :: POSIX :: Linux",
        "Operating System :: MacOS",
        
        # Versions Python
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        
        # Catégories
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Multimedia :: Graphics :: Capture :: Digital Camera",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Desktop Environment",
        
        # Interface
        "Environment :: X11 Applications",
        "Environment :: Win32 (MS Windows)",
        "Environment :: MacOS X",
    ],
    
    # === MOTS-CLÉS ===
    keywords="facial-recognition, computer-vision, opencv, machine-learning, gui, monitoring, real-time",
    
    # === LICENCE ===
    license="MIT",
    
    # === STRUCTURE DU PROJET ===
    packages=find_packages(),
    package_data={
        '': [
            '*.md',
            '*.txt',
            '*.yaml',
            '*.json',
            'config/*.yaml',
            'sounds/*.wav',
            'sounds/*.txt',
            'faces_database/*.json',
            'faces_database/*.md',
        ],
    },
    include_package_data=True,
    
    # === DÉPENDANCES ===
    python_requires=">=3.8",
    install_requires=read_requirements(),
    
    # === DÉPENDANCES OPTIONNELLES ===
    extras_require={
        "advanced": [
            "face-recognition>=1.3.0",
            "dlib>=19.24.0",
            "mediapipe>=0.10.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.7.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "server": [
            "flask>=2.3.0",
            "flask-cors>=4.0.0",
            "requests>=2.31.0",
        ],
        "all": [
            "face-recognition>=1.3.0",
            "dlib>=19.24.0",
            "mediapipe>=0.10.0",
            "pytest>=7.4.0",
            "black>=23.7.0",
            "flask>=2.3.0",
            "flask-cors>=4.0.0",
        ]
    },
    
    # === SCRIPTS & POINTS D'ENTRÉE ===
    entry_points={
        'console_scripts': [
            'cerdo-gui=gui_multi_windows:main',
            'cerdo-api=api_rest:main',
            'cerdo-monitoring=monitoring_optimized_fixed:main',
            'cerdo-demo=demo_complete:main',
        ],
    },
    
    # === FICHIERS DE DONNÉES ===
    data_files=[
        ('config', ['config/config_default.yaml']),
        ('docs', [f for f in os.listdir('.') if f.endswith('.md')]),
    ],
    
    # === OPTIONS DE BUILD ===
    zip_safe=False,
    
    # === COMPATIBILITÉ ===
    platforms=["any"],
)

# === POST-INSTALLATION ===
def post_install():
    """Actions à effectuer après installation"""
    print("🎉 Installation terminée avec succès!")
    print("📋 Commandes disponibles:")
    print("  • cerdo-gui          - Interface principale")
    print("  • cerdo-monitoring   - Monitoring système")
    print("  • cerdo-api          - API REST")
    print("  • cerdo-demo         - Démonstration complète")
    print("")
    print("📖 Pour démarrer:")
    print("  python -m pip install -e .")
    print("  cerdo-gui")

if __name__ == "__main__":
    post_install()