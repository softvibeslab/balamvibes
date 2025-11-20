from datetime import datetime
import os
import requests
import calendar

# Test filtering octubre 2025
api_token = os.getenv('GHL_API_TOKEN')
location_id = 'crN2IhAuOBAl7D8324yI'

headers = {
    'Authorization': f'Bearer {api_token}',
    'Version': '2021-07-28',
    'Content-Type': 'application/json'
}

params = {
    'location_id': location_id,
    'status': 'won',
    'limit': 100
}

response = requests.get('https://services.leadconnectorhq.com/opportunities/search', headers=headers, params=params)
data = response.json()
opportunities = data.get('opportunities', [])

# Filtrar octubre 2025
year, month = 2025, 10
first_day = datetime(year, month, 1)
last_day_num = calendar.monthrange(year, month)[1]
last_day = datetime(year, month, last_day_num, 23, 59, 59)

october_sales = []
for opp in opportunities:
    date_str = opp.get('lastStatusChangeAt')
    if date_str:
        date_str = date_str.replace('Z', '').split('.')[0]
        opp_date = datetime.fromisoformat(date_str)
        if first_day <= opp_date <= last_day:
            october_sales.append(opp)

print(f'Ventas en Octubre 2025: {len(october_sales)}')
total_value = sum(opp.get('monetaryValue', 0) for opp in october_sales)
print(f'Valor total: ${total_value:,.2f}')
print(f'Valor total en millones: ${total_value/1000000:.2f}M')

print(f'\nDetalles de las ventas:')
for opp in october_sales:
    print(f'  - {opp["name"]}: ${opp.get("monetaryValue", 0):,.2f} ({opp.get("lastStatusChangeAt")[:10]})')
