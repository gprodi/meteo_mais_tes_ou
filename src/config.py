# Importe le module 'os' pour interagir avec le système d'exploitation, notamment pour accéder aux variables d'environnement.
import os
# Importe la fonction 'load_dotenv' de la bibliothèque 'python-dotenv' pour charger les variables d'un fichier .env.
from dotenv import load_dotenv

# Exécute la fonction pour charger les variables d'environnement définies dans un fichier .env dans l'environnement du script.
load_dotenv()

class Config:
    """
    Classe de configuration centralisée pour l'application.
    Récupère les variables d'environnement et définit des valeurs par défaut si elles ne sont pas trouvées.
    """
    
    # URL de base de l'API Open-Meteo. Utilise la variable d'environnement "OPEN_METEO_URL" ou une valeur par défaut.
    BASE_URL = os.getenv("OPEN_METEO_URL", "https://api.open-meteo.com/v1/forecast")
    
    # Latitude par défaut (La Réunion). os.getenv retourne une chaîne, donc on la convertit en float.
    DEFAULT_LAT = float(os.getenv("DEFAULT_LAT", -21.1151))
    # Longitude par défaut (La Réunion).
    DEFAULT_LON = float(os.getenv("DEFAULT_LON", 55.5364))
    
    # Délai d'attente (timeout) pour les requêtes API en secondes. Converti en entier.
    TIMEOUT = int(os.getenv("API_TIMEOUT", 10))
    # Nombre maximum de nouvelles tentatives en cas d'échec de la requête. Converti en entier.
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))

    # Liste des paramètres météorologiques à demander à l'API.
    METEO_PARAMS = [
        "temperature_2m",      # Température à 2 mètres du sol.
        "precipitation",       # Précipitations (pluie, neige, etc.).
        "pressure_msl",        # Pression au niveau de la mer, cruciale pour les dépressions et cyclones.
        "wind_speed_10m",      # Vitesse moyenne du vent à 10 mètres.
        "wind_direction_10m",  # Direction du vent à 10 mètres.
        "wind_gusts_10m",      # Rafales de vent à 10 mètres, important pour la dangerosité.
        "weather_code"         # Code décrivant le temps (ensoleillé, nuageux, pluvieux...).
    ]

    # Modèles météorologiques à utiliser. "best_match" laisse Open-Meteo choisir le meilleur modèle pour la localisation.
    # "gfs_global" est ajouté comme alternative, car il est bon pour la couverture océanique globale.
    PREFERRED_MODELS = "best_match,gfs_global"