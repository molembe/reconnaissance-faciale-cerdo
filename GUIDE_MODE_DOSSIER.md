# 📁 Guide du Mode Dossier Offline - Reconnaissance Faciale Cerdo

## 🎯 Objectif

Le mode dossier offline permet de faire de la reconnaissance faciale sans base de données externe, en utilisant uniquement une structure de dossiers locaux.

## 📋 Configuration

### 1. Structure de Dossiers

L'application recherche les visages dans le dossier `faces_database/` avec cette structure :

```
faces_database/
├── John_Doe/
│   ├── photo1.jpg
│   ├── photo2.png
│   └── photo3.jpg
├── Jane_Smith/
│   ├── image1.jpg
│   └── image2.png
├── Bob_Johnson/
│   └── face.jpg
└── README.md (auto-généré)
```

### 2. Étapes de Configuration

1. **Créer des dossiers** : Un dossier par personne dans `faces_database/`
2. **Nommer les dossiers** : Utilisez le nom de la personne comme nom de dossier
3. **Ajouter des photos** : Placez plusieurs photos de chaque personne dans leur dossier
4. **Formats supportés** : `.jpg`, `.jpeg`, `.png`, `.bmp`, `.tiff`

## 🚀 Utilisation

### 1. Activation du Mode

1. Lancez l'application : `python gui_modern.py`
2. Dans la sidebar, sélectionnez : **📁 Mode Dossier Offline**
3. Cliquez sur : **🔄 Actualiser Dossier** pour charger les visages

### 2. Fonctionnalités

- **Reconnaissance en temps réel** : Les visages détectés sont comparés aux dossiers
- **Alertes sonores** : Sons différenciés pour visages connus/inconnus  
- **Affichage de similarité** : Pourcentage de correspondance affiché
- **Statistiques** : Nombre de personnes chargées depuis les dossiers

### 3. Interface

- **📁 Mode Dossier Offline** : Active le mode
- **🔄 Actualiser Dossier** : Recharge les visages depuis les dossiers
- **Affichage** : `📁 Nom (similarité%)` ou `📁 Inconnu`

## ⚙️ Configuration Avancée

### Seuil de Similarité

Par défaut, le seuil est de 60%. Vous pouvez l'ajuster programmatiquement :

```python
faces_folder_manager.set_similarity_threshold(70.0)  # Plus strict
faces_folder_manager.set_similarity_threshold(50.0)  # Plus permissif
```

### Formats Supportés

- **Images** : JPG, JPEG, PNG, BMP, TIFF
- **Qualité** : Photos nettes avec visage bien visible
- **Quantité** : 2-5 photos par personne recommandées

## 🔧 Dépannage

### Problèmes Courants

1. **"Aucune personne trouvée"**
   - Vérifiez que les dossiers contiennent des images
   - Vérifiez que les visages sont détectables dans les images
   - Cliquez sur "🔄 Actualiser Dossier"

2. **Reconnaissance imprécise**
   - Ajoutez plus de photos par personne
   - Utilisez des photos de qualité
   - Ajustez le seuil de similarité

3. **Performance lente**
   - Limitez le nombre d'images par personne (5-10 max)
   - Utilisez des images de taille raisonnable
   - Évitez les formats très lourds

### Logs de Debug

L'application affiche des logs lors du chargement :

```
INFO:faces_folder_manager:📁 Scan du dossier: John_Doe
INFO:faces_folder_manager:  ✅ Image chargée: photo1.jpg
INFO:faces_folder_manager:  ✅ John_Doe: 3 images chargées
```

## 💡 Conseils d'Optimisation

### Photos Idéales

- **Éclairage** : Bien éclairé, éviter les contre-jours
- **Angle** : Visage face à la caméra
- **Qualité** : Photos nettes, pas floues
- **Variété** : Différentes expressions et angles légers

### Structure Recommandée

- **2-5 photos** par personne suffisent
- **Noms de dossiers clairs** : "Prenom_Nom" ou "Nom_Prenom"  
- **Organisation** : Grouper par famille/équipe si besoin

## 🔄 Mise à Jour

Pour ajouter de nouvelles personnes :

1. Créez un nouveau dossier dans `faces_database/`
2. Ajoutez les photos de la personne
3. Cliquez sur "🔄 Actualiser Dossier" dans l'application

## 📊 Statistiques Affichées

Après actualisation, vous verrez :
- **👥 Personnes** : Nombre de dossiers avec visages valides
- **🖼️ Images totales** : Nombre total d'images chargées
- **⏱️ Temps de chargement** : Durée du scan des dossiers

## 🆚 Mode Dossier vs Base de Données

| Critère | Mode Dossier | Base de Données |
|---------|--------------|-----------------|
| **Configuration** | Simple (dossiers) | Complexe (entraînement) |
| **Ajout de visages** | Copier fichiers | Interface GUI |
| **Précision** | Bonne | Excellente |
| **Performance** | Moyenne | Rapide |
| **Offline** | 100% | 100% |
| **Stockage** | Fichiers images | Base encodée |

## 🎉 Exemple Rapide

1. Créez `faces_database/Test_Person/`
2. Ajoutez 2-3 photos de vous dans ce dossier  
3. Lancez l'app, sélectionnez "📁 Mode Dossier Offline"
4. Cliquez "🔄 Actualiser Dossier"
5. Démarrez la caméra et testez !

---

**✨ Le mode dossier offline est idéal pour un setup rapide et une gestion simple des visages !**