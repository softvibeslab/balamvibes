import os
import requests
import json

# Obtener token de GHL
api_token = os.getenv("GHL_API_TOKEN")
location_id = "crN2IhAuOBAl7D8324yI"

headers = {
    "Authorization": f"Bearer {api_token}",
    "Version": "2021-07-28",
    "Content-Type": "application/json"
}

# Buscar oportunidades ganadas
params = {
    "location_id": location_id,
    "status": "won",
    "limit": 5
}

url = "https://services.leadconnectorhq.com/opportunities/search"
response = requests.get(url, headers=headers, params=params)

print("Status Code:", response.status_code)
print("\nResponse JSON:")
data = response.json()
print(json.dumps(data, indent=2))

# Si hay oportunidades, mostrar los campos del primer resultado
if 'opportunities' in data and len(data['opportunities']) > 0:
    print("\n" + "="*80)
    print("CAMPOS DE LA PRIMERA OPORTUNIDAD GANADA:")
    print("="*80)
    first_opp = data['opportunities'][0]
    for key, value in first_opp.items():
        print(f"{key}: {value}")
elif 'data' in data and len(data['data']) > 0:
    print("\n" + "="*80)
    print("CAMPOS DE LA PRIMERA OPORTUNIDAD GANADA:")
    print("="*80)
    first_opp = data['data'][0]
    for key, value in first_opp.items():
        print(f"{key}: {value}")
