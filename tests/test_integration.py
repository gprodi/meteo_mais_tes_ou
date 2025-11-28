import pytest
import requests
import json
from src.api_client import OpenMeteoClient
from src.config import Config
from src.utils import validate_meteo_data, format_data_for_storage

# Mock des données pour éviter d'appeler l'API réelle à chaque test
MOCK_RESPONSE = {
    "latitude": -21.125,
    "longitude": 55.375,
    "hourly": {
        "time": ["2025-11-24T00:00", "2025-11-24T01:00"],
        "temperature_2m": [23.8, 23.5],
        "wind_speed_10m": [10.5, 12.0]
    },
    "hourly_units": {
        "temperature_2m": "°C"
    }
}

class TestIntegration:
    
    @pytest.fixture
    def client(self):
        return OpenMeteoClient()

    def test_api_connection_success(self, requests_mock, client):
        """Teste que le client renvoie un JSON valide sur code 200"""
        requests_mock.get(Config.BASE_URL, json=MOCK_RESPONSE, status_code=200)
        
        data = client.get_forecast(-21.1, 55.5)
        assert data is not None
        assert data["latitude"] == -21.125
        assert "hourly" in data

    def test_api_404_error(self, requests_mock, client):
        """Teste la gestion d'erreur 404"""
        requests_mock.get(Config.BASE_URL, status_code=404)
        
        data = client.get_forecast(-21.1, 55.5)
        assert data is None

    def test_validation_logic(self):
        """Teste le validateur de données"""
        assert validate_meteo_data(MOCK_RESPONSE) == True
        assert validate_meteo_data({}) == False
        
        bad_data = MOCK_RESPONSE.copy()
        del bad_data["hourly"]
        assert validate_meteo_data(bad_data) == False

    def test_data_transformation(self):
        """Teste que la transformation 'colonnes vers lignes' fonctionne"""
        records = format_data_for_storage(MOCK_RESPONSE)
        assert len(records) == 2
        assert records[0]["timestamp"] == "2025-11-24T00:00"
        assert records[0]["wind_speed_10m"] == 10.5
        assert records[1]["temperature_2m"] == 23.5