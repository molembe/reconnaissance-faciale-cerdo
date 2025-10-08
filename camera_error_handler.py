"""
Gestionnaire d'erreurs caméra amélioré
=====================================

Gestion intelligente des erreurs de capture vidéo avec solutions automatiques
"""

import cv2
import numpy as np
from datetime import datetime
import threading
import time
import platform
from typing import Optional, Tuple, Dict, Any

class CameraErrorHandler:
    """Gestionnaire intelligent des erreurs de caméra"""
    
    # Codes d'erreur communs
    ERROR_CODES = {
        -1072873821: "Erreur MSMF - Caméra occupée ou déconnectée",
        -2147483638: "Erreur MSMF - Échec de lecture du frame",
        -1: "Caméra non trouvée ou inaccessible",
        0: "Succès",
        1: "Avertissement mineur"
    }
    
    def __init__(self):
        self.last_error_time = None
        self.error_count = 0
        self.recovery_attempts = 0
        self.max_recovery_attempts = 3
        self.camera_index = 0
        self.backup_cameras = [0, 1, 2]  # Indices des caméras à tester
        
        # Configuration optimisée pour Windows
        self.camera_properties = self._get_optimized_properties()
        
        print("🎥 Gestionnaire d'erreurs caméra initialisé")
    
    def _get_optimized_properties(self) -> Dict[int, Any]:
        """Propriétés optimisées selon la plateforme"""
        if platform.system() == "Windows":
            return {
                cv2.CAP_PROP_BUFFERSIZE: 1,
                cv2.CAP_PROP_FPS: 30,
                cv2.CAP_PROP_FRAME_WIDTH: 640,
                cv2.CAP_PROP_FRAME_HEIGHT: 480,
                cv2.CAP_PROP_FOURCC: cv2.VideoWriter_fourcc(*'MJPG'),
                # Propriétés spécifiques Windows/MSMF
                cv2.CAP_PROP_EXPOSURE: -6,  # Auto-exposition
            }
        else:
            return {
                cv2.CAP_PROP_BUFFERSIZE: 1,
                cv2.CAP_PROP_FPS: 30,
                cv2.CAP_PROP_FRAME_WIDTH: 640,
                cv2.CAP_PROP_FRAME_HEIGHT: 480,
            }
    
    def create_safe_capture(self, camera_index: int = 0, backend: str = "auto") -> Optional[cv2.VideoCapture]:
        """Crée une capture caméra de manière sécurisée"""
        print(f"🎥 Tentative de connexion caméra {camera_index}")
        
        # Choisir le backend approprié
        if backend == "auto":
            if platform.system() == "Windows":
                backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
            else:
                backends = [cv2.CAP_V4L2, cv2.CAP_ANY]
        else:
            backends = [cv2.CAP_ANY]
        
        for backend_id in backends:
            try:
                print(f"🔧 Test backend: {self._get_backend_name(backend_id)}")
                
                cap = cv2.VideoCapture(camera_index, backend_id)
                
                if cap.isOpened():
                    # Appliquer les propriétés optimisées
                    self._apply_camera_properties(cap)
                    
                    # Test de lecture d'un frame
                    ret, frame = cap.read()
                    if ret and frame is not None and frame.size > 0:
                        print(f"✅ Caméra {camera_index} connectée avec {self._get_backend_name(backend_id)}")
                        return cap
                    else:
                        print(f"⚠️ Caméra ouverte mais pas de frame valide")
                        cap.release()
                else:
                    print(f"❌ Impossible d'ouvrir la caméra avec {self._get_backend_name(backend_id)}")
                    cap.release()
                    
            except Exception as e:
                print(f"❌ Erreur backend {self._get_backend_name(backend_id)}: {e}")
                continue
        
        return None
    
    def _get_backend_name(self, backend_id: int) -> str:
        """Retourne le nom du backend"""
        backend_names = {
            cv2.CAP_ANY: "AUTO",
            cv2.CAP_DSHOW: "DirectShow",
            cv2.CAP_MSMF: "Media Foundation",
            cv2.CAP_V4L2: "Video4Linux2"
        }
        return backend_names.get(backend_id, f"Backend_{backend_id}")
    
    def _apply_camera_properties(self, cap: cv2.VideoCapture) -> None:
        """Applique les propriétés optimisées à la caméra"""
        for prop, value in self.camera_properties.items():
            try:
                cap.set(prop, value)
            except Exception:
                pass  # Ignorer si la propriété n'est pas supportée
    
    def safe_read(self, cap: cv2.VideoCapture) -> Tuple[bool, Optional[np.ndarray], str]:
        """Lecture sécurisée d'un frame avec gestion d'erreurs"""
        if not cap or not cap.isOpened():
            return False, None, "Caméra fermée"
        
        try:
            ret, frame = cap.read()
            
            if not ret:
                error_msg = "Échec de lecture du frame"
                self._handle_read_error()
                return False, None, error_msg
            
            if frame is None or frame.size == 0:
                error_msg = "Frame vide reçu"
                self._handle_read_error()
                return False, None, error_msg
            
            # Reset du compteur d'erreurs en cas de succès
            self.error_count = 0
            return True, frame, "Succès"
            
        except Exception as e:
            error_msg = f"Exception lors de la lecture: {e}"
            self._handle_read_error()
            return False, None, error_msg
    
    def _handle_read_error(self) -> None:
        """Gère les erreurs de lecture"""
        self.error_count += 1
        self.last_error_time = datetime.now()
        
        if self.error_count > 5:  # Trop d'erreurs consécutives
            print(f"⚠️ {self.error_count} erreurs consécutives détectées")
    
    def recover_camera(self, cap: cv2.VideoCapture) -> Optional[cv2.VideoCapture]:
        """Tentative de récupération de la caméra"""
        if self.recovery_attempts >= self.max_recovery_attempts:
            print(f"❌ Nombre maximum de tentatives de récupération atteint ({self.max_recovery_attempts})")
            return None
        
        self.recovery_attempts += 1
        print(f"🔄 Tentative de récupération {self.recovery_attempts}/{self.max_recovery_attempts}")
        
        # Fermer la caméra actuelle
        if cap:
            cap.release()
            time.sleep(0.5)  # Attendre la libération
        
        # Essayer les différentes caméras disponibles
        for camera_idx in self.backup_cameras:
            print(f"🎥 Test caméra index {camera_idx}")
            new_cap = self.create_safe_capture(camera_idx)
            if new_cap:
                self.camera_index = camera_idx
                self.recovery_attempts = 0  # Reset après succès
                print(f"✅ Caméra récupérée sur index {camera_idx}")
                return new_cap
        
        print("❌ Échec de récupération de la caméra")
        return None
    
    def get_camera_info(self, cap: cv2.VideoCapture) -> Dict[str, Any]:
        """Récupère les informations de la caméra"""
        if not cap or not cap.isOpened():
            return {"status": "Caméra fermée"}
        
        try:
            info = {
                "status": "Ouverte",
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "fps": cap.get(cv2.CAP_PROP_FPS),
                "backend": cap.get(cv2.CAP_PROP_BACKEND),
                "buffer_size": cap.get(cv2.CAP_PROP_BUFFERSIZE),
                "fourcc": cap.get(cv2.CAP_PROP_FOURCC)
            }
            return info
        except Exception as e:
            return {"status": f"Erreur info: {e}"}
    
    def detect_available_cameras(self, max_cameras: int = 5) -> list:
        """Détecte les caméras disponibles sur le système"""
        print("🔍 Détection des caméras disponibles...")
        available_cameras = []
        
        for i in range(max_cameras):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    available_cameras.append({
                        "index": i,
                        "status": "Disponible",
                        "resolution": f"{int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))}x{int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}"
                    })
                    print(f"✅ Caméra {i}: Disponible")
                else:
                    print(f"⚠️ Caméra {i}: Ouverte mais pas de frame")
                cap.release()
            else:
                print(f"❌ Caméra {i}: Non disponible")
        
        print(f"📊 {len(available_cameras)} caméra(s) détectée(s)")
        return available_cameras
    
    def create_error_report(self) -> Dict[str, Any]:
        """Génère un rapport d'erreurs"""
        return {
            "timestamp": datetime.now().isoformat(),
            "error_count": self.error_count,
            "recovery_attempts": self.recovery_attempts,
            "last_error": self.last_error_time.isoformat() if self.last_error_time else None,
            "current_camera_index": self.camera_index,
            "platform": platform.system(),
            "opencv_version": cv2.__version__
        }

class SmartCameraManager:
    """Gestionnaire intelligent de caméra avec auto-récupération"""
    
    def __init__(self):
        self.error_handler = CameraErrorHandler()
        self.cap = None
        self.is_active = False
        self.monitoring_thread = None
        self.frame_callback = None
        
        # Statistiques
        self.frames_captured = 0
        self.errors_count = 0
        self.start_time = datetime.now()
    
    def start_camera(self, camera_index: int = 0) -> bool:
        """Démarre la caméra de manière intelligente"""
        print("🎬 Démarrage de la caméra intelligente...")
        
        self.cap = self.error_handler.create_safe_capture(camera_index)
        if not self.cap:
            print("❌ Impossible de démarrer la caméra")
            return False
        
        self.is_active = True
        self.start_time = datetime.now()
        
        # Démarrer le thread de monitoring
        self.monitoring_thread = threading.Thread(target=self._monitor_camera, daemon=True)
        self.monitoring_thread.start()
        
        print("✅ Caméra démarrée avec succès")
        return True
    
    def _monitor_camera(self):
        """Thread de monitoring de la caméra"""
        consecutive_errors = 0
        max_consecutive_errors = 10
        
        while self.is_active:
            if not self.cap:
                time.sleep(0.1)
                continue
            
            ret, frame, error_msg = self.error_handler.safe_read(self.cap)
            
            if ret and frame is not None:
                self.frames_captured += 1
                consecutive_errors = 0
                
                # Callback si défini
                if self.frame_callback:
                    try:
                        self.frame_callback(frame)
                    except Exception as e:
                        print(f"⚠️ Erreur callback: {e}")
            
            else:
                consecutive_errors += 1
                self.errors_count += 1
                print(f"⚠️ Erreur caméra: {error_msg}")
                
                # Tentative de récupération après plusieurs erreurs
                if consecutive_errors >= max_consecutive_errors:
                    print("🔄 Tentative de récupération automatique...")
                    new_cap = self.error_handler.recover_camera(self.cap)
                    
                    if new_cap:
                        self.cap = new_cap
                        consecutive_errors = 0
                        print("✅ Caméra récupérée automatiquement")
                    else:
                        print("❌ Échec de récupération, arrêt du monitoring")
                        self.is_active = False
                        break
            
            time.sleep(0.033)  # ~30 FPS
    
    def get_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Récupère un frame de manière sécurisée"""
        if not self.cap:
            return False, None
        
        ret, frame, _ = self.error_handler.safe_read(self.cap)
        return ret, frame
    
    def set_frame_callback(self, callback):
        """Définit une fonction de callback pour les frames"""
        self.frame_callback = callback
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retourne les statistiques de la caméra"""
        uptime = (datetime.now() - self.start_time).total_seconds()
        fps = self.frames_captured / uptime if uptime > 0 else 0
        
        return {
            "frames_captured": self.frames_captured,
            "errors_count": self.errors_count,
            "uptime_seconds": uptime,
            "fps": fps,
            "camera_info": self.error_handler.get_camera_info(self.cap),
            "error_report": self.error_handler.create_error_report()
        }
    
    def stop_camera(self):
        """Arrête la caméra proprement"""
        print("⏹️ Arrêt de la caméra...")
        
        self.is_active = False
        
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=2.0)
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        print("✅ Caméra arrêtée proprement")

# Instance globale
camera_error_handler = CameraErrorHandler()

if __name__ == "__main__":
    # Test du gestionnaire d'erreurs
    print("🧪 Test du gestionnaire d'erreurs caméra")
    
    # Détecter les caméras
    available_cameras = camera_error_handler.detect_available_cameras()
    
    # Tester le manager intelligent
    manager = SmartCameraManager()
    
    if manager.start_camera():
        print("✅ Test réussi - Caméra démarrée")
        
        # Test de quelques frames
        for i in range(10):
            ret, frame = manager.get_frame()
            if ret:
                print(f"📹 Frame {i+1}: {frame.shape}")
            else:
                print(f"❌ Échec frame {i+1}")
            time.sleep(0.1)
        
        # Statistiques
        stats = manager.get_statistics()
        print(f"📊 Statistiques: {stats}")
        
        manager.stop_camera()
    else:
        print("❌ Test échoué - Impossible de démarrer la caméra")