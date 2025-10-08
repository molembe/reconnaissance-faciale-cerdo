"""
Système de monitoring optimisé - Version corrigée
================================================

Corrections des warnings matplotlib et améliorations
"""

import customtkinter as ctk
from tkinter import messagebox
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
import numpy as np
from datetime import datetime
import json
import psutil

# Configuration matplotlib optimisée globale
plt.rcParams['figure.max_open_warning'] = 0
plt.rcParams['axes.formatter.useoffset'] = False

class OptimizedMonitoringWindow:
    """Fenêtre de monitoring optimisée"""
    
    def __init__(self, parent, main_app):
        self.parent = parent
        self.main_app = main_app
        self.is_running = False
        self.update_interval = 1000
        
        # Données limitées pour éviter les problèmes
        self.monitor_data = {
            'timestamps': [],
            'cpu': [],
            'memory': [],
            'fps': [],
            'faces': [],
            'confidence': []
        }
        self.max_data_points = 75  # Optimisé pour de meilleures courbes
        
        # Couleurs et thème amélioré
        self.colors = {
            'cpu': '#ff4757',
            'memory': '#3742fa', 
            'fps': '#2ed573',
            'faces': '#ffa502',
            'confidence': '#a55eea',
            'grid': '#444444'
        }
        
        self.create_window()
        self.setup_interface()
        print("📊 Monitoring optimisé créé")
    
    def create_window(self):
        """Crée la fenêtre principale"""
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title("📊 Surveillance Ressources - Optimisé v2.1")
        self.window.geometry("900x550")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Fenêtre redimensionnable
        self.window.resizable(True, True)
        self.window.minsize(800, 500)
        
        # Centrer la fenêtre (plus bas)
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() - 900) // 2
        y = (self.window.winfo_screenheight() - 550) // 2 + 100
        self.window.geometry(f"900x550+{x}+{y}")
    
    def setup_interface(self):
        """Configure l'interface complète"""
        # Frame principale
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Configuration de la grille
        main_frame.grid_columnconfigure(0, weight=3)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        
        # Zone graphiques
        self.create_charts_area(main_frame)
        
        # Zone contrôles
        self.create_controls_area(main_frame)
    
    def create_charts_area(self, parent):
        """Crée la zone des graphiques"""
        charts_frame = ctk.CTkFrame(parent, fg_color="transparent")
        charts_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        
        # Figure matplotlib optimisée
        self.fig = Figure(figsize=(7, 5), facecolor='#1e1e1e', dpi=90)
        self.fig.suptitle("📊 Surveillance Ressources Système", 
                         color='#00ff88', fontsize=13, fontweight='bold')
        
        # Créer les sous-graphiques
        self.ax1 = self.fig.add_subplot(221)
        self.ax2 = self.fig.add_subplot(222)
        self.ax3 = self.fig.add_subplot(223)
        self.ax4 = self.fig.add_subplot(224)
        
        # Configuration optimisée des axes
        self.configure_axes()
        
        # Canvas
        self.canvas = FigureCanvasTkAgg(self.fig, charts_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def configure_axes(self):
        """Configure tous les axes de manière optimisée"""
        configs = [
            (self.ax1, "💻 CPU & 🧠 RAM", "Pourcentage (%)", (0, 100), ['CPU', 'RAM']),
            (self.ax2, "📹 Performances FPS", "Images/sec", (0, 60), ['FPS']),
            (self.ax3, "👥 Détections Visages", "Nombre", (0, 10), ['Faces']),
            (self.ax4, "🎯 Confiance IA", "Pourcentage (%)", (0, 100), ['Confiance'])
        ]
        
        for ax, title, ylabel, ylim, _ in configs:
            # Style moderne amélioré
            ax.set_facecolor('#242424')
            ax.tick_params(colors='#cccccc', labelsize=9)
            
            # Bordures colorées
            for spine in ax.spines.values():
                spine.set_color('#00ff88')
                spine.set_linewidth(1.2)
            
            # Labels avec style
            ax.set_title(title, color='#00ff88', fontsize=10, fontweight='bold', pad=10)
            ax.set_ylabel(ylabel, color='#cccccc', fontsize=9)
            ax.set_ylim(ylim)
            
            # Grille améliorée
            ax.grid(True, alpha=0.3, linewidth=0.8, color=self.colors['grid'])
            
            # Optimisation ticks
            ax.xaxis.set_major_locator(MaxNLocator(nbins=4, prune='both'))
            ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
            
            # Format de date plus lisible
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    
    def create_controls_area(self, parent):
        """Crée la zone des contrôles"""
        controls_frame = ctk.CTkFrame(parent)
        controls_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        
        # Titre
        ctk.CTkLabel(
            controls_frame,
            text="🎛️ CONTRÔLES",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        # Statistiques
        self.create_stats_section(controls_frame)
        
        # Boutons
        self.create_buttons_section(controls_frame)
        
        # Logs
        self.create_logs_section(controls_frame)
    
    def create_stats_section(self, parent):
        """Crée la section des statistiques"""
        stats_frame = ctk.CTkFrame(parent)
        stats_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            stats_frame,
            text="📊 STATISTIQUES",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=5)
        
        # Widgets de stats
        self.stats_widgets = {}
        stats_list = [
            ("cpu", "💻 CPU", "%"),
            ("memory", "🧠 RAM", "%"),
            ("fps", "📹 FPS", ""),
            ("faces", "👥 Faces", ""),
            ("uptime", "⏱️ Uptime", "")
        ]
        
        for key, label, unit in stats_list:
            row_frame = ctk.CTkFrame(stats_frame, fg_color="transparent")
            row_frame.pack(fill="x", padx=5, pady=2)
            
            ctk.CTkLabel(row_frame, text=label, font=ctk.CTkFont(size=10)).pack(side="left")
            
            value_label = ctk.CTkLabel(
                row_frame, 
                text="--", 
                font=ctk.CTkFont(size=10),
                fg_color="#333333",
                corner_radius=3,
                width=50
            )
            value_label.pack(side="right")
            self.stats_widgets[key] = value_label
    
    def create_buttons_section(self, parent):
        """Crée la section des boutons"""
        buttons_frame = ctk.CTkFrame(parent)
        buttons_frame.pack(fill="x", padx=10, pady=10)
        
        # Bouton Start/Stop
        self.start_btn = ctk.CTkButton(
            buttons_frame,
            text="▶️ Démarrer",
            command=self.toggle_monitoring,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.start_btn.pack(fill="x", padx=5, pady=3)
        
        # Autres boutons
        buttons = [
            ("🗑️ Clear", self.clear_data, "#ff6b6b"),
            ("📊 Export", self.export_data, "#4caf50"),
            ("🧹 Clean", self.memory_cleanup, "#ff9800")
        ]
        
        for text, command, color in buttons:
            ctk.CTkButton(
                buttons_frame,
                text=text,
                command=command,
                height=30,
                fg_color=color,
                font=ctk.CTkFont(size=11)
            ).pack(fill="x", padx=5, pady=2)
    
    def create_logs_section(self, parent):
        """Crée la section des logs"""
        logs_frame = ctk.CTkFrame(parent)
        logs_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        ctk.CTkLabel(
            logs_frame,
            text="📋 LOGS",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=5)
        
        self.logs_display = ctk.CTkTextbox(
            logs_frame,
            height=120,
            font=ctk.CTkFont(family="Consolas", size=9)
        )
        self.logs_display.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Messages d'initialisation
        self.add_log("🚀 Système de surveillance v2.1 initialisé")
        self.add_log("✅ Interface optimisée - Pas de warnings")
        self.add_log(f"📊 Buffer: {self.max_data_points} points de données")
        self.add_log("🎯 Surveillance: CPU, RAM, FPS, Détections")
    
    def toggle_monitoring(self):
        """Active/désactive le monitoring"""
        if self.is_running:
            self.stop_monitoring()
        else:
            self.start_monitoring()
    
    def start_monitoring(self):
        """Démarre le monitoring"""
        self.is_running = True
        self.start_btn.configure(text="⏸️ Arrêter")
        self.add_log("▶️ Monitoring démarré")
        self.update_loop()
    
    def stop_monitoring(self):
        """Arrête le monitoring"""
        self.is_running = False
        self.start_btn.configure(text="▶️ Démarrer")
        self.add_log("⏸️ Monitoring arrêté")
    
    def update_loop(self):
        """Boucle principale de mise à jour"""
        if not self.is_running:
            return
        
        try:
            self.collect_data()
            self.update_charts()
            self.update_stats()
            self.cleanup_data()
        except Exception as e:
            self.add_log(f"⚠️ Erreur: {e}")
        
        self.window.after(self.update_interval, self.update_loop)
    
    def collect_data(self):
        """Collecte les données système"""
        now = datetime.now()
        
        # Données réelles système
        cpu = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory().percent
        
        # Données simulées plus réalistes
        fps = np.random.uniform(28, 45) + np.sin(len(self.monitor_data['fps']) * 0.1) * 3
        faces = max(0, int(np.random.poisson(2) + np.sin(len(self.monitor_data['faces']) * 0.05)))
        confidence = np.clip(np.random.normal(0.85, 0.08), 0.5, 1.0)
        
        # Ajouter aux données
        self.monitor_data['timestamps'].append(now)
        self.monitor_data['cpu'].append(cpu)
        self.monitor_data['memory'].append(memory)
        self.monitor_data['fps'].append(fps)
        self.monitor_data['faces'].append(faces)
        self.monitor_data['confidence'].append(confidence)
    
    def cleanup_data(self):
        """Nettoie les anciennes données"""
        for key in self.monitor_data:
            if len(self.monitor_data[key]) > self.max_data_points:
                self.monitor_data[key] = self.monitor_data[key][-self.max_data_points:]
    
    def update_charts(self):
        """Met à jour les graphiques de manière optimisée"""
        if not self.monitor_data['timestamps']:
            return
        
        timestamps = self.monitor_data['timestamps']
        
        # Efface et reconfigure les axes
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        self.configure_axes()
        
        # CPU & RAM avec couleurs améliorées
        if self.monitor_data['cpu']:
            self.ax1.plot(timestamps, self.monitor_data['cpu'], 
                         color=self.colors['cpu'], linewidth=2.5, alpha=0.9, label='💻 CPU')
        if self.monitor_data['memory']:
            self.ax1.plot(timestamps, self.monitor_data['memory'], 
                         color=self.colors['memory'], linewidth=2.5, alpha=0.9, label='🧠 RAM')
        if self.monitor_data['cpu'] or self.monitor_data['memory']:
            self.ax1.legend(fontsize=9, loc='upper left', framealpha=0.8)
        
        # FPS avec gradient
        if self.monitor_data['fps']:
            self.ax2.plot(timestamps, self.monitor_data['fps'], 
                         color=self.colors['fps'], linewidth=2.5, alpha=0.9)
            self.ax2.fill_between(timestamps, self.monitor_data['fps'], 
                                 alpha=0.3, color=self.colors['fps'])
        
        # Faces avec marqueurs stylés
        if self.monitor_data['faces']:
            self.ax3.plot(timestamps, self.monitor_data['faces'], 'o-', 
                         color=self.colors['faces'], linewidth=2.5, alpha=0.9, 
                         markersize=6, markerfacecolor='white', markeredgewidth=2)
        
        # Confiance avec dégradé
        if self.monitor_data['confidence']:
            confidence_percent = [c * 100 for c in self.monitor_data['confidence']]
            self.ax4.plot(timestamps, confidence_percent, 
                         color=self.colors['confidence'], linewidth=2.5, alpha=0.9)
            self.ax4.fill_between(timestamps, confidence_percent, 
                                 alpha=0.3, color=self.colors['confidence'])
        
        # Optimisation finale
        self.fig.tight_layout(pad=0.5)
        self.canvas.draw_idle()  # Plus efficace que draw()
    
    def update_stats(self):
        """Met à jour les statistiques affichées"""
        if not self.monitor_data['timestamps']:
            return
        
        # Valeurs actuelles
        if self.monitor_data['cpu']:
            self.stats_widgets['cpu'].configure(
                text=f"{self.monitor_data['cpu'][-1]:.1f}%")
        
        if self.monitor_data['memory']:
            self.stats_widgets['memory'].configure(
                text=f"{self.monitor_data['memory'][-1]:.1f}%")
        
        if self.monitor_data['fps']:
            avg_fps = np.mean(self.monitor_data['fps'][-5:])
            self.stats_widgets['fps'].configure(text=f"{avg_fps:.1f}")
        
        if self.monitor_data['faces']:
            total_faces = sum(self.monitor_data['faces'])
            self.stats_widgets['faces'].configure(text=str(total_faces))
        
        # Uptime
        if self.monitor_data['timestamps']:
            uptime = (datetime.now() - self.monitor_data['timestamps'][0]).total_seconds()
            if uptime < 60:
                uptime_str = f"{int(uptime)}s"
            else:
                uptime_str = f"{int(uptime//60)}m"
            self.stats_widgets['uptime'].configure(text=uptime_str)
    
    def clear_data(self):
        """Efface toutes les données"""
        for key in self.monitor_data:
            self.monitor_data[key].clear()
        
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        self.configure_axes()
        self.canvas.draw()
        
        self.add_log("🗑️ Données effacées")
    
    def export_data(self):
        """Exporte les données au format JSON"""
        if not self.monitor_data['timestamps']:
            self.add_log("⚠️ Aucune donnée à exporter")
            return
        
        try:
            # Préparer les données pour export
            export_data = {
                'session_info': {
                    'start_time': self.monitor_data['timestamps'][0].isoformat(),
                    'end_time': self.monitor_data['timestamps'][-1].isoformat(),
                    'duration_seconds': (self.monitor_data['timestamps'][-1] - self.monitor_data['timestamps'][0]).total_seconds(),
                    'data_points': len(self.monitor_data['timestamps'])
                },
                'statistics': {
                    'cpu_avg': float(np.mean(self.monitor_data['cpu'])) if self.monitor_data['cpu'] else 0,
                    'cpu_max': float(np.max(self.monitor_data['cpu'])) if self.monitor_data['cpu'] else 0,
                    'memory_avg': float(np.mean(self.monitor_data['memory'])) if self.monitor_data['memory'] else 0,
                    'memory_max': float(np.max(self.monitor_data['memory'])) if self.monitor_data['memory'] else 0,
                    'fps_avg': float(np.mean(self.monitor_data['fps'])) if self.monitor_data['fps'] else 0,
                    'total_faces': int(np.sum(self.monitor_data['faces'])) if self.monitor_data['faces'] else 0,
                    'confidence_avg': float(np.mean(self.monitor_data['confidence'])) if self.monitor_data['confidence'] else 0
                }
            }
            
            # Nom de fichier avec timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"monitoring_export_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.add_log(f"📊 Données exportées: {filename}")
            messagebox.showinfo("Export", f"Données exportées avec succès:\n{filename}")
            
        except Exception as e:
            self.add_log(f"❌ Erreur export: {e}")
            messagebox.showerror("Erreur", f"Erreur lors de l'export:\n{e}")
    
    def memory_cleanup(self):
        """Nettoie la mémoire et optimise les performances"""
        try:
            # Forcer le garbage collector
            import gc
            collected = gc.collect()
            
            # Nettoyer les anciens graphiques matplotlib
            plt.close('all')
            
            # Limiter les données si trop nombreuses
            if len(self.monitor_data['timestamps']) > self.max_data_points:
                for key in self.monitor_data:
                    self.monitor_data[key] = self.monitor_data[key][-self.max_data_points//2:]
            
            # Redessiner les graphiques
            if self.monitor_data['timestamps']:
                self.update_charts()
            
            self.add_log(f"🧹 Nettoyage: {collected} objets supprimés")
            
        except Exception as e:
            self.add_log(f"⚠️ Erreur nettoyage: {e}")
    
    def add_log(self, message):
        """Ajoute un message dans les logs"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        try:
            self.logs_display.insert("end", log_message)
            self.logs_display.see("end")  # Auto-scroll
            
            # Limiter le nombre de lignes dans les logs
            lines = self.logs_display.get("1.0", "end").split('\n')
            if len(lines) > 50:  # Garder seulement les 50 dernières lignes
                self.logs_display.delete("1.0", "10.0")
                
        except Exception:
            pass  # Ignorer les erreurs de logs
    
    def on_closing(self):
        """Gère la fermeture de la fenêtre"""
        self.stop_monitoring()
        try:
            plt.close('all')  # Nettoyer matplotlib
            self.window.destroy()
        except:
            pass

# Test autonome du monitoring
if __name__ == "__main__":
    import customtkinter as ctk
    
    class MockApp:
        """Application factice pour tester le monitoring"""
        def __init__(self):
            self.root = ctk.CTk()
            self.root.title("🚀 Test Monitoring Autonome")
            self.root.geometry("400x200")
            
            # Bouton pour lancer le monitoring
            launch_btn = ctk.CTkButton(
                self.root,
                text="📊 Lancer Surveillance Ressources",
                command=self.launch_monitoring,
                height=50,
                font=ctk.CTkFont(size=16, weight="bold")
            )
            launch_btn.pack(expand=True, pady=20)
            
            info_label = ctk.CTkLabel(
                self.root,
                text="Surveillance système optimisée v2.1\n✅ Sans warnings matplotlib\n🎨 Interface améliorée",
                font=ctk.CTkFont(size=12)
            )
            info_label.pack(pady=10)
        
        def launch_monitoring(self):
            """Lance la fenêtre de monitoring"""
            monitoring = OptimizedMonitoringWindow(self.root, self)
            print("📊 Monitoring lancé avec succès!")
        
        def run(self):
            """Lance l'application"""
            print("🚀 Démarrage du test monitoring autonome...")
            self.root.mainloop()
    
    # Lancement
    app = MockApp()
    app.run()

# Fonction utilitaire pour l'intégration dans gui_multi_windows.py
def create_optimized_monitoring(parent, main_app=None):
    """Crée une fenêtre de monitoring optimisée pour l'intégration"""
    return OptimizedMonitoringWindow(parent, main_app)
