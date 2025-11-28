# Importe la bibliothèque requests pour effectuer des requêtes HTTP.
import requests
# Importe HTTPAdapter pour monter des stratégies de transport spécifiques (comme les retries) sur une session.
from requests.adapters import HTTPAdapter
# Importe la classe Retry pour définir une stratégie de nouvelles tentatives.
from urllib3.util.retry import Retry
# Importe le module de logging pour enregistrer des informations et des erreurs.
import logging
# Importe des types pour l'annotation, améliorant la lisibilité et la robustesse du code.
from typing import Dict, Any, Optional
# Importe la classe de configuration pour accéder aux paramètres centralisés.
from src.config import Config

# Configure le logging de base avec un format standardisé.
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
# Crée un logger spécifique pour ce module.
logger = logging.getLogger(__name__)

class OpenMeteoClient:
    """
    Client robuste pour interagir avec l'API Open-Meteo.
    Intègre la gestion des sessions, des retries et des timeouts.
    """

    def __init__(self):
        # Récupère l'URL de base de l'API depuis la configuration.
        self.base_url = Config.BASE_URL
        # Crée une session requests persistante avec une stratégie de retry.
        self.session = self._create_retry_session()

    def _create_retry_session(self) -> requests.Session:
        """
        Configure une session requests avec une stratégie de 'backoff' exponentiel.
        Ceci permet de gérer les micro-coupures réseau ou les surcharges temporaires de l'API.
        """
        # Crée une nouvelle instance de Session.
        session = requests.Session()
        # Définit la stratégie de retry.
        retries = Retry(
            total=Config.MAX_RETRIES,  # Nombre total de nouvelles tentatives.
            backoff_factor=1,  # Facteur d'attente exponentiel (1s, 2s, 4s...).
            status_forcelist=[429, 500, 502, 503, 504], # Liste des codes de statut HTTP qui déclencheront une nouvelle tentative.
            allowed_methods=["GET"]  # Ne réessaye que pour les requêtes GET.
        )
        # Crée un adaptateur HTTP avec cette stratégie de retry.
        adapter = HTTPAdapter(max_retries=retries)
        # Monte cet adaptateur pour les URL commençant par "https://" et "http://".
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        # Retourne la session configurée.
        return session

    def get_forecast(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Récupère les prévisions horaires pour une position donnée.
        
        Args:
            lat (float): Latitude
            lon (float): Longitude
            
        Returns:
            Optional[Dict]: Données JSON si succès, None sinon.
        """
        # Construit le dictionnaire de paramètres pour la requête API.
        params = {
            "latitude": lat,  # Latitude du point demandé.
            "longitude": lon, # Longitude du point demandé.
            "hourly": ",".join(Config.METEO_PARAMS), # Liste des variables météo horaires, jointe par des virgules.
            "models": Config.PREFERRED_MODELS, # Modèles de prévision préférés.
            "timezone": "auto" # Détection automatique du fuseau horaire.
        }

        try:
            # Log l'appel API.
            logger.info(f"Appel API Open-Meteo pour Lat:{lat}, Lon:{lon}...")
            # Effectue la requête GET en utilisant la session configurée.
            response = self.session.get(
                self.base_url,
                params=params,
                timeout=Config.TIMEOUT # Définit un temps mort pour la requête.
            )
            # Lève une exception HTTPError si la réponse a un code d'erreur (4xx ou 5xx).
            response.raise_for_status()
            
            # Convertit la réponse en JSON.
            data = response.json()
            # Log le succès de la récupération.
            logger.info("Données récupérées avec succès.")
            # Retourne les données.
            return data

        except requests.exceptions.HTTPError as e:
            # Gère les erreurs HTTP (ex: 404 Not Found, 500 Internal Server Error).
            logger.error(f"Erreur HTTP: {e.response.status_code} - {e.response.text}")
        except requests.exceptions.ConnectionError:
            # Gère les erreurs de connexion (ex: pas de réseau).
            logger.error("Erreur de connexion : Impossible d'atteindre le serveur Open-Meteo.")
        except requests.exceptions.Timeout:
            # Gère les erreurs de timeout (la requête a pris trop de temps).
            logger.error("Erreur Timeout : La requête a pris trop de temps.")
        except Exception as e:
            # Gère toutes les autres exceptions inattendues.
            logger.error(f"Erreur inattendue : {str(e)}")
            
        # Retourne None en cas d'échec de la requête.
        return None