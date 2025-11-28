# Importe des types pour l'annotation de type, ce qui rend le code plus lisible et vérifiable.
from typing import Dict, Any, List
# Importe le module de logging pour enregistrer des messages d'information, d'avertissement ou d'erreur.
import logging

# Crée un logger spécifique pour ce module. Le nom '__name__' utilise le nom du fichier (utils).
logger = logging.getLogger(__name__)

def validate_meteo_data(data: Dict[str, Any]) -> bool:
    """
    Valide que la réponse de l'API contient les structures critiques attendues.
    """
    # Vérifie si le dictionnaire de données est vide ou None.
    if not data:
        # Si c'est le cas, enregistre un avertissement et retourne False.
        logger.warning("Validation échouée : Données vides.")
        return False

    # Définit une liste des clés de premier niveau qui doivent être présentes dans les données.
    required_keys = ["latitude", "longitude", "hourly", "hourly_units"]
    
    # Boucle sur chaque clé requise.
    for key in required_keys:
        # Vérifie si la clé n'est pas dans le dictionnaire de données.
        if key not in data:
            # Si une clé manque, enregistre une erreur et retourne False.
            logger.error(f"Validation échouée : Clé manquante '{key}'.")
            return False

    # Récupère le dictionnaire 'hourly' des données. Utilise .get() pour éviter une erreur si 'hourly' n'existe pas.
    hourly_data = data.get("hourly", {})
    # Vérifie si la liste 'time' dans 'hourly' est absente ou vide.
    if not hourly_data.get("time") or len(hourly_data["time"]) == 0:
        # Si c'est le cas, les données horaires sont inutilisables. Enregistre une erreur et retourne False.
        logger.error("Validation échouée : Pas de données temporelles.")
        return False
        
    # Si toutes les vérifications passent, les données sont considérées comme valides.
    return True

def format_data_for_storage(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Transforme la structure en colonnes (JSON API) en liste de lignes (Records)
    plus facile à insérer en Base de Données (ex: PostgreSQL/InfluxDB).
    """
    # Avant de formater, valide les données. Si elles sont invalides, retourne une liste vide.
    if not validate_meteo_data(data):
        return []

    # Extrait le dictionnaire 'hourly' et la liste des temps.
    hourly = data["hourly"]
    times = hourly["time"]
    # Initialise une liste vide pour stocker les enregistrements formatés.
    records = []

    # Crée une liste de toutes les clés de mesure dans 'hourly' (en excluant 'time').
    keys = [k for k in hourly.keys() if k != "time"]

    # Boucle sur chaque instant 't' (en utilisant l'index 'i').
    for i in range(len(times)):
        # Crée un dictionnaire de base pour cet enregistrement avec les métadonnées.
        record = {
            "timestamp": times[i], # L'horodatage de la mesure.
            "latitude": data["latitude"], # La latitude, commune à tous les enregistrements.
            "longitude": data["longitude"], # La longitude.
            "elevation": data.get("elevation") # L'élévation (utilise .get() car elle pourrait ne pas être présente).
        }
        # Boucle sur chaque clé de mesure (température, vent, etc.).
        for key in keys:
            # Ajoute la valeur de la mesure pour l'instant 'i' à l'enregistrement.
            record[key] = hourly[key][i]
        
        # Ajoute l'enregistrement complet à la liste des enregistrements.
        records.append(record)

    # Enregistre un message d'information avec le nombre d'enregistrements créés.
    logger.info(f"{len(records)} enregistrements formatés prêts pour le stockage.")
    # Retourne la liste des enregistrements formatés.
    return records