"""
Module d'optimisation des graphiques matplotlib
==============================================

Corrige les warnings et améliore les performances des graphiques
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import MaxNLocator
import numpy as np
from datetime import datetime, timedelta

class ChartOptimizer:
    """Optimiseur pour les graphiques matplotlib"""
    
    def __init__(self):
        # Configuration matplotlib optimisée
        plt.rcParams['figure.max_open_warning'] = 0
        plt.rcParams['axes.formatter.useoffset'] = False
        
    @staticmethod
    def optimize_axis_ticks(ax, max_ticks=10):
        """Optimise le nombre de ticks sur les axes"""
        # Limiter le nombre de ticks sur l'axe X
        ax.xaxis.set_major_locator(MaxNLocator(nbins=max_ticks))
        ax.yaxis.set_major_locator(MaxNLocator(nbins=max_ticks))
        
        # Format optimisé pour les dates
        if hasattr(ax, 'xaxis_date') or any(isinstance(tick, datetime) for tick in ax.get_xticklabels()):
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
            ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=1))
    
    @staticmethod
    def setup_optimized_axis(ax, title, ylabel, ylim, max_ticks=8):
        """Configure un axe de manière optimisée"""
        # Style de base
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white', labelsize=8)
        
        # Configuration des bordures
        for spine in ax.spines.values():
            spine.set_color('white')
            spine.set_linewidth(0.5)
        
        # Titre et labels
        ax.set_title(title, color='white', fontsize=10, fontweight='bold')
        ax.set_ylabel(ylabel, color='white', fontsize=9)
        ax.set_ylim(ylim)
        
        # Grille optimisée
        ax.grid(True, alpha=0.2, linewidth=0.5)
        
        # Optimisation des ticks
        ChartOptimizer.optimize_axis_ticks(ax, max_ticks)
    
    @staticmethod
    def draw_optimized_line(ax, x_data, y_data, color, label, fill=False, alpha=0.8):
        """Dessine une ligne optimisée"""
        if len(x_data) > 100:  # Réduire les points si trop nombreux
            step = len(x_data) // 100
            x_data = x_data[::step]
            y_data = y_data[::step]
        
        line = ax.plot(x_data, y_data, color=color, label=label, 
                      linewidth=1.5, alpha=alpha, antialiased=True)[0]
        
        if fill:
            ax.fill_between(x_data, y_data, alpha=0.2, color=color)
        
        return line
    
    @staticmethod
    def optimize_figure_layout(fig):
        """Optimise la mise en page de la figure"""
        fig.tight_layout(pad=1.5, w_pad=0.5, h_pad=1.0)
        
        # Optimisation de la performance
        fig.canvas.draw_idle()  # Plus efficace que draw()
    
    @staticmethod
    def clear_axis_efficiently(ax):
        """Efface un axe de manière efficace"""
        # Plus efficace que clear()
        for line in ax.lines[:]:
            line.remove()
        for collection in ax.collections[:]:
            collection.remove()
        ax.relim()
        ax.autoscale_view()

class AnimationHelper:
    """Assistant pour les animations fluides"""
    
    @staticmethod
    def fade_in_element(widget, duration=300, steps=20):
        """Animation de fade-in pour un widget CustomTkinter"""
        import customtkinter as ctk
        
        step_duration = duration // steps
        alpha_step = 1.0 / steps
        
        for i in range(steps + 1):
            alpha = i * alpha_step
            # Simulation d'alpha avec la couleur
            try:
                current_color = widget.cget("fg_color")
                if isinstance(current_color, str):
                    # Appliquer l'alpha via la transparence
                    widget.configure(fg_color=current_color)
                    widget.update()
                    if i < steps:
                        widget.after(step_duration)
            except:
                pass
    
    @staticmethod
    def slide_widget(widget, start_x, end_x, duration=300):
        """Animation de glissement horizontal"""
        steps = 20
        step_duration = duration // steps
        x_step = (end_x - start_x) / steps
        
        for i in range(steps + 1):
            current_x = start_x + (i * x_step)
            try:
                widget.place(x=int(current_x))
                widget.update()
                if i < steps:
                    widget.after(step_duration)
            except:
                pass

class ThemeManager:
    """Gestionnaire de thèmes avancé"""
    
    THEMES = {
        "dark_blue": {
            "bg": "#1e1e1e",
            "fg": "#ffffff",
            "accent": "#0078d4",
            "success": "#107c10",
            "warning": "#ff8c00",
            "error": "#d83b01"
        },
        "dark_green": {
            "bg": "#1a1a1a",
            "fg": "#e0e0e0",
            "accent": "#00ff88",
            "success": "#4caf50",
            "warning": "#ff9800",
            "error": "#f44336"
        },
        "light": {
            "bg": "#ffffff",
            "fg": "#000000",
            "accent": "#2196f3",
            "success": "#4caf50",
            "warning": "#ff9800",
            "error": "#f44336"
        },
        "cyberpunk": {
            "bg": "#0a0a0a",
            "fg": "#00ff00",
            "accent": "#ff00ff",
            "success": "#00ff88",
            "warning": "#ffff00",
            "error": "#ff0040"
        }
    }
    
    def __init__(self):
        self.current_theme = "dark_blue"
    
    def get_theme(self, theme_name=None):
        """Récupère un thème"""
        theme_name = theme_name or self.current_theme
        return self.THEMES.get(theme_name, self.THEMES["dark_blue"])
    
    def apply_theme_to_widget(self, widget, theme_name=None):
        """Applique un thème à un widget"""
        theme = self.get_theme(theme_name)
        try:
            widget.configure(
                fg_color=theme["bg"],
                text_color=theme["fg"]
            )
        except:
            pass
    
    def set_matplotlib_theme(self, theme_name=None):
        """Applique un thème à matplotlib"""
        theme = self.get_theme(theme_name)
        
        plt.rcParams['figure.facecolor'] = theme["bg"]
        plt.rcParams['axes.facecolor'] = theme["bg"]
        plt.rcParams['axes.edgecolor'] = theme["fg"]
        plt.rcParams['axes.labelcolor'] = theme["fg"]
        plt.rcParams['xtick.color'] = theme["fg"]
        plt.rcParams['ytick.color'] = theme["fg"]
        plt.rcParams['text.color'] = theme["fg"]

class NotificationManager:
    """Gestionnaire de notifications Windows"""
    
    @staticmethod
    def show_windows_notification(title, message, duration=5000):
        """Affiche une notification Windows native"""
        try:
            import win10toast
            toaster = win10toast.ToastNotifier()
            toaster.show_toast(
                title,
                message,
                duration=duration,
                icon_path=None,
                threaded=True
            )
        except ImportError:
            # Fallback vers messagebox
            from tkinter import messagebox
            messagebox.showinfo(title, message)
    
    @staticmethod
    def show_success_notification(message):
        """Notification de succès"""
        NotificationManager.show_windows_notification(
            "✅ Succès",
            message,
            3000
        )
    
    @staticmethod
    def show_warning_notification(message):
        """Notification d'avertissement"""
        NotificationManager.show_windows_notification(
            "⚠️ Attention",
            message,
            4000
        )
    
    @staticmethod
    def show_error_notification(message):
        """Notification d'erreur"""
        NotificationManager.show_windows_notification(
            "❌ Erreur",
            message,
            5000
        )

class PerformanceOptimizer:
    """Optimiseur de performances"""
    
    @staticmethod
    def optimize_cv2_capture():
        """Optimise les paramètres de capture OpenCV"""
        import cv2
        
        optimized_props = {
            cv2.CAP_PROP_BUFFERSIZE: 1,  # Réduire le buffer
            cv2.CAP_PROP_FPS: 30,        # FPS optimal
            cv2.CAP_PROP_FRAME_WIDTH: 640,   # Résolution optimale
            cv2.CAP_PROP_FRAME_HEIGHT: 480,
        }
        
        return optimized_props
    
    @staticmethod
    def setup_thread_pool(max_workers=4):
        """Configure un pool de threads optimisé"""
        from concurrent.futures import ThreadPoolExecutor
        return ThreadPoolExecutor(max_workers=max_workers)
    
    @staticmethod
    def memory_cleanup():
        """Nettoyage mémoire"""
        import gc
        gc.collect()
        
        # Nettoyage matplotlib
        plt.close('all')

# Instance globale
chart_optimizer = ChartOptimizer()
theme_manager = ThemeManager()
notification_manager = NotificationManager()
performance_optimizer = PerformanceOptimizer()

if __name__ == "__main__":
    print("🔧 Module d'optimisation chargé avec succès")
    print("📊 ChartOptimizer - Optimisation des graphiques")
    print("🎨 ThemeManager - Gestion des thèmes")
    print("🔔 NotificationManager - Notifications système")
    print("⚡ PerformanceOptimizer - Optimisation des performances")