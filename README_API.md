# 🚀 API REST - Système de reconnaissance faciale

## Vue d'ensemble

Cette API REST offre un accès complet au système de reconnaissance faciale avec les fonctionnalités suivantes :

- **Reconnaissance faciale** : Analyse d'images uploadées ou en base64
- **Détection d'émotions** : Analyse des émotions en temps réel
- **Gestion des visages** : CRUD complet pour la base de données
- **Monitoring** : Statistiques et surveillance en temps réel
- **Documentation** : Interface Swagger interactive

## 🚦 Démarrage rapide

### 1. Installation des dépendances

```bash
pip install fastapi uvicorn python-multipart requests
```

### 2. Démarrer l'API

```bash
python api_rest.py
```

L'API sera accessible sur : **http://localhost:8000**

### 3. Documentation interactive

- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

### 4. Tester l'API

```bash
python test_api_client.py
```

## 📋 Endpoints disponibles

### Généraux
- `GET /` - Page d'accueil et informations
- `GET /health` - Vérification de l'état du service

### Reconnaissance
- `POST /recognize/image` - Analyse d'image uploadée
- `POST /recognize/base64` - Analyse d'image en base64

### Gestion des visages
- `GET /faces` - Liste toutes les personnes
- `POST /faces/add` - Ajoute un nouveau visage
- `DELETE /faces/{name}` - Supprime une personne

### Monitoring
- `GET /stats` - Statistiques système
- `GET /monitoring/live` - Données temps réel

## 💡 Exemples d'utilisation

### Reconnaissance d'image avec Python

```python
import requests

# Upload d'une image
with open("photo.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/recognize/image", files=files)
    result = response.json()
    
print(f"Visages détectés : {result['faces_detected']}")
for face in result['faces']:
    print(f"- {face['name']} ({face['confidence']:.1f}%)")
```

### Ajouter un visage

```python
import requests

# Ajouter une personne
with open("nouveau_visage.jpg", "rb") as f:
    files = {"file": f}
    data = {"name": "Jean Dupont"}
    response = requests.post("http://localhost:8000/faces/add", files=files, data=data)
    
print(response.json()['message'])
```

### Curl (Linux/macOS)

```bash
# Test de santé
curl http://localhost:8000/health

# Reconnaissance d'image
curl -X POST -F "file=@photo.jpg" http://localhost:8000/recognize/image

# Liste des visages
curl http://localhost:8000/faces

# Statistiques
curl http://localhost:8000/stats
```

## 🔧 Configuration

L'API utilise les composants suivants du système :

- **Port** : 8000 (modifiable dans `api_rest.py`)
- **Host** : 0.0.0.0 (accessible depuis le réseau)
- **Base de données** : Dossier `faces_database/`
- **Logs** : Sortie console avec uvicorn

## 📊 Réponses API

### Structure standard

```json
{
    "success": true,
    "message": "Description du résultat",
    "data": {...},
    "timestamp": "2025-01-08T12:34:56"
}
```

### Reconnaissance faciale

```json
{
    "success": true,
    "faces_detected": 2,
    "faces": [
        {
            "name": "John Doe",
            "confidence": 95.5,
            "emotion": "happy",
            "emotion_confidence": 87.2,
            "bbox": [100, 150, 80, 100]
        }
    ],
    "processing_time": 145.6,
    "timestamp": "2025-01-08T12:34:56"
}
```

## 🛠️ Développement

### Structure du code

```
api_rest.py              # API principale
test_api_client.py       # Client de test
README_API.md           # Cette documentation
src/                    # Modules de reconnaissance
├── face_detector.py
├── face_recognizer_offline.py
├── emotion_detector.py
└── ...
```

### Ajout d'endpoints

1. Éditer `api_rest.py`
2. Ajouter la route dans `_setup_routes()`
3. Tester avec `test_api_client.py`
4. Mettre à jour cette documentation

## 🔍 Monitoring

L'API intègre un système de monitoring complet :

- **Statistiques** : Nombre d'appels, uptime, performances
- **Health checks** : État des composants
- **Métriques temps réel** : Charge système, mémoire
- **Logs détaillés** : Toutes les requêtes tracées

## 🚨 Gestion d'erreurs

L'API retourne des codes HTTP standards :

- `200` : Succès
- `400` : Erreur de requête (format invalide)
- `404` : Ressource non trouvée
- `500` : Erreur serveur

Toutes les erreurs incluent un message descriptif.

## 📋 Tests automatisés

Le script `test_api_client.py` effectue :

- ✅ Tests de santé et connectivité
- ✅ Upload et reconnaissance d'images
- ✅ Gestion CRUD complète
- ✅ Tests de performance
- ✅ Gestion d'erreurs
- ✅ Génération de rapport JSON

## 🔐 Sécurité

**Note** : Cette API est conçue pour un environnement de développement/test.

Pour la production, considérez :

- Authentification (JWT, API Keys)
- HTTPS obligatoire
- Rate limiting
- Validation renforcée des uploads
- Logs sécurisés

## 📞 Support

En cas de problème :

1. Vérifiez que tous les modules sont installés
2. Assurez-vous que la base de données existe
3. Consultez les logs de l'API
4. Exécutez les tests automatisés

---

**Développé avec ❤️ pour un système de reconnaissance faciale professionnel**