# Historique des Prompts - Développement Module API

Ce document recense la stratégie de prompting utilisée pour générer et affiner le module d'intégration.

## 1. Prompt "Maître" (Initialisation et Architecture)

Ce prompt a été conçu pour initier la structure du projet avec un LLM, en intégrant les contraintes du cahier des charges.

> **Rôle** : Tu es un Senior Python Backend Developer spécialisé dans le traitement de données météorologiques.
> 
> **Contexte** : Nous développons un système de surveillance cyclonique pour la zone Océan Indien. Nous avons besoin d'un module d'ingestion de données robuste.
> 
> **Tâche** : Génère un projet Python structuré pour collecter des données depuis l'API Open-Meteo.
> 
> **Données d'entrée** :
> *   API : `https://api.open-meteo.com/v1/forecast`
> *   Paramètres clés identifiés : `wind_speed_10m`, `wind_gusts_10m`, `pressure_msl`, `precipitation`.
> *   Modèles : Utiliser `gfs_global` et `best_match`.
> 
> **Exigences Techniques** :
> *   **Architecture** : Séparation claire (`config.py`, `api_client.py`, `utils.py`, `main.py`).
> *   **Robustesse** : Le client API doit utiliser `requests.Session` avec une stratégie de Retry (Backoff exponentiel) pour gérer les instabilités réseau.
> *   **Sécurité** : Aucune URL ou clé en dur, utiliser `python-dotenv`.
> *   **Validation** : Une fonction doit vérifier que les JSON reçus contiennent bien les champs "hourly" et les coordonnées.
> *   **Tests** : Fournir un fichier de test `pytest` qui mocke les appels API (ne pas appeler l'API réelle pendant les tests).
> 
> **Livrable** : Fournir le code complet dans des blocs séparés pour chaque fichier, prêt au copier-coller.

## 2. Prompt d'Itération (Validation et Transformation)

Utilisé pour affiner la fonction de transformation des données (passage de colonnes API à lignes DB).

> **Contexte** : L'API Open-Meteo renvoie les données temporelles sous forme de listes indépendantes (format orienté colonnes : `{"time": [t1, t2], "temp": [v1, v2]}`).
>
> **Tâche** : Écris une fonction utilitaire Python `format_data_for_storage(data)` qui transforme ce dictionnaire en une liste d'objets plats (format orienté lignes/records), plus adaptée à une insertion en base de données SQL ou NoSQL.
>
> **Contrainte** : La fonction doit gérer dynamiquement les clés présentes dans `hourly` sans qu'on ait besoin de les hardcoder, pour faciliter l'ajout futur de nouvelles variables météo.

## 3. Prompt de Documentation (README)

Pour générer une documentation professionnelle.

> **Tâche** : Rédige un `README.md` technique pour ce module.
>
> **Sections requises** :
> *   Description du module (focus suivi cyclonique).
> *   Schéma Mermaid JS simple montrant le flux (Config -> API -> Validation -> JSON).
> *   Instructions d'installation (`pip install`, `.env`).
> *   Exemple de commande pour lancer les tests.