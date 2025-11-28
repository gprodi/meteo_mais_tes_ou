# Module d'Intégration API Open-Meteo - Surveillance Cyclonique OI

Ce module Python assure la collecte automatisée, la validation et la normalisation des données météorologiques via l'API Open-Meteo. Il est conçu pour être la brique d'entrée d'un système de surveillance cyclonique pour la zone Océan Indien.

## Fonctionnalités Clés

*   **Appels API Robustes** : Gestion automatique des réessais (retries) et des délais d'attente (timeouts) via `urllib3` et `requests`.
*   **Données Cycloniques** : Extraction des vents (10m), rafales, pression atmosphérique (MSL) et précipitations.
*   **Validation de Schéma** : Vérification de l'intégrité des données reçues avant traitement.
*   **Transformation de Données** : Conversion du format "colonnes" (API) vers un format "lignes" (Base de données).
*   **Configuration Sécurisée** : Utilisation de variables d'environnement (`.env`) pour ne pas exposer de secrets.

## Architecture Détaillée

Le module suit le principe de séparation des responsabilités (Separation of Concerns).

### Diagramme de Flux de Données

```mermaid
sequenceDiagram
    participant Main as Orchestrateur (main.py)
    participant Config as Configuration (config.py)
    participant Client as Client API (api_client.py)
    participant API as Open-Meteo (Internet)
    participant Utils as Traitement (utils.py)
    participant FS as Stockage (Fichier/DB)

    Main->>Config: 1. Charger Lat/Lon & Paramètres
    Main->>Client: 2. Demander prévisions (get_forecast)
    Client->>API: 3. Requête HTTP GET (avec Retries)
    alt Succès
        API-->>Client: Réponse JSON 200 OK
        Client-->>Main: Données Brutes
    else Echec
        API-->>Client: Erreur / Timeout
        Client-->>Main: Retourne None
    end

    opt Si Données Reçues
        Main->>Utils: 4. Valider la structure (validate_meteo_data)
        Utils-->>Main: Valide (True/False)
        
        Main->>Utils: 5. Transformer format (format_data_for_storage)
        Note right of Utils: Convertit Colonnes -> Lignes
        Utils-->>Main: Liste d'objets nettoyée
        
        Main->>FS: 6. Sauvegarder (JSON/SQL)
    end
```

### Rôle des Fichiers

| Fichier | Rôle | Description |
|---|---|---|
| `src/config.py` | **Configuration** | Charge les variables d'environnement (`.env`). Définit les constantes (URL, Timeout) et les paramètres météo critiques (vent, pression). |
| `src/api_client.py` | **Transport** | Gère la connexion HTTP. Il contient la logique de Retry (réessayer si coupure internet) et capture les erreurs réseaux (Timeout, 404, 500). |
| `src/utils.py` | **Logique Métier** | Contient deux fonctions pures : <br> 1. `validate_meteo_data` : Vérifie que le JSON n'est pas corrompu. <br> 2. `format_data_for_storage` : Pivote les données pour les rendre compatibles avec une base de données. |
| `main.py` | **Orchestration** | C'est le script exécutable. Il assemble les composants ci-dessus pour exécuter le flux complet de A à Z. |
| `tests/` | **Qualité** | Contient les tests automatisés qui simulent une fausse API pour vérifier que le code réagit bien aux erreurs et aux données valides. |

## Installation

1.  Cloner le dépôt.
2.  Installer les dépendances :
    ```bash
    pip install -r requirements.txt
    ```
3.  Configurer l'environnement :
    ```bash
    cp .env.example .env
    ```
    Modifier `.env` si nécessaire (changer Lat/Lon pour cibler une autre zone de l'OI).

## Utilisation

### Exécution du script de collecte

```bash
python main.py
```
Le résultat sera sauvegardé dans `cyclone_data_output.json` à la racine.

### Exécution des tests

```bash
pytest tests/ -v
```

## Dashboard Interactif

### Présentation

Un dashboard web complet `dashboard.html` permet de visualiser et analyser les données météorologiques et cycloniques de façon intuitive.

### Fonctionnalités Principales

#### 🎯 4 Indicateurs Clés (KPIs)

* **Vitesse Vent (Moy)** : Vitesse moyenne du vent à 10m
* **Rafales Max** : Vitesse maximale des rafales (critère cyclonique crucial)
* **Pression (MSL)** : Pression atmosphérique au niveau de la mer
* **Niveau d'Intensité** : Évaluation du risque cyclonique (NORMAL, MODÉRÉ, ÉLEVÉ, EXTRÊME)

#### 📊 Graphiques en Temps Réel

* **Evolution sur 24h** : Courbe du vent avec mise à l'échelle dynamique
* **Courbe de Pression** : Suivi de la pression MSL pour détecter les systèmes dépressionnaires

#### 🗺️ Carte Interactive (Leaflet)

* Visualisation de la zone géographique analysée
* Marqueur et rayon de zone d'analyse
* Clic sur la carte pour mettre à jour les coordonnées (Lat/Lon)

#### 🔄 Modes d'Analyse Intelligents

* **Mode Prévision** : Pour les dates futures (max 16 jours)
* **Mode Archive** : Pour l'historique (données ERA5 jusqu'à 1945)
* **Mode Temps Actuel** : Pour les données des 5 derniers jours
* Détection automatique du mode selon la date sélectionnée

#### 📁 Chargement de Données

* Téléchargement direct de fichiers JSON (résultats de `main.py`)
* Fallback sur données de démonstration si l'API est indisponible

#### ⚙️ Contrôles Avancés

* Sélecteur de date (illimité : passé, présent, futur)
* Entrées Latitude/Longitude ajustables
* Indicateur de statut en temps réel
* Métadonnées affichées : Type de données, Modèle utilisé, Date d'analyse

### Comment Lancer le Dashboard

#### Option 1 : Ouverture Directe (Recommandée)

```bash
# Sur Windows
start dashboard.html

# Ou sur macOS/Linux
open dashboard.html
```

#### Option 2 : Via VS Code

Clic droit sur `dashboard.html` → "Open with Live Server" (si extension installée)

#### Option 3 : Via un Serveur HTTP Local

```bash
# Avec Python 3
python -m http.server 8000

# Puis ouvrir http://localhost:8000 dans le navigateur
```

### Flux Typique d'Utilisation

1. **Lancer le dashboard** : Ouvrir `dashboard.html` dans un navigateur
2. **Saisir des coordonnées** (optionnel) : Par défaut, zone de l'Océan Indien (`-21.115°, 55.536°`)
3. **Sélectionner une date** : Passé, présent ou futur
4. **Cliquer "Lancer l'analyse"** : Le dashboard requête l'API Open-Meteo
5. **Consulter les résultats** :
   * KPIs mis à jour
   * Graphiques tracés
   * Carte repositionnée
   * Métadonnées affichées

### Bonnes Pratiques

* **Données Locales** : Charger un JSON issu de `main.py` pour des analyses hors-ligne
* **Zones Multiples** : Cliquer sur la carte ou modifier Lat/Lon pour analyser d'autres régions
* **Historique Complet** : L'API Archive permet de remonter à 1945 pour les analyses rétrospectives
