#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Gestionnaire d'erreurs global pour l'application de reconnaissance faciale.
Fournit exception handling robuste, logging structuré, et recovery automatique.

Author: Hopper Cerly
Date: 2025-10-08
"""

import os
import sys
import json
import time
import logging
import traceback
import threading
import functools
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any, Type
from dataclasses import dataclass, asdict
from contextlib import contextmanager
import psutil
import signal


@dataclass
class ErrorContext:
    """Contexte d'une erreur pour diagnostics complets."""
    timestamp: str
    error_id: str
    error_type: str
    error_message: str
    function_name: str
    file_name: str
    line_number: int
    stack_trace: str
    system_info: Dict
    recovery_attempted: bool = False
    recovery_successful: bool = False
    user_impact: str = "unknown"
    severity: str = "medium"  # low, medium, high, critical


class StructuredLogger:
    """Logger structuré avec formatage JSON et rotation."""
    
    def __init__(self, name: str = "facial_recognition", log_dir: str = "logs"):
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuration des niveaux de log personnalisés
        self.custom_levels = {
            'SECURITY': 25,  # Entre WARNING et ERROR
            'PERFORMANCE': 15,  # Entre DEBUG et INFO
            'BUSINESS': 35   # Entre ERROR et CRITICAL
        }
        
        for level_name, level_value in self.custom_levels.items():
            logging.addLevelName(level_value, level_name)
        
        # Configuration du logger principal
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Éviter la duplication des handlers
        if not self.logger.handlers:
            self._setup_handlers()
    
    def _setup_handlers(self):
        """Configure les handlers de logging."""
        
        # Handler pour fichier principal (JSON structuré)
        main_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / "application.log",
            maxBytes=50 * 1024 * 1024,  # 50MB
            backupCount=10,
            encoding='utf-8'
        )
        main_handler.setLevel(logging.INFO)
        main_handler.setFormatter(self.JsonFormatter())
        
        # Handler pour erreurs critiques (séparé)
        error_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / "errors.log",
            maxBytes=20 * 1024 * 1024,  # 20MB
            backupCount=5,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(self.JsonFormatter())
        
        # Handler console (format lisible)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.WARNING)
        console_handler.setFormatter(self.ConsoleFormatter())
        
        # Handler pour performances (séparé)
        perf_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / "performance.log",
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=3,
            encoding='utf-8'
        )
        perf_handler.addFilter(self.PerformanceFilter())
        perf_handler.setFormatter(self.JsonFormatter())
        
        # Ajouter tous les handlers
        self.logger.addHandler(main_handler)
        self.logger.addHandler(error_handler)
        self.logger.addHandler(console_handler)
        self.logger.addHandler(perf_handler)
    
    class JsonFormatter(logging.Formatter):
        """Formatter JSON pour logs structurés."""
        
        def format(self, record):
            log_data = {
                'timestamp': datetime.fromtimestamp(record.created).isoformat(),
                'level': record.levelname,
                'logger': record.name,
                'message': record.getMessage(),
                'module': record.module,
                'function': record.funcName,
                'line': record.lineno,
                'thread_id': record.thread,
                'thread_name': record.threadName,
                'process_id': record.process
            }
            
            # Ajouter des champs personnalisés si présents
            if hasattr(record, 'error_id'):
                log_data['error_id'] = record.error_id
            if hasattr(record, 'user_id'):
                log_data['user_id'] = record.user_id
            if hasattr(record, 'session_id'):
                log_data['session_id'] = record.session_id
            if hasattr(record, 'execution_time'):
                log_data['execution_time'] = record.execution_time
            if hasattr(record, 'memory_usage'):
                log_data['memory_usage'] = record.memory_usage
            
            # Ajouter exception si présente
            if record.exc_info:
                log_data['exception'] = {
                    'type': record.exc_info[0].__name__,
                    'message': str(record.exc_info[1]),
                    'traceback': self.formatException(record.exc_info)
                }
            
            return json.dumps(log_data, ensure_ascii=False)
    
    class ConsoleFormatter(logging.Formatter):
        """Formatter console lisible avec couleurs."""
        
        COLORS = {
            'DEBUG': '\033[36m',      # Cyan
            'INFO': '\033[32m',       # Vert
            'WARNING': '\033[33m',    # Jaune
            'ERROR': '\033[31m',      # Rouge
            'CRITICAL': '\033[35m',   # Magenta
            'SECURITY': '\033[95m',   # Rose
            'PERFORMANCE': '\033[94m', # Bleu
            'BUSINESS': '\033[91m',   # Rouge clair
            'ENDC': '\033[0m'         # Reset
        }
        
        def format(self, record):
            color = self.COLORS.get(record.levelname, self.COLORS['ENDC'])
            reset = self.COLORS['ENDC']
            
            timestamp = datetime.fromtimestamp(record.created).strftime('%H:%M:%S')
            
            return f"{color}[{timestamp}] {record.levelname:8s} {record.name}:{record.funcName}:{record.lineno} - {record.getMessage()}{reset}"
    
    class PerformanceFilter(logging.Filter):
        """Filtre pour logs de performance uniquement."""
        
        def filter(self, record):
            return record.levelno == 15  # PERFORMANCE level
    
    def security(self, message: str, **kwargs):
        """Log événement de sécurité."""
        self.logger.log(25, message, extra=kwargs)
    
    def performance(self, message: str, execution_time: float = None, memory_usage: int = None, **kwargs):
        """Log événement de performance."""
        extra = kwargs.copy()
        if execution_time is not None:
            extra['execution_time'] = execution_time
        if memory_usage is not None:
            extra['memory_usage'] = memory_usage
        
        self.logger.log(15, message, extra=extra)
    
    def business(self, message: str, **kwargs):
        """Log événement business critique."""
        self.logger.log(35, message, extra=kwargs)


class RecoveryManager:
    """Gestionnaire de récupération automatique d'erreurs."""
    
    def __init__(self):
        self.recovery_strategies = {}
        self.recovery_history = []
        self.max_recovery_attempts = 3
        self.recovery_cooldown = 60  # secondes
        
    def register_recovery_strategy(self, error_type: Type[Exception], strategy: Callable):
        """Enregistre une stratégie de récupération pour un type d'erreur."""
        self.recovery_strategies[error_type] = strategy
    
    def attempt_recovery(self, error: Exception, context: ErrorContext) -> bool:
        """Tente la récupération d'une erreur."""
        error_type = type(error)
        
        # Vérifier si on a une stratégie pour ce type d'erreur
        if error_type not in self.recovery_strategies:
            return False
        
        # Vérifier les tentatives récentes pour éviter les boucles
        recent_attempts = [
            h for h in self.recovery_history
            if h['error_type'] == error_type.__name__ and 
            datetime.fromisoformat(h['timestamp']) > datetime.now() - timedelta(seconds=self.recovery_cooldown)
        ]
        
        if len(recent_attempts) >= self.max_recovery_attempts:
            return False
        
        try:
            # Exécuter la stratégie de récupération
            strategy = self.recovery_strategies[error_type]
            success = strategy(error, context)
            
            # Enregistrer la tentative
            self.recovery_history.append({
                'timestamp': datetime.now().isoformat(),
                'error_type': error_type.__name__,
                'error_id': context.error_id,
                'success': success
            })
            
            return success
            
        except Exception as recovery_error:
            # Échec de la récupération
            self.recovery_history.append({
                'timestamp': datetime.now().isoformat(),
                'error_type': error_type.__name__,
                'error_id': context.error_id,
                'success': False,
                'recovery_error': str(recovery_error)
            })
            
            return False


class GlobalErrorHandler:
    """Gestionnaire d'erreurs global pour l'application."""
    
    def __init__(self, app_name: str = "facial_recognition"):
        self.app_name = app_name
        self.logger = StructuredLogger(app_name)
        self.recovery_manager = RecoveryManager()
        
        # Statistiques d'erreurs
        self.error_stats = {
            'total_errors': 0,
            'recovered_errors': 0,
            'critical_errors': 0,
            'last_error_time': None,
            'error_types': {},
            'recovery_success_rate': 0.0
        }
        
        # Callbacks pour notifications
        self.callbacks = {
            'error_occurred': [],
            'recovery_attempted': [],
            'critical_error': []
        }
        
        # Configuration du gestionnaire d'exceptions non capturées
        sys.excepthook = self.handle_uncaught_exception
        threading.excepthook = self.handle_thread_exception
        
        # Gestionnaire de signaux pour arrêt propre
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
    def add_callback(self, event: str, callback: Callable):
        """Ajoute un callback pour les événements d'erreur."""
        if event in self.callbacks:
            self.callbacks[event].append(callback)
    
    def _notify_callbacks(self, event: str, **kwargs):
        """Déclenche les callbacks pour un événement."""
        for callback in self.callbacks.get(event, []):
            try:
                callback(**kwargs)
            except Exception as e:
                self.logger.logger.error(f"Erreur callback {event}: {e}")
    
    def _signal_handler(self, signum, frame):
        """Gestionnaire de signaux pour arrêt propre."""
        self.logger.logger.info(f"Signal reçu: {signum}, arrêt propre en cours...")
        
        # Ici, vous pourriez sauvegarder l'état, fermer les connexions, etc.
        self._cleanup_on_exit()
        sys.exit(0)
    
    def _cleanup_on_exit(self):
        """Nettoyage avant fermeture de l'application."""
        self.logger.logger.info("Nettoyage en cours...")
        
        # Sauvegarder les statistiques d'erreurs
        stats_file = Path("logs/error_stats.json")
        stats_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(self.error_stats, f, indent=2, default=str)
    
    def generate_error_id(self) -> str:
        """Génère un ID unique pour une erreur."""
        import uuid
        return f"ERR_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
    
    def get_system_info(self) -> Dict:
        """Collecte les informations système pour diagnostics."""
        try:
            return {
                'platform': sys.platform,
                'python_version': sys.version,
                'cpu_count': psutil.cpu_count(),
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory_total': psutil.virtual_memory().total,
                'memory_available': psutil.virtual_memory().available,
                'memory_percent': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent if sys.platform != 'win32' else psutil.disk_usage('C:').percent,
                'process_id': os.getpid(),
                'thread_count': threading.active_count()
            }
        except Exception:
            return {'error': 'Could not collect system info'}
    
    def create_error_context(self, error: Exception, severity: str = "medium", user_impact: str = "unknown") -> ErrorContext:
        """Crée un contexte d'erreur complet."""
        tb = traceback.extract_tb(error.__traceback__)
        frame = tb[-1] if tb else None
        
        return ErrorContext(
            timestamp=datetime.now().isoformat(),
            error_id=self.generate_error_id(),
            error_type=type(error).__name__,
            error_message=str(error),
            function_name=frame.name if frame else "unknown",
            file_name=frame.filename if frame else "unknown",
            line_number=frame.lineno if frame else 0,
            stack_trace=traceback.format_exc(),
            system_info=self.get_system_info(),
            severity=severity,
            user_impact=user_impact
        )
    
    def handle_error(self, error: Exception, context: ErrorContext = None, attempt_recovery: bool = True) -> ErrorContext:
        """
        Gère une erreur avec logging structuré et tentative de récupération.
        
        Args:
            error: L'exception à traiter
            context: Contexte optionnel pré-créé
            attempt_recovery: Si True, tente la récupération automatique
            
        Returns:
            ErrorContext: Contexte de l'erreur traité
        """
        if not context:
            context = self.create_error_context(error)
        
        # Mise à jour des statistiques
        self.error_stats['total_errors'] += 1
        self.error_stats['last_error_time'] = context.timestamp
        
        error_type_name = context.error_type
        if error_type_name not in self.error_stats['error_types']:
            self.error_stats['error_types'][error_type_name] = 0
        self.error_stats['error_types'][error_type_name] += 1
        
        # Déterminer le niveau de log selon la gravité
        log_level = {
            'low': 'info',
            'medium': 'warning',
            'high': 'error',
            'critical': 'critical'
        }.get(context.severity, 'error')
        
        # Logger l'erreur avec contexte structuré
        log_method = getattr(self.logger.logger, log_level)
        log_method(
            f"Erreur {context.error_type}: {context.error_message}",
            extra={
                'error_id': context.error_id,
                'function': context.function_name,
                'file': context.file_name,
                'line': context.line_number,
                'severity': context.severity,
                'user_impact': context.user_impact,
                'system_info': context.system_info
            }
        )
        
        # Notifier les callbacks
        self._notify_callbacks('error_occurred', error=error, context=context)
        
        # Traitement spécial pour erreurs critiques
        if context.severity == 'critical':
            self.error_stats['critical_errors'] += 1
            self._notify_callbacks('critical_error', error=error, context=context)
            
            # Pour les erreurs critiques, on peut envoyer des alertes immédiates
            self.logger.business(
                f"ERREUR CRITIQUE: {context.error_message}",
                error_id=context.error_id,
                immediate_alert=True
            )
        
        # Tentative de récupération si demandée
        if attempt_recovery:
            try:
                recovery_success = self.recovery_manager.attempt_recovery(error, context)
                context.recovery_attempted = True
                context.recovery_successful = recovery_success
                
                if recovery_success:
                    self.error_stats['recovered_errors'] += 1
                    self.logger.logger.info(
                        f"Récupération réussie pour erreur {context.error_id}",
                        extra={'error_id': context.error_id}
                    )
                
                # Mettre à jour le taux de succès
                if self.error_stats['total_errors'] > 0:
                    self.error_stats['recovery_success_rate'] = (
                        self.error_stats['recovered_errors'] / self.error_stats['total_errors']
                    ) * 100
                
                self._notify_callbacks('recovery_attempted', 
                                     error=error, 
                                     context=context, 
                                     success=recovery_success)
                
            except Exception as recovery_error:
                self.logger.logger.error(
                    f"Échec de la récupération pour erreur {context.error_id}: {recovery_error}",
                    extra={'error_id': context.error_id, 'original_error': str(error)}
                )
        
        return context
    
    def handle_uncaught_exception(self, exc_type, exc_value, exc_traceback):
        """Gestionnaire pour exceptions non capturées."""
        if issubclass(exc_type, KeyboardInterrupt):
            # Traiter Ctrl+C proprement
            self.logger.logger.info("Interruption utilisateur (Ctrl+C)")
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        # Créer un contexte pour l'exception non capturée
        context = ErrorContext(
            timestamp=datetime.now().isoformat(),
            error_id=self.generate_error_id(),
            error_type=exc_type.__name__,
            error_message=str(exc_value),
            function_name="<uncaught>",
            file_name="<uncaught>",
            line_number=0,
            stack_trace=''.join(traceback.format_exception(exc_type, exc_value, exc_traceback)),
            system_info=self.get_system_info(),
            severity="critical",
            user_impact="application_crash"
        )
        
        self.handle_error(exc_value, context, attempt_recovery=True)
        
        # Si pas de récupération réussie pour une exception critique, on crash proprement
        if not context.recovery_successful:
            self.logger.logger.critical(
                f"CRASH APPLICATION: Exception non capturée {context.error_id}",
                extra={'error_id': context.error_id}
            )
            self._cleanup_on_exit()
            sys.exit(1)
    
    def handle_thread_exception(self, args):
        """Gestionnaire pour exceptions dans les threads."""
        exc_type, exc_value, exc_traceback, thread = args
        
        context = ErrorContext(
            timestamp=datetime.now().isoformat(),
            error_id=self.generate_error_id(),
            error_type=exc_type.__name__,
            error_message=str(exc_value),
            function_name=f"<thread:{thread.name}>",
            file_name="<thread>",
            line_number=0,
            stack_trace=''.join(traceback.format_exception(exc_type, exc_value, exc_traceback)),
            system_info=self.get_system_info(),
            severity="high",
            user_impact="thread_failure"
        )
        
        self.handle_error(exc_value, context)
    
    def get_error_statistics(self) -> Dict:
        """Retourne les statistiques d'erreurs."""
        return self.error_stats.copy()


# Décorateurs utilitaires pour gestion d'erreurs
def error_handler(severity: str = "medium", user_impact: str = "unknown", retry_attempts: int = 0):
    """
    Décorateur pour gestion automatique d'erreurs dans les fonctions.
    
    Args:
        severity: Niveau de gravité de l'erreur
        user_impact: Impact utilisateur de l'erreur  
        retry_attempts: Nombre de tentatives en cas d'échec
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            global_handler = getattr(wrapper, '_global_handler', None)
            if not global_handler:
                global_handler = GlobalErrorHandler()
                wrapper._global_handler = global_handler
            
            last_error = None
            for attempt in range(retry_attempts + 1):
                try:
                    start_time = time.time()
                    result = func(*args, **kwargs)
                    end_time = time.time()
                    
                    # Log de performance si fonction lente
                    execution_time = end_time - start_time
                    if execution_time > 1.0:  # Plus de 1 seconde
                        global_handler.logger.performance(
                            f"Exécution lente: {func.__name__}",
                            execution_time=execution_time,
                            function=func.__name__,
                            attempt=attempt + 1
                        )
                    
                    return result
                    
                except Exception as e:
                    last_error = e
                    context = global_handler.create_error_context(e, severity, user_impact)
                    context = global_handler.handle_error(e, context, attempt_recovery=(attempt < retry_attempts))
                    
                    # Si c'est la dernière tentative ou erreur critique, on relance
                    if attempt >= retry_attempts or severity == 'critical':
                        raise e
                    
                    # Pause avant nouvelle tentative
                    if attempt < retry_attempts:
                        time.sleep(2 ** attempt)  # Backoff exponentiel
            
            # Ne devrait jamais arriver, mais au cas où
            raise last_error
        
        return wrapper
    return decorator


@contextmanager
def error_context(severity: str = "medium", user_impact: str = "unknown", operation_name: str = None):
    """
    Context manager pour gestion d'erreurs dans un bloc de code.
    
    Args:
        severity: Niveau de gravité
        user_impact: Impact utilisateur
        operation_name: Nom de l'opération pour logging
    """
    global_handler = GlobalErrorHandler()
    
    try:
        if operation_name:
            global_handler.logger.logger.info(f"Début opération: {operation_name}")
        
        start_time = time.time()
        yield global_handler
        end_time = time.time()
        
        if operation_name:
            execution_time = end_time - start_time
            global_handler.logger.logger.info(
                f"Fin opération: {operation_name}",
                extra={'execution_time': execution_time}
            )
            
    except Exception as e:
        context = global_handler.create_error_context(e, severity, user_impact)
        if operation_name:
            context.function_name = operation_name
        
        global_handler.handle_error(e, context)
        raise


# Exemple d'utilisation et stratégies de récupération
if __name__ == "__main__":
    # Initialiser le gestionnaire global
    error_handler = GlobalErrorHandler("test_app")
    
    # Stratégies de récupération d'exemple
    def recover_connection_error(error, context):
        """Stratégie de récupération pour erreurs de connexion."""
        print(f"Tentative de récupération pour: {error}")
        time.sleep(1)  # Attendre avant de réessayer
        return True  # Simulation de récupération réussie
    
    def recover_memory_error(error, context):
        """Stratégie de récupération pour erreurs mémoire."""
        import gc
        gc.collect()  # Forcer le garbage collection
        return True
    
    # Enregistrer les stratégies
    error_handler.recovery_manager.register_recovery_strategy(ConnectionError, recover_connection_error)
    error_handler.recovery_manager.register_recovery_strategy(MemoryError, recover_memory_error)
    
    # Test avec décorateur
    @error_handler(severity="medium", retry_attempts=2)
    def test_function():
        import random
        if random.random() < 0.7:  # 70% chance d'erreur
            raise ValueError("Erreur de test")
        return "Succès!"
    
    # Test avec context manager
    try:
        with error_context(severity="high", operation_name="test_operation"):
            result = test_function()
            print(f"Résultat: {result}")
    except Exception as e:
        print(f"Erreur finale: {e}")
    
    # Afficher les statistiques
    print(f"Statistiques: {error_handler.get_error_statistics()}")