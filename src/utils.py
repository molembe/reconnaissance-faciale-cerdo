#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Module utilitaires pour l'application de reconnaissance faciale.

Author: Hopper Cerly
Date: 2025-09-27
"""

import logging
import os
import sys
from pathlib import Path
from typing import List, Tuple, Optional
import cv2
import numpy as np
from datetime import datetime


def setup_logging(verbose: bool = False, log_file: Optional[str] = None) -> None:
    """
    Configure le système de logging.
    
    Args:
        verbose (bool): Mode verbose (DEBUG) ou normal (INFO).
        log_file (str, optional): Fichier de log optionnel.
    """
    # Niveau de log
    level = logging.DEBUG if verbose else logging.INFO
    
    # Format des messages
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Handler pour la console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # Configuration du logger principal
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(console_handler)
    
    # Handler pour fichier si spécifié
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # Réduire le niveau de log pour certains modules tiers
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('PIL').setLevel(logging.WARNING)


def create_directories(base_dir: str) -> None:
    """
    Crée les répertoires nécessaires pour l'application.
    
    Args:
        base_dir (str): Répertoire de base pour les données.
    """
    directories = [
        base_dir,
        f"{base_dir}/raw",
        f"{base_dir}/processed",
        f"{base_dir}/detected_faces",
        f"{base_dir}/known_faces",
        f"{base_dir}/unknown_faces",
        "logs",
        "models"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    logging.info(f"Répertoires créés dans {base_dir}")


def validate_image_file(image_path: str) -> bool:
    """
    Valide qu'un fichier est une image supportée.
    
    Args:
        image_path (str): Chemin vers le fichier.
        
    Returns:
        bool: True si le fichier est une image valide.
    """
    if not os.path.exists(image_path):
        return False
    
    # Extensions supportées
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
    
    # Vérifier l'extension
    ext = Path(image_path).suffix.lower()
    if ext not in valid_extensions:
        return False
    
    # Essayer de charger l'image avec OpenCV
    try:
        image = cv2.imread(image_path)
        return image is not None
    except Exception:
        return False


def resize_image(image: np.ndarray, max_width: int = 800, max_height: int = 600) -> np.ndarray:
    """
    Redimensionne une image en préservant le ratio d'aspect.
    
    Args:
        image (np.ndarray): Image à redimensionner.
        max_width (int): Largeur maximale.
        max_height (int): Hauteur maximale.
        
    Returns:
        np.ndarray: Image redimensionnée.
    """
    height, width = image.shape[:2]
    
    # Calculer le ratio de redimensionnement
    ratio_width = max_width / width
    ratio_height = max_height / height
    ratio = min(ratio_width, ratio_height)
    
    # Si l'image est déjà plus petite, ne pas l'agrandir
    if ratio >= 1.0:
        return image
    
    # Nouvelles dimensions
    new_width = int(width * ratio)
    new_height = int(height * ratio)
    
    # Redimensionner
    resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
    
    return resized


def enhance_image(image: np.ndarray) -> np.ndarray:
    """
    Améliore la qualité d'une image pour la détection de visages.
    
    Args:
        image (np.ndarray): Image originale.
        
    Returns:
        np.ndarray: Image améliorée.
    """
    # Convertir en niveaux de gris temporairement pour l'amélioration
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    
    # Égalisation d'histogramme adaptatif (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced_gray = clahe.apply(gray)
    
    # Si l'image était en couleur, reconvertir
    if len(image.shape) == 3:
        # Recombiner avec les canaux de couleur originaux
        yuv = cv2.cvtColor(image, cv2.COLOR_BGR2YUV)
        yuv[:, :, 0] = enhanced_gray
        enhanced = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)
    else:
        enhanced = enhanced_gray
    
    return enhanced


def get_camera_list() -> List[int]:
    """
    Retourne la liste des caméras disponibles.
    
    Returns:
        List[int]: Liste des indices de caméras disponibles.
    """
    available_cameras = []
    
    # Tester jusqu'à 10 caméras
    for i in range(10):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                available_cameras.append(i)
            cap.release()
    
    return available_cameras


def save_image_with_timestamp(image: np.ndarray, 
                             base_name: str = "image",
                             output_dir: str = "data/processed",
                             format: str = "jpg") -> str:
    """
    Sauvegarde une image avec un horodatage.
    
    Args:
        image (np.ndarray): Image à sauvegarder.
        base_name (str): Nom de base du fichier.
        output_dir (str): Répertoire de sortie.
        format (str): Format de l'image (jpg, png, etc.).
        
    Returns:
        str: Chemin vers le fichier sauvegardé.
    """
    # Créer le répertoire si nécessaire
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Générer le nom du fichier avec timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # Millisecondes
    filename = f"{base_name}_{timestamp}.{format}"
    filepath = Path(output_dir) / filename
    
    # Sauvegarder l'image
    cv2.imwrite(str(filepath), image)
    
    return str(filepath)


def create_image_collage(images: List[np.ndarray], 
                        cols: int = 3,
                        max_size: Tuple[int, int] = (200, 200)) -> np.ndarray:
    """
    Crée un collage d'images.
    
    Args:
        images (List[np.ndarray]): Liste d'images.
        cols (int): Nombre de colonnes dans le collage.
        max_size (Tuple[int, int]): Taille maximale de chaque image.
        
    Returns:
        np.ndarray: Image collage.
    """
    if not images:
        return np.zeros((100, 100, 3), dtype=np.uint8)
    
    # Redimensionner toutes les images
    resized_images = []
    for img in images:
        resized = resize_image_to_size(img, max_size)
        resized_images.append(resized)
    
    # Calculer les dimensions du collage
    rows = (len(resized_images) + cols - 1) // cols
    
    # Créer le collage
    collage_height = rows * max_size[1]
    collage_width = cols * max_size[0]
    
    # S'assurer que toutes les images ont 3 canaux
    collage = np.zeros((collage_height, collage_width, 3), dtype=np.uint8)
    
    for idx, img in enumerate(resized_images):
        row = idx // cols
        col = idx % cols
        
        y_start = row * max_size[1]
        x_start = col * max_size[0]
        
        # Convertir en BGR si nécessaire
        if len(img.shape) == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        
        # Centrer l'image dans sa cellule
        img_h, img_w = img.shape[:2]
        y_offset = (max_size[1] - img_h) // 2
        x_offset = (max_size[0] - img_w) // 2
        
        collage[y_start + y_offset:y_start + y_offset + img_h,
                x_start + x_offset:x_start + x_offset + img_w] = img
    
    return collage


def resize_image_to_size(image: np.ndarray, target_size: Tuple[int, int]) -> np.ndarray:
    """
    Redimensionne une image à une taille exacte en préservant le ratio.
    
    Args:
        image (np.ndarray): Image à redimensionner.
        target_size (Tuple[int, int]): Taille cible (largeur, hauteur).
        
    Returns:
        np.ndarray: Image redimensionnée.
    """
    target_width, target_height = target_size
    height, width = image.shape[:2]
    
    # Calculer le ratio pour préserver l'aspect
    ratio_width = target_width / width
    ratio_height = target_height / height
    ratio = min(ratio_width, ratio_height)
    
    # Nouvelles dimensions
    new_width = int(width * ratio)
    new_height = int(height * ratio)
    
    # Redimensionner
    resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
    
    # Créer une image de la taille cible avec des bordures noires si nécessaire
    result = np.zeros((target_height, target_width, 3) if len(image.shape) == 3 else (target_height, target_width), dtype=np.uint8)
    
    # Centrer l'image redimensionnée
    y_offset = (target_height - new_height) // 2
    x_offset = (target_width - new_width) // 2
    
    if len(image.shape) == 3:
        result[y_offset:y_offset + new_height, x_offset:x_offset + new_width] = resized
    else:
        result[y_offset:y_offset + new_height, x_offset:x_offset + new_width] = resized
    
    return result


def get_system_info() -> dict:
    """
    Retourne les informations système utiles pour le diagnostic.
    
    Returns:
        dict: Informations système.
    """
    import platform
    
    info = {
        'platform': platform.system(),
        'platform_version': platform.version(),
        'python_version': platform.python_version(),
        'opencv_version': cv2.__version__,
        'cpu_count': os.cpu_count(),
        'current_dir': os.getcwd()
    }
    
    # Informations sur les caméras
    info['available_cameras'] = get_camera_list()
    
    return info


def print_system_info() -> None:
    """
    Affiche les informations système.
    """
    info = get_system_info()
    
    print("=== Informations Système ===")
    for key, value in info.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    print("=" * 30)


def benchmark_camera_performance(camera_index: int = 0, duration: int = 10) -> dict:
    """
    Teste les performances d'une caméra.
    
    Args:
        camera_index (int): Index de la caméra.
        duration (int): Durée du test en secondes.
        
    Returns:
        dict: Résultats du benchmark.
    """
    import time
    
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        return {"error": f"Impossible d'ouvrir la caméra {camera_index}"}
    
    # Configuration
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    start_time = time.time()
    frame_count = 0
    
    print(f"Test de performance caméra {camera_index} pendant {duration}s...")
    
    while time.time() - start_time < duration:
        ret, frame = cap.read()
        if ret:
            frame_count += 1
        else:
            break
    
    cap.release()
    
    elapsed_time = time.time() - start_time
    fps = frame_count / elapsed_time if elapsed_time > 0 else 0
    
    results = {
        'camera_index': camera_index,
        'duration': elapsed_time,
        'frames_captured': frame_count,
        'fps': fps,
        'resolution': (640, 480)
    }
    
    return results