"""
Script de lancement simple pour l'API REST
==========================================

Lance l'API Face Recognition sur le port 8000
"""

import uvicorn
from api_rest import app

if __name__ == "__main__":
    print("🚀 Démarrage de l'API Face Recognition...")
    print("📊 Documentation disponible sur: http://localhost:8000/docs")
    print("🔍 Interface alternative sur: http://localhost:8000/redoc")
    print("⏹️  Appuyez sur Ctrl+C pour arrêter")
    print("=" * 50)
    
    uvicorn.run(
        "api_rest:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Désactiver le reload pour éviter l'erreur
        log_level="info"
    )