# Importe la classe de configuration qui centralise les paramètres de l'application.
from src.config import Config
# Importe le client API pour communiquer avec Open-Meteo.
from src.api_client import OpenMeteoClient
# Importe les fonctions utilitaires pour valider et formater les données.
from src.utils import validate_meteo_data, format_data_for_storage
# Importe le module json pour manipuler les données au format JSON.
import json
# Importe le module logging pour enregistrer des messages sur l'exécution du script.
import logging

def main():
    """
    Point d'entrée principal du script de collecte.
    Orchestre l'appel, la validation et la sauvegarde (simulée).
    """
    # Configure le système de logging pour afficher les messages de niveau INFO et supérieur.
    logging.basicConfig(level=logging.INFO)
    # Crée un logger spécifique pour le module principal.
    logger = logging.getLogger("Main")

    # 1. Initialisation : Crée une instance du client OpenMeteo.
    client = OpenMeteoClient()
    
    # 2. Collecte : Récupère les coordonnées par défaut depuis la configuration.
    lat = Config.DEFAULT_LAT
    lon = Config.DEFAULT_LON
    
    # Affiche un message d'information pour indiquer le début du processus.
    logger.info(f"Démarrage du processus de collecte pour Lat:{lat}, Lon:{lon}")
    
    # Appelle la méthode get_forecast du client pour récupérer les données météorologiques.
    raw_data = client.get_forecast(lat, lon)

    # 3. Validation : Vérifie si les données brutes ont été reçues et si leur structure est valide.
    if raw_data and validate_meteo_data(raw_data):
        # 4. Transformation : Formate les données pour qu'elles soient prêtes à être stockées.
        processed_data = format_data_for_storage(raw_data)
        
        # 5. Output : Définit le nom du fichier de sortie.
        output_filename = "cyclone_data_output.json"
        try:
            # Ouvre le fichier en mode écriture ("w").
            with open(output_filename, "w") as f:
                # Écrit les données traitées dans le fichier au format JSON, avec une indentation pour la lisibilité.
                json.dump(processed_data, f, indent=4)
            # Affiche un message de succès.
            logger.info(f"Succès : Données sauvegardées dans '{output_filename}'")
            
            # Affiche un aperçu des premières données formatées dans la console.
            print(f"\nAperçu des données ({len(processed_data)} heures récupérées) :")
            print(json.dumps(processed_data[0], indent=2))
            
        except IOError as e:
            # Gère les erreurs potentielles lors de l'écriture du fichier.
            logger.error(f"Erreur d'écriture fichier : {e}")
    else:
        # Si les données sont invalides ou non reçues, affiche une erreur et termine le script.
        logger.error("Processus avorté : Données invalides ou API indisponible.")
        exit(1) # Termine le script avec un code d'erreur.

# Ce bloc vérifie si le script est exécuté directement (et non importé).
if __name__ == "__main__":
    # Appelle la fonction principale pour démarrer le programme.
    main()