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
