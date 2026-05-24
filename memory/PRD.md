# PRD - Application d'Évaluation de Style Vestimentaire

## Vue d'ensemble
Application mobile permettant aux utilisateurs d'évaluer leur style vestimentaire en cataloguant leurs vêtements associés à leurs marques.

## Fonctionnalités Implémentées

### 1. Authentification
- Inscription utilisateur (email, mot de passe, nom)
- Connexion utilisateur  
- Gestion de session avec JWT
- Protection des routes avec authentification

### 2. Gestion des Marques
- **Liste de marques prédéfinies**: 23 marques populaires (Zara, H&M, Nike, Adidas, etc.)
- **Ajout de marques personnalisées**: Les utilisateurs peuvent ajouter leurs propres marques
- **Validation anti-doublons**: Normalisation des noms pour éviter les doublons (minuscules, trim)
- Toutes les marques sont automatiquement approuvées pour le MVP

### 3. Catalogue de Vêtements
- **Ajout de vêtements** via:
  - Photo depuis la caméra
  - Photo depuis la galerie
- **Champs pour chaque vêtement**:
  - Nom du vêtement
  - Marque (sélection depuis liste)
  - Style (Casual, Formel, Sportif, Streetwear, Chic, Décontracté)
  - Note de 1 à 10 (étoiles cliquables)
  - Photo (stockée en base64)
- **Liste des vêtements**: Vue en grille 2 colonnes avec photo, nom, marque, style et note
- **Édition/Suppression**: Modification et suppression de vêtements

### 4. Gestion des Tenues
- **Création de tenues** en combinant plusieurs vêtements
- **Notation des tenues** (1 à 10)
- **Association de style** à chaque tenue
- **Visualisation**: Liste avec détails des vêtements inclus

### 5. Statistiques
**Par Marque:**
- Nombre de vêtements par marque
- Note moyenne par marque
- Classement des marques

**Par Style:**
- Nombre de vêtements par style
- Nombre de tenues par style  
- Note moyenne des vêtements par style
- Note moyenne des tenues par style

### 6. Profil Utilisateur
- Affichage des informations utilisateur
- Déconnexion

## Stack Technique

### Backend
- **Framework**: FastAPI (Python)
- **Base de données**: MongoDB
- **Authentification**: JWT avec bcrypt
- **Stockage images**: Base64

### Frontend
- **Framework**: Expo (React Native)
- **Navigation**: Expo Router avec Tab Navigation
- **État global**: Context API (AuthContext)
- **Caméra/Photos**: expo-image-picker, expo-camera
- **Icônes**: @expo/vector-icons (Ionicons)

### API Endpoints

**Auth:**
- POST /api/auth/register
- POST /api/auth/login

**Brands:**
- GET /api/brands
- POST /api/brands

**Clothes:**
- GET /api/clothes
- POST /api/clothes
- GET /api/clothes/{id}
- PUT /api/clothes/{id}
- DELETE /api/clothes/{id}

**Outfits:**
- GET /api/outfits
- POST /api/outfits
- PUT /api/outfits/{id}
- DELETE /api/outfits/{id}

**Stats:**
- GET /api/stats/brands
- GET /api/stats/styles

## Structure de la Base de Données

### Collections MongoDB

**users:**
```
{
  _id: ObjectId
  email: string
  password: string (hashed)
  name: string
  created_at: datetime
}
```

**brands:**
```
{
  _id: ObjectId
  name: string
  normalized_name: string
  status: "approved" | "pending"
  created_by: string
  created_at: datetime
}
```

**clothes:**
```
{
  _id: ObjectId
  user_id: string
  name: string
  brand_id: string
  style: string
  rating: number (1-10)
  photo_base64: string
  created_at: datetime
}
```

**outfits:**
```
{
  _id: ObjectId
  user_id: string
  name: string
  clothes_ids: string[]
  rating: number (1-10)
  style: string
  created_at: datetime
}
```

## Navigation Mobile

### Structure d'onglets (Tabs)
1. **Catalogue** (icône: shirt)
   - Liste des vêtements
   - Bouton FAB pour ajouter

2. **Tenues** (icône: layers)
   - Liste des tenues créées

3. **Statistiques** (icône: bar-chart)
   - Onglet: Par Marque
   - Onglet: Par Style

4. **Profil** (icône: person)
   - Informations utilisateur
   - Déconnexion

### Écrans additionnels
- **/add-clothes**: Formulaire d'ajout de vêtement
- **/(auth)/login**: Connexion
- **/(auth)/register**: Inscription

## Permissions Requises

### iOS (infoPlist)
- NSCameraUsageDescription: "Prenez des photos de vos vêtements"
- NSPhotoLibraryUsageDescription: "Choisissez des photos depuis votre galerie"

### Android (permissions)
- CAMERA
- READ_MEDIA_IMAGES
- READ_EXTERNAL_STORAGE
- WRITE_EXTERNAL_STORAGE

## État Actuel
✅ Backend complet et testé (13/13 tests passés)
✅ Frontend complet avec tous les écrans
✅ Authentification fonctionnelle
✅ Gestion des marques avec validation
✅ Catalogue de vêtements avec photos
✅ Système de tenues
✅ Statistiques détaillées
✅ UI/UX mobile-first

## Prochaines Étapes Potentielles
- Création de tenues depuis l'interface
- Écrans de détail pour vêtements individuels
- Filtres et recherche dans le catalogue
- Partage social des tenues
- Recommandations basées sur les notes
- Export des statistiques
