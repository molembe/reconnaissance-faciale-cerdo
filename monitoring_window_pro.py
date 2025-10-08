#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Système de monitoring temps réel avec graphiques dynamiques.
Interface avancée pour le monitoring des performances et statistiques.

Author: Hopper Cerly
Date: 2025-10-08
"""

import customtkinter as ctk
from tkinter import messagebox
import threading
import time
import psutil
import queue
from collections import deque
from datetime import datetime, timedelta
import json
from pathlib import Path
from typing import Dict, List, Any, Optional

# Matplotlib pour les graphiques
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.dates as mdates
import numpy as np
import seaborn as sns

# Configuration matplotlib pour le thème sombre
plt.style.use('dark_background')
sns.set_palette("husl")


class RealTimeMonitor:
    """Gestionnaire de monitoring temps réel."""
    
    def __init__(self, max_data_points=100):
        self.max_data_points = max_data_points
        self.is_running = False
        self.data_queue = queue.Queue()
        
        # Buffers de données
        self.timestamps = deque(maxlen=max_data_points)
        self.cpu_data = deque(maxlen=max_data_points)
        self.memory_data = deque(maxlen=max_data_points)
        self.fps_data = deque(maxlen=max_data_points)
        self.faces_detected = deque(maxlen=max_data_points)
        self.recognition_confidence = deque(maxlen=max_data_points)
        
        # Statistiques
        self.stats = {
            'session_start': datetime.now(),
            'total_frames': 0,
            'total_faces_detected': 0,
            'total_faces_recognized': 0,
            'avg_fps': 0,
            'peak_cpu': 0,
            'peak_memory': 0,
            'uptime': 0
        }
        
    def start_monitoring(self):
        """Démarre le monitoring."""
        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Arrête le monitoring."""
        self.is_running = False
    
    def _monitor_loop(self):
        """Boucle principale de monitoring."""
        while self.is_running:
            try:
                # Collecter les données système
                now = datetime.now()
                cpu_percent = psutil.cpu_percent(interval=0.1)
                memory_percent = psutil.virtual_memory().percent
                
                # Données simulées pour FPS et reconnaissance (à remplacer par vraies données)
                fps = np.random.normal(30, 5)  # Simulé
                faces_count = np.random.randint(0, 5)  # Simulé
                confidence = np.random.uniform(0.7, 1.0) if faces_count > 0 else 0
                
                # Ajouter aux buffers
                self.timestamps.append(now)
                self.cpu_data.append(cpu_percent)
                self.memory_data.append(memory_percent)
                self.fps_data.append(max(0, fps))
                self.faces_detected.append(faces_count)
                self.recognition_confidence.append(confidence)
                
                # Mettre à jour les statistiques
                self._update_stats(cpu_percent, memory_percent, fps, faces_count)
                
                # Envoyer les données via queue
                data_point = {
                    'timestamp': now,
                    'cpu': cpu_percent,
                    'memory': memory_percent,
                    'fps': fps,
                    'faces': faces_count,
                    'confidence': confidence
                }
                
                try:
                    self.data_queue.put_nowait(data_point)
                except queue.Full:
                    # Vider la queue si elle est pleine
                    try:
                        self.data_queue.get_nowait()
                        self.data_queue.put_nowait(data_point)
                    except queue.Empty:
                        pass
                
                time.sleep(1)  # Mise à jour chaque seconde
                
            except Exception as e:
                print(f"Erreur monitoring: {e}")
                time.sleep(1)
    
    def _update_stats(self, cpu, memory, fps, faces):
        """Met à jour les statistiques globales."""
        self.stats['total_frames'] += 1
        self.stats['total_faces_detected'] += faces
        self.stats['uptime'] = (datetime.now() - self.stats['session_start']).total_seconds()
        
        if fps > 0:
            # Moyenne mobile du FPS
            current_avg = self.stats['avg_fps']
            frames = self.stats['total_frames']
            self.stats['avg_fps'] = (current_avg * (frames - 1) + fps) / frames
        
        self.stats['peak_cpu'] = max(self.stats['peak_cpu'], cpu)
        self.stats['peak_memory'] = max(self.stats['peak_memory'], memory)
    
    def get_current_data(self):
        """Récupère les données actuelles."""
        return {
            'timestamps': list(self.timestamps),
            'cpu': list(self.cpu_data),
            'memory': list(self.memory_data),
            'fps': list(self.fps_data),
            'faces': list(self.faces_detected),
            'confidence': list(self.recognition_confidence),
            'stats': self.stats.copy()
        }


class MonitoringWindowPro:
    """Fenêtre de monitoring professionnelle avec graphiques temps réel."""
    
    def __init__(self, window_manager, main_app):
        self.window_manager = window_manager
        self.main_app = main_app
        
        # Initialiser le monitor temps réel
        self.monitor = RealTimeMonitor()
        
        # Variables d'état
        self.update_interval = 1000  # ms
        self.is_monitoring_active = False
        
        # Créer la fenêtre
        config = window_manager.window_configs['monitor']
        self.window = ctk.CTkToplevel()
        self.window.title("📈 Monitoring Temps Réel - Professionnel")
        self.window.geometry("1200x900")  # Plus grande pour les graphiques
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        window_manager.register_window('monitor', self.window)
        self.setup_ui()
        
        # Démarrer le monitoring
        self.start_monitoring()
    
    def setup_ui(self):
        """Configure l'interface utilisateur complète."""
        
        # === HEADER ===
        header_frame = ctk.CTkFrame(self.window)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title = ctk.CTkLabel(
            header_frame,
            text="📈 MONITORING TEMPS RÉEL",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(side="left", padx=20, pady=15)
        
        # Contrôles
        controls_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        controls_frame.pack(side="right", padx=20, pady=15)
        
        self.start_stop_button = ctk.CTkButton(
            controls_frame,
            text="⏸️ Pause",
            width=100,
            command=self.toggle_monitoring
        )
        self.start_stop_button.pack(side="left", padx=5)
        
        ctk.CTkButton(
            controls_frame,
            text="🗑️ Reset",
            width=80,
            command=self.reset_monitoring
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            controls_frame,
            text="📊 Export",
            width=80,
            command=self.export_data
        ).pack(side="left", padx=5)
        
        # === STATISTIQUES RAPIDES ===
        stats_frame = ctk.CTkFrame(self.window)
        stats_frame.pack(fill="x", padx=10, pady=5)
        
        # Grille de statistiques
        stats_grid = ctk.CTkFrame(stats_frame)
        stats_grid.pack(fill="x", padx=20, pady=10)
        stats_grid.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)
        
        # Créer les widgets de statistiques
        self.stats_widgets = {}
        stats_items = [
            ("cpu", "💻 CPU", "0%", "#ff6b6b"),
            ("memory", "🧠 RAM", "0%", "#4ecdc4"),
            ("fps", "⚡ FPS", "0", "#45b7d1"),
            ("faces", "👥 Visages", "0", "#96ceb4"),
            ("confidence", "🎯 Confiance", "0%", "#ffeaa7"),
            ("uptime", "⏰ Uptime", "0s", "#dda0dd")
        ]
        
        for i, (key, label, default, color) in enumerate(stats_items):
            frame = ctk.CTkFrame(stats_grid)
            frame.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
            
            ctk.CTkLabel(
                frame, 
                text=label, 
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(pady=2)
            
            value_label = ctk.CTkLabel(
                frame, 
                text=default, 
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=color
            )
            value_label.pack(pady=2)
            self.stats_widgets[key] = value_label
        
        # === GRAPHIQUES ===
        charts_frame = ctk.CTkFrame(self.window)
        charts_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Créer la figure matplotlib
        self.fig = Figure(figsize=(12, 8), facecolor='#212121')
        self.fig.suptitle('Monitoring Temps Réel', fontsize=16, color='white')
        
        # Créer les sous-graphiques
        self.ax1 = self.fig.add_subplot(2, 2, 1)  # CPU/Memory
        self.ax2 = self.fig.add_subplot(2, 2, 2)  # FPS
        self.ax3 = self.fig.add_subplot(2, 2, 3)  # Faces détectés
        self.ax4 = self.fig.add_subplot(2, 2, 4)  # Confiance reconnaissance
        
        # Configuration des axes
        self._setup_axes()
        
        # Canvas pour matplotlib
        self.canvas = FigureCanvasTkAgg(self.fig, charts_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        # Toolbar matplotlib
        toolbar_frame = ctk.CTkFrame(charts_frame)
        toolbar_frame.pack(fill="x", padx=10, pady=5)
        
        self.toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.toolbar.update()
        
        # === LOGS ET ÉVÉNEMENTS ===
        logs_frame = ctk.CTkFrame(self.window, height=150)
        logs_frame.pack(fill="x", padx=10, pady=10)
        logs_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            logs_frame,
            text="📜 ÉVÉNEMENTS ET ALERTES",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)
        
        self.logs_display = ctk.CTkTextbox(logs_frame, height=100)
        self.logs_display.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Ajouter message initial
        self.add_log("✅ Système de monitoring initialisé")
        self.add_log("🚀 Collecte des données démarrée")
    
    def _setup_axes(self):
        """Configure les axes des graphiques."""
        
        # Thème sombre pour tous les axes
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.set_facecolor('#2b2b2b')
            ax.tick_params(colors='white')
            ax.spines['bottom'].set_color('white')
            ax.spines['top'].set_color('white')
            ax.spines['right'].set_color('white')
            ax.spines['left'].set_color('white')
        
        # CPU/Memory (éviter les émojis dans matplotlib pour éviter les warnings)
        self.ax1.set_title('CPU & RAM Usage (%)', color='white', fontsize=12)
        self.ax1.set_ylabel('Pourcentage (%)', color='white')
        self.ax1.set_ylim(0, 100)
        self.ax1.grid(True, alpha=0.3)
        
        # FPS
        self.ax2.set_title('Frames Par Seconde', color='white', fontsize=12)
        self.ax2.set_ylabel('FPS', color='white')
        self.ax2.set_ylim(0, 60)
        self.ax2.grid(True, alpha=0.3)
        
        # Faces détectés
        self.ax3.set_title('Visages Détectés', color='white', fontsize=12)
        self.ax3.set_ylabel('Nombre', color='white')
        self.ax3.set_ylim(0, 10)
        self.ax3.grid(True, alpha=0.3)
        
        # Confiance reconnaissance
        self.ax4.set_title('Confiance Reconnaissance (%)', color='white', fontsize=12)
        self.ax4.set_ylabel('Confiance (%)', color='white')
        self.ax4.set_ylim(0, 100)
        self.ax4.grid(True, alpha=0.3)
        
        # Format des dates pour l'axe X
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
            ax.xaxis.set_major_locator(mdates.SecondLocator(interval=30))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
    
    def start_monitoring(self):
        """Démarre le monitoring temps réel."""
        self.monitor.start_monitoring()
        self.is_monitoring_active = True
        self._schedule_update()
        self.add_log("🟢 Monitoring démarré")
    
    def stop_monitoring(self):
        """Arrête le monitoring."""
        self.monitor.stop_monitoring()
        self.is_monitoring_active = False
        self.add_log("🔴 Monitoring arrêté")
    
    def toggle_monitoring(self):
        """Basculer entre pause/play du monitoring."""
        if self.is_monitoring_active:
            self.stop_monitoring()
            self.start_stop_button.configure(text="▶️ Reprendre")
        else:
            self.start_monitoring()
            self.start_stop_button.configure(text="⏸️ Pause")
    
    def reset_monitoring(self):
        """Remet à zéro toutes les données."""
        if messagebox.askyesno(
            "Reset Monitoring",
            "🗑️ Effacer toutes les données de monitoring?\n\nCette action est irréversible."
        ):
            # Arrêter le monitoring
            was_active = self.is_monitoring_active
            if was_active:
                self.stop_monitoring()
            
            # Réinitialiser les données
            self.monitor = RealTimeMonitor()
            
            # Redémarrer si nécessaire
            if was_active:
                self.start_monitoring()
                self.start_stop_button.configure(text="⏸️ Pause")
            
            # Effacer les graphiques
            self._clear_charts()
            
            self.add_log("🔄 Données de monitoring réinitialisées")
    
    def _schedule_update(self):
        """Programme la prochaine mise à jour."""
        if self.is_monitoring_active:
            self.update_displays()
            self.window.after(self.update_interval, self._schedule_update)
    
    def update_displays(self):
        """Met à jour tous les affichages."""
        try:
            # Récupérer les nouvelles données
            data = self.monitor.get_current_data()
            
            if not data['timestamps']:
                return
            
            # Mettre à jour les statistiques rapides
            self._update_stats_widgets(data)
            
            # Mettre à jour les graphiques
            self._update_charts(data)
            
            # Vérifier les alertes
            self._check_alerts(data)
            
        except Exception as e:
            self.add_log(f"⚠️ Erreur mise à jour: {e}")
    
    def _update_stats_widgets(self, data):
        """Met à jour les widgets de statistiques rapides."""
        stats = data['stats']
        
        # CPU et RAM actuels
        if data['cpu']:
            current_cpu = data['cpu'][-1]
            self.stats_widgets['cpu'].configure(text=f"{current_cpu:.1f}%")
        
        if data['memory']:
            current_memory = data['memory'][-1]
            self.stats_widgets['memory'].configure(text=f"{current_memory:.1f}%")
        
        # FPS moyen
        if data['fps']:
            avg_fps = stats['avg_fps']
            self.stats_widgets['fps'].configure(text=f"{avg_fps:.1f}")
        
        # Visages détectés (total)
        total_faces = stats['total_faces_detected']
        self.stats_widgets['faces'].configure(text=str(total_faces))
        
        # Confiance moyenne
        if data['confidence']:
            confidence_values = [c for c in data['confidence'] if c > 0]
            if confidence_values:
                avg_confidence = np.mean(confidence_values) * 100
                self.stats_widgets['confidence'].configure(text=f"{avg_confidence:.1f}%")
        
        # Uptime
        uptime_seconds = stats['uptime']
        uptime_str = self._format_uptime(uptime_seconds)
        self.stats_widgets['uptime'].configure(text=uptime_str)
    
    def _update_charts(self, data):
        """Met à jour les graphiques."""
        if not data['timestamps']:
            return
        
        timestamps = data['timestamps']
        
        # Graphique CPU/Memory
        self.ax1.clear()
        self._setup_single_axis(self.ax1, 'CPU & RAM Usage (%)', 'Pourcentage (%)', (0, 100))
        
        if data['cpu']:
            self.ax1.plot(timestamps, data['cpu'], 'r-', label='CPU', linewidth=2, alpha=0.8)
        if data['memory']:
            self.ax1.plot(timestamps, data['memory'], 'b-', label='RAM', linewidth=2, alpha=0.8)
        self.ax1.legend()
        
        # Graphique FPS
        self.ax2.clear()
        self._setup_single_axis(self.ax2, 'Frames Par Seconde', 'FPS', (0, 60))
        
        if data['fps']:
            self.ax2.plot(timestamps, data['fps'], 'g-', linewidth=2, alpha=0.8)
            self.ax2.fill_between(timestamps, data['fps'], alpha=0.3, color='green')
        
        # Graphique Faces (utiliser des points plutôt que des barres)
        self.ax3.clear()
        self._setup_single_axis(self.ax3, 'Visages Detectives', 'Nombre', (0, 10))
        
        if data['faces']:
            self.ax3.plot(timestamps, data['faces'], 'o-', color='orange', linewidth=2, alpha=0.8, markersize=4)
        
        # Graphique Confiance
        self.ax4.clear()
        self._setup_single_axis(self.ax4, 'Confiance Reconnaissance', 'Confiance (%)', (0, 100))
        
        if data['confidence']:
            confidence_percent = [c * 100 for c in data['confidence']]
            self.ax4.plot(timestamps, confidence_percent, 'purple', linewidth=2, alpha=0.8)
            self.ax4.fill_between(timestamps, confidence_percent, alpha=0.3, color='purple')
        
        # Ajuster les layouts et redessiner
        self.fig.tight_layout()
        self.canvas.draw()
    
    def _setup_single_axis(self, ax, title, ylabel, ylim):
        """Configure un seul axe."""
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white')
        ax.spines['right'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.set_title(title, color='white', fontsize=12)
        ax.set_ylabel(ylabel, color='white')
        ax.set_ylim(ylim)
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    
    def _clear_charts(self):
        """Efface tous les graphiques."""
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        self._setup_axes()
        self.fig.tight_layout()
        self.canvas.draw()
    
    def _check_alerts(self, data):
        """Vérifie et déclenche les alertes si nécessaire."""
        if not data['cpu'] or not data['memory']:
            return
        
        current_cpu = data['cpu'][-1]
        current_memory = data['memory'][-1]
        
        # Alerte CPU élevé
        if current_cpu > 90:
            self.add_log(f"🚨 ALERTE: CPU élevé ({current_cpu:.1f}%)")
        
        # Alerte RAM élevée
        if current_memory > 90:
            self.add_log(f"🚨 ALERTE: RAM élevée ({current_memory:.1f}%)")
        
        # Alerte FPS faible
        if data['fps'] and data['fps'][-1] < 10:
            self.add_log(f"⚠️ ALERTE: FPS faible ({data['fps'][-1]:.1f})")
    
    def _format_uptime(self, seconds):
        """Formate l'uptime en format lisible."""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds // 60)}m {int(seconds % 60)}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
    
    def add_log(self, message):
        """Ajoute un message aux logs."""
        try:
            timestamp = datetime.now().strftime("%H:%M:%S")
            log_message = f"[{timestamp}] {message}\n"
            
            self.logs_display.insert("end", log_message)
            self.logs_display.see("end")  # Scroll vers le bas
        except:
            pass  # Ignore si l'interface n'est pas prête
    
    def export_data(self):
        """Exporte les données de monitoring."""
        try:
            data = self.monitor.get_current_data()
            
            # Créer le fichier d'export
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"monitoring_export_{timestamp}.json"
            
            # Préparer les données pour l'export
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'session_stats': data['stats'],
                'data_points': []
            }
            
            # Convertir les données temporelles
            for i, ts in enumerate(data['timestamps']):
                if i < len(data['cpu']):
                    export_data['data_points'].append({
                        'timestamp': ts.isoformat(),
                        'cpu': data['cpu'][i],
                        'memory': data['memory'][i],
                        'fps': data['fps'][i] if i < len(data['fps']) else 0,
                        'faces': data['faces'][i] if i < len(data['faces']) else 0,
                        'confidence': data['confidence'][i] if i < len(data['confidence']) else 0
                    })
            
            # Sauvegarder
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.add_log(f"📊 Données exportées: {filename}")
            messagebox.showinfo(
                "Export Réussi",
                f"📊 Données de monitoring exportées!\n\n"
                f"📄 Fichier: {filename}\n"
                f"📈 Points de données: {len(export_data['data_points'])}\n"
                f"⏰ Session: {self._format_uptime(data['stats']['uptime'])}"
            )
            
        except Exception as e:
            self.add_log(f"❌ Erreur export: {e}")
            messagebox.showerror("Erreur Export", f"❌ Erreur lors de l'export:\n{e}")
    
    def update_with_app_data(self, app_data):
        """Met à jour avec les vraies données de l'application."""
        """
        Cette méthode peut être appelée par l'application principale
        pour fournir les vraies données de FPS, détections, etc.
        
        app_data format:
        {
            'fps': float,
            'faces_detected': int,
            'recognition_confidence': float,
            'faces_recognized': int
        }
        """
        # TODO: Intégrer avec les vraies données de l'app
        pass
    
    def on_closing(self):
        """Gestionnaire de fermeture."""
        self.stop_monitoring()
        self.window_manager.windows.pop('monitor', None)
        self.window.destroy()


# Test standalone
if __name__ == "__main__":
    # Test de la fenêtre
    import sys
    sys.path.append(".")
    
    class DummyWindowManager:
        def __init__(self):
            self.windows = {}
            self.window_configs = {
                'monitor': {'title': 'Test Monitoring Pro', 'size': (1200, 900)}
            }
        
        def register_window(self, window_id, window_instance):
            self.windows[window_id] = window_instance
            print(f"✅ Fenêtre '{window_id}' enregistrée")
    
    class DummyMainApp:
        def __init__(self):
            self.current_fps = 30.0
            self.faces_detected_count = 0
    
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.withdraw()  # Masquer la fenêtre principale
    
    print("🚀 TEST DU SYSTÈME DE MONITORING TEMPS RÉEL")
    print("="*50)
    print("📊 Lancement de l'interface de monitoring...")
    
    wm = DummyWindowManager()
    app = DummyMainApp()
    
    monitoring_window = MonitoringWindowPro(wm, app)
    
    print("✅ Fenêtre de monitoring créée avec succès!")
    print("\n🎯 FONCTIONNALITÉS TESTABLES:")
    print("  • 📈 4 graphiques temps réel (CPU, RAM, FPS, Détections)")
    print("  • 📊 6 statistiques rapides en temps réel")
    print("  • ⏸️ Contrôles: Pause/Reprendre, Reset, Export")
    print("  • 🚨 Système d'alertes automatique")
    print("  • 📜 Logs d'événements en temps réel")
    print("  • 🔧 Toolbar matplotlib intégrée")
    print("\n🔄 Le monitoring démarre automatiquement...")
    print("❌ Fermez la fenêtre quand vous avez terminé")
    
    root.mainloop()