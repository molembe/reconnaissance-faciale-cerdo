#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Module d'analyse d'émotions offline utilisant uniquement OpenCV.
Détecte les émotions de base sans connexion internet.

Author: Hopper Cerly
Date: 2025-09-28
"""

import cv2
import numpy as np
import logging
from typing import Dict, Tuple, List, Optional
import math


class EmotionDetector:
    """
    Détecteur d'émotions offline utilisant des techniques de vision par ordinateur.
    Analyse les expressions faciales pour détecter les émotions de base.
    """
    
    def __init__(self):
        """Initialise le détecteur d'émotions."""
        self.logger = logging.getLogger(__name__)
        
        # Émotions de base détectables
        self.emotions = {
            'neutral': '😐',
            'happy': '😊', 
            'sad': '😢',
            'angry': '😠',
            'surprised': '😲',
            'fear': '😨',
            'disgust': '🤢'
        }
        
        # Points clés du visage (approximatifs pour Haar Cascade)
        self.face_landmarks = {
            'left_eye': (0.35, 0.35),
            'right_eye': (0.65, 0.35),
            'nose': (0.5, 0.55),
            'left_mouth': (0.35, 0.75),
            'right_mouth': (0.65, 0.75),
            'center_mouth': (0.5, 0.75)
        }
        
        # Seuils d'analyse
        self.thresholds = {
            'smile_threshold': 0.6,
            'eye_aspect_ratio_threshold': 0.25,
            'mouth_aspect_ratio_threshold': 0.5
        }
        
        self.logger.info("Détecteur d'émotions offline initialisé")
    
    def detect_emotion(self, face_image: np.ndarray, face_rect: Tuple[int, int, int, int]) -> Dict:
        """
        Détecte l'émotion principale d'un visage.
        
        Args:
            face_image (np.ndarray): Image du visage (région découpée).
            face_rect (Tuple): Rectangle du visage (x, y, w, h).
            
        Returns:
            Dict: Résultats d'analyse avec émotion, confiance et détails.
        """
        try:
            # Analyser les caractéristiques faciales
            features = self._analyze_facial_features(face_image)
            
            # Détecter l'émotion basée sur les caractéristiques
            emotion_scores = self._calculate_emotion_scores(features)
            
            # Trouver l'émotion dominante
            primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            emotion_name = primary_emotion[0]
            confidence = primary_emotion[1]
            
            # Préparer le résultat
            result = {
                'emotion': emotion_name,
                'emoji': self.emotions.get(emotion_name, '😐'),
                'confidence': confidence,
                'all_scores': emotion_scores,
                'features': features,
                'analysis_success': True
            }
            
            self.logger.debug(f"Émotion détectée: {emotion_name} ({confidence:.2f})")
            return result
            
        except Exception as e:
            self.logger.error(f"Erreur détection émotion: {e}")
            return {
                'emotion': 'unknown',
                'emoji': '❓',
                'confidence': 0.0,
                'all_scores': {},
                'features': {},
                'analysis_success': False,
                'error': str(e)
            }
    
    def _analyze_facial_features(self, face_image: np.ndarray) -> Dict:
        """
        Analyse les caractéristiques faciales de base.
        
        Args:
            face_image (np.ndarray): Image du visage en niveaux de gris.
            
        Returns:
            Dict: Caractéristiques extraites.
        """
        # Convertir en niveaux de gris si nécessaire
        if len(face_image.shape) == 3:
            gray_face = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
        else:
            gray_face = face_image
        
        h, w = gray_face.shape
        features = {}
        
        # === ANALYSE DE LA BOUCHE ===
        mouth_region = self._get_mouth_region(gray_face, w, h)
        features.update(self._analyze_mouth(mouth_region))
        
        # === ANALYSE DES YEUX ===
        eye_regions = self._get_eye_regions(gray_face, w, h)
        features.update(self._analyze_eyes(eye_regions))
        
        # === ANALYSE DES SOURCILS ===
        eyebrow_regions = self._get_eyebrow_regions(gray_face, w, h)
        features.update(self._analyze_eyebrows(eyebrow_regions))
        
        # === ANALYSE GLOBALE ===
        features.update(self._analyze_face_geometry(gray_face))
        
        return features
    
    def _get_mouth_region(self, gray_face: np.ndarray, w: int, h: int) -> np.ndarray:
        """Extrait la région de la bouche."""
        mouth_y_start = int(h * 0.65)
        mouth_y_end = int(h * 0.9)
        mouth_x_start = int(w * 0.25)
        mouth_x_end = int(w * 0.75)
        
        return gray_face[mouth_y_start:mouth_y_end, mouth_x_start:mouth_x_end]
    
    def _analyze_mouth(self, mouth_region: np.ndarray) -> Dict:
        """Analyse la région de la bouche pour détecter sourires, tristesse."""
        if mouth_region.size == 0:
            return {'mouth_curvature': 0, 'mouth_openness': 0, 'smile_detected': False}
        
        features = {}
        
        try:
            # Détection de contours pour analyser la forme de la bouche
            edges = cv2.Canny(mouth_region, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Plus grand contour (probablement la bouche)
                mouth_contour = max(contours, key=cv2.contourArea)
                
                # Analyser la courbure (sourire vs tristesse)
                features['mouth_curvature'] = self._calculate_mouth_curvature(mouth_contour)
                
                # Analyser l'ouverture
                features['mouth_openness'] = self._calculate_mouth_openness(mouth_contour, mouth_region.shape)
                
                # Détecter un sourire
                features['smile_detected'] = features['mouth_curvature'] > self.thresholds['smile_threshold']
            else:
                features = {'mouth_curvature': 0, 'mouth_openness': 0, 'smile_detected': False}
        
        except:
            features = {'mouth_curvature': 0, 'mouth_openness': 0, 'smile_detected': False}
        
        return features
    
    def _calculate_mouth_curvature(self, contour: np.ndarray) -> float:
        """Calcule la courbure de la bouche (positive = sourire, négative = tristesse)."""
        if len(contour) < 5:
            return 0.0
        
        # Trouver les points extrêmes
        leftmost = tuple(contour[contour[:, :, 0].argmin()][0])
        rightmost = tuple(contour[contour[:, :, 0].argmax()][0])
        topmost = tuple(contour[contour[:, :, 1].argmin()][0])
        bottommost = tuple(contour[contour[:, :, 1].argmax()][0])
        
        # Calculer la courbure basée sur la position relative des points
        center_x = (leftmost[0] + rightmost[0]) / 2
        center_y = (topmost[1] + bottommost[1]) / 2
        
        # Si les coins de la bouche sont plus hauts que le centre = sourire
        # Si plus bas = tristesse
        mouth_corners_avg_y = (leftmost[1] + rightmost[1]) / 2
        curvature = (center_y - mouth_corners_avg_y) / max(rightmost[0] - leftmost[0], 1)
        
        return float(curvature)
    
    def _calculate_mouth_openness(self, contour: np.ndarray, region_shape: Tuple[int, int]) -> float:
        """Calcule l'ouverture de la bouche (0 = fermée, 1 = très ouverte)."""
        if len(contour) < 3:
            return 0.0
        
        # Calculer l'aire du contour par rapport à la région
        area = cv2.contourArea(contour)
        region_area = region_shape[0] * region_shape[1]
        
        openness = area / max(region_area, 1)
        return min(openness * 5, 1.0)  # Normaliser
    
    def _get_eye_regions(self, gray_face: np.ndarray, w: int, h: int) -> Dict:
        """Extrait les régions des yeux."""
        eye_y_start = int(h * 0.25)
        eye_y_end = int(h * 0.5)
        
        left_eye_x_start = int(w * 0.15)
        left_eye_x_end = int(w * 0.45)
        
        right_eye_x_start = int(w * 0.55)
        right_eye_x_end = int(w * 0.85)
        
        return {
            'left_eye': gray_face[eye_y_start:eye_y_end, left_eye_x_start:left_eye_x_end],
            'right_eye': gray_face[eye_y_start:eye_y_end, right_eye_x_start:right_eye_x_end]
        }
    
    def _analyze_eyes(self, eye_regions: Dict) -> Dict:
        """Analyse les régions des yeux pour détecter l'ouverture, la surprise."""
        features = {}
        
        for eye_name, eye_region in eye_regions.items():
            if eye_region.size == 0:
                features[f'{eye_name}_openness'] = 0.5
                continue
            
            try:
                # Analyser l'ouverture de l'œil
                eye_openness = self._calculate_eye_openness(eye_region)
                features[f'{eye_name}_openness'] = eye_openness
            except:
                features[f'{eye_name}_openness'] = 0.5
        
        # Calculer l'ouverture moyenne
        left_openness = features.get('left_eye_openness', 0.5)
        right_openness = features.get('right_eye_openness', 0.5)
        features['eyes_avg_openness'] = (left_openness + right_openness) / 2
        
        # Détecter les yeux très ouverts (surprise/peur)
        features['eyes_wide_open'] = features['eyes_avg_openness'] > 0.8
        
        return features
    
    def _calculate_eye_openness(self, eye_region: np.ndarray) -> float:
        """Calcule l'ouverture d'un œil."""
        if eye_region.size == 0:
            return 0.5
        
        # Utiliser la variance verticale pour estimer l'ouverture
        vertical_profile = np.mean(eye_region, axis=1)
        
        # Les yeux fermés ont moins de variation verticale
        variance = np.var(vertical_profile)
        
        # Normaliser (valeurs empiriques)
        openness = min(variance / 200.0, 1.0)
        return max(openness, 0.1)
    
    def _get_eyebrow_regions(self, gray_face: np.ndarray, w: int, h: int) -> Dict:
        """Extrait les régions des sourcils."""
        brow_y_start = int(h * 0.1)
        brow_y_end = int(h * 0.3)
        
        left_brow_x_start = int(w * 0.15)
        left_brow_x_end = int(w * 0.45)
        
        right_brow_x_start = int(w * 0.55)
        right_brow_x_end = int(w * 0.85)
        
        return {
            'left_eyebrow': gray_face[brow_y_start:brow_y_end, left_brow_x_start:left_brow_x_end],
            'right_eyebrow': gray_face[brow_y_start:brow_y_end, right_brow_x_start:right_brow_x_end]
        }
    
    def _analyze_eyebrows(self, eyebrow_regions: Dict) -> Dict:
        """Analyse les sourcils pour détecter colère, surprise."""
        features = {}
        
        # Analyser l'angle et la position des sourcils
        for brow_name, brow_region in eyebrow_regions.items():
            if brow_region.size == 0:
                features[f'{brow_name}_angle'] = 0
                continue
            
            try:
                # Détecter les contours des sourcils
                edges = cv2.Canny(brow_region, 30, 100)
                contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                if contours:
                    brow_contour = max(contours, key=cv2.contourArea)
                    angle = self._calculate_eyebrow_angle(brow_contour)
                    features[f'{brow_name}_angle'] = angle
                else:
                    features[f'{brow_name}_angle'] = 0
            except:
                features[f'{brow_name}_angle'] = 0
        
        # Sourcils froncés (colère)
        left_angle = features.get('left_eyebrow_angle', 0)
        right_angle = features.get('right_eyebrow_angle', 0)
        features['eyebrows_frowning'] = abs(left_angle) > 0.3 or abs(right_angle) > 0.3
        
        return features
    
    def _calculate_eyebrow_angle(self, contour: np.ndarray) -> float:
        """Calcule l'angle d'un sourcil."""
        if len(contour) < 5:
            return 0.0
        
        # Ajuster une ligne aux points du contour
        points = contour.reshape(-1, 2)
        if len(points) < 2:
            return 0.0
        
        # Calculer la pente moyenne
        x_coords = points[:, 0]
        y_coords = points[:, 1]
        
        if len(x_coords) > 1:
            slope = np.polyfit(x_coords, y_coords, 1)[0]
            angle = math.atan(slope)
            return float(angle)
        
        return 0.0
    
    def _analyze_face_geometry(self, gray_face: np.ndarray) -> Dict:
        """Analyse la géométrie globale du visage."""
        features = {}
        
        h, w = gray_face.shape
        
        # Asymétrie du visage (peut indiquer certaines émotions)
        left_half = gray_face[:, :w//2]
        right_half = gray_face[:, w//2:]
        
        # Inverser la moitié droite pour comparaison
        right_half_flipped = cv2.flip(right_half, 1)
        
        # Redimensionner pour correspondre si nécessaire
        if right_half_flipped.shape != left_half.shape:
            right_half_flipped = cv2.resize(right_half_flipped, (left_half.shape[1], left_half.shape[0]))
        
        # Calculer la différence
        diff = cv2.absdiff(left_half, right_half_flipped)
        asymmetry = np.mean(diff) / 255.0
        
        features['face_asymmetry'] = float(asymmetry)
        features['face_symmetry'] = 1.0 - asymmetry
        
        return features
    
    def _calculate_emotion_scores(self, features: Dict) -> Dict:
        """
        Calcule les scores pour chaque émotion basés sur les caractéristiques.
        
        Args:
            features (Dict): Caractéristiques extraites du visage.
            
        Returns:
            Dict: Scores pour chaque émotion (0-1).
        """
        scores = {emotion: 0.0 for emotion in self.emotions.keys()}
        
        # Récupérer les caractéristiques avec valeurs par défaut
        mouth_curvature = features.get('mouth_curvature', 0)
        mouth_openness = features.get('mouth_openness', 0)
        smile_detected = features.get('smile_detected', False)
        eyes_openness = features.get('eyes_avg_openness', 0.5)
        eyes_wide_open = features.get('eyes_wide_open', False)
        eyebrows_frowning = features.get('eyebrows_frowning', False)
        
        # === BONHEUR (HAPPY) ===
        happiness_score = 0.0
        if smile_detected:
            happiness_score += 0.6
        if mouth_curvature > 0:
            happiness_score += min(mouth_curvature * 0.4, 0.4)
        if eyes_openness > 0.3 and eyes_openness < 0.8:  # Yeux normaux, pas trop ouverts
            happiness_score += 0.2
        scores['happy'] = min(happiness_score, 1.0)
        
        # === TRISTESSE (SAD) ===
        sadness_score = 0.0
        if mouth_curvature < -0.1:
            sadness_score += min(abs(mouth_curvature) * 0.6, 0.6)
        if eyes_openness < 0.4:  # Yeux moins ouverts
            sadness_score += 0.3
        if not eyebrows_frowning:  # Sourcils détendus
            sadness_score += 0.1
        scores['sad'] = min(sadness_score, 1.0)
        
        # === COLÈRE (ANGRY) ===
        anger_score = 0.0
        if eyebrows_frowning:
            anger_score += 0.5
        if mouth_curvature < 0 and mouth_openness < 0.3:  # Bouche pincée
            anger_score += 0.3
        if eyes_openness > 0.4:  # Yeux assez ouverts
            anger_score += 0.2
        scores['angry'] = min(anger_score, 1.0)
        
        # === SURPRISE ===
        surprise_score = 0.0
        if eyes_wide_open:
            surprise_score += 0.6
        if mouth_openness > 0.4:
            surprise_score += 0.4
        scores['surprised'] = min(surprise_score, 1.0)
        
        # === PEUR (FEAR) ===
        fear_score = 0.0
        if eyes_wide_open:
            fear_score += 0.4
        if mouth_openness > 0.2:
            fear_score += 0.3
        if eyebrows_frowning:
            fear_score += 0.3
        scores['fear'] = min(fear_score, 1.0)
        
        # === DÉGOÛT (DISGUST) ===
        disgust_score = 0.0
        if mouth_curvature < -0.2:
            disgust_score += 0.4
        if eyebrows_frowning:
            disgust_score += 0.3
        if eyes_openness < 0.6:
            disgust_score += 0.3
        scores['disgust'] = min(disgust_score, 1.0)
        
        # === NEUTRE (NEUTRAL) ===
        # Score neutre = inverse de la somme des autres émotions
        other_emotions_sum = sum(score for emotion, score in scores.items() if emotion != 'neutral')
        scores['neutral'] = max(0.1, 1.0 - other_emotions_sum * 0.5)
        
        # Normaliser les scores
        total_score = sum(scores.values())
        if total_score > 0:
            scores = {emotion: score / total_score for emotion, score in scores.items()}
        
        return scores
    
    def get_emotion_color(self, emotion: str) -> Tuple[int, int, int]:
        """
        Retourne une couleur BGR pour une émotion donnée.
        
        Args:
            emotion (str): Nom de l'émotion.
            
        Returns:
            Tuple[int, int, int]: Couleur BGR.
        """
        colors = {
            'happy': (0, 255, 0),      # Vert
            'sad': (255, 0, 0),        # Bleu
            'angry': (0, 0, 255),      # Rouge
            'surprised': (0, 255, 255), # Jaune
            'fear': (128, 0, 128),     # Violet
            'disgust': (0, 128, 128),  # Olive
            'neutral': (128, 128, 128), # Gris
            'unknown': (64, 64, 64)    # Gris foncé
        }
        
        return colors.get(emotion, (128, 128, 128))
    
    def format_emotion_text(self, emotion_result: Dict) -> str:
        """
        Formate le texte d'affichage pour une émotion.
        
        Args:
            emotion_result (Dict): Résultat de l'analyse d'émotion.
            
        Returns:
            str: Texte formaté pour affichage.
        """
        if not emotion_result.get('analysis_success', False):
            return "❓ Analyse échouée"
        
        emotion = emotion_result.get('emotion', 'unknown')
        emoji = emotion_result.get('emoji', '❓')
        confidence = emotion_result.get('confidence', 0.0)
        
        return f"{emoji} {emotion.title()} ({confidence:.0%})"