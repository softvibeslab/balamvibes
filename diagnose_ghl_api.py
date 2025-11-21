#!/usr/bin/env python3
"""
Script de diagnóstico para investigar la API de GoHighLevel
Propósito: Entender por qué los datos no coinciden con GHL
"""
import requests
import json
from database import Database

def diagnose_ghl_api():
    """Investiga la estructura real de la API de GHL"""
    
    # Obtener credenciales de admin.selvadentro desde la base de datos
    db = Database()
    admin_user = db.authenticate_user("admin.selvadentro", "admin2025")
    
    if not admin_user:
        print("❌ No se pudo autenticar admin.selvadentro")
        return
    
    api_token = admin_user['ghl_api_token']
    location_id = admin_user['ghl_location_id']
    
    headers = {
        "Authorization": f"Bearer {api_token}",
        "Version": "2021-07-28",
        "Content-Type": "application/json"
    }
    
    print("="*80)
    print("🔍 DIAGNÓSTICO DE API GOHIGHLEVEL")
    print("="*80)
    
    # 1. Obtener información de pipelines
    print("\n📋 PASO 1: Obteniendo pipelines...")
    pipelines_url = "https://services.leadconnectorhq.com/opportunities/pipelines"
    try:
        response = requests.get(pipelines_url, headers=headers, params={"locationId": location_id})
        response.raise_for_status()
        pipelines_data = response.json()
        
        print(f"✅ Respuesta de pipelines recibida")
        print(f"📊 Estructura: {json.dumps(pipelines_data, indent=2)[:500]}...")
        
        # Buscar el pipeline "Selvadentro - Pipeline de Ventas"
        if 'pipelines' in pipelines_data:
            for pipeline in pipelines_data['pipelines']:
                print(f"\n  Pipeline: {pipeline.get('name')}")
                print(f"    ID: {pipeline.get('id')}")
                if 'stages' in pipeline:
                    print(f"    Etapas: {len(pipeline['stages'])}")
                    for stage in pipeline['stages']:
                        print(f"      - {stage.get('name')} (ID: {stage.get('id')})")
        
    except Exception as e:
        print(f"❌ Error obteniendo pipelines: {e}")
    
    # 2. Probar búsqueda de oportunidades con diferentes parámetros
    print("\n\n🔎 PASO 2: Probando búsqueda de oportunidades...")
    
    # ID de Mafer Cienfuegos
    mafer_user_id = "jVFCuWoAZEFJ7x85sJTz"
    
    test_cases = [
        {
            "name": "Sin filtros (limit 50)",
            "params": {"location_id": location_id, "limit": 50, "assigned_to": mafer_user_id}
        },
        {
            "name": "Sin filtros (limit 100)",
            "params": {"location_id": location_id, "limit": 100, "assigned_to": mafer_user_id}
        },
        {
            "name": "Sin assigned_to (todas del location)",
            "params": {"location_id": location_id, "limit": 100}
        }
    ]
    
    for test in test_cases:
        print(f"\n  🧪 Prueba: {test['name']}")
        print(f"     Parámetros: {test['params']}")
        
        try:
            response = requests.get(
                "https://services.leadconnectorhq.com/opportunities/search",
                headers=headers,
                params=test['params'],
                timeout=15
            )
            response.raise_for_status()
            data = response.json()
            
            # Analizar estructura de respuesta
            print(f"     ✅ Status: {response.status_code}")
            print(f"     📊 Claves en respuesta: {list(data.keys())}")
            
            # Extraer oportunidades
            opps = data.get('opportunities', data.get('data', []))
            print(f"     📈 Oportunidades obtenidas: {len(opps)}")
            
            # Verificar si hay paginación
            if 'meta' in data:
                print(f"     📄 Meta info (paginación): {data['meta']}")
            if 'nextPageUrl' in data:
                print(f"     ➡️  Siguiente página: {data['nextPageUrl']}")
            if 'total' in data:
                print(f"     🎯 Total disponible: {data['total']}")
            
            # Mostrar muestra de 3 oportunidades
            if opps:
                print(f"\n     📋 Muestra de 3 oportunidades:")
                for i, opp in enumerate(opps[:3]):
                    print(f"\n       Opp #{i+1}:")
                    print(f"         Nombre: {opp.get('name', 'N/A')}")
                    print(f"         ID: {opp.get('id', 'N/A')}")
                    print(f"         Status: {opp.get('status', 'N/A')}")
                    print(f"         Pipeline ID: {opp.get('pipelineId', 'N/A')}")
                    print(f"         Pipeline Stage ID: {opp.get('pipelineStageId', 'N/A')}")
                    print(f"         Monetary Value: {opp.get('monetaryValue', 'N/A')}")
                    print(f"         Assigned To: {opp.get('assignedTo', 'N/A')}")
                    print(f"         Contact ID: {opp.get('contactId', 'N/A')}")
                    
        except Exception as e:
            print(f"     ❌ Error: {e}")
    
    # 3. Probar búsqueda de contactos para entender diferencia con opportunities
    print("\n\n👥 PASO 3: Probando búsqueda de CONTACTOS (leads)...")
    try:
        response = requests.get(
            "https://services.leadconnectorhq.com/contacts/",
            headers=headers,
            params={"locationId": location_id, "limit": 50},
            timeout=15
        )
        response.raise_for_status()
        contacts_data = response.json()
        
        contacts = contacts_data.get('contacts', [])
        print(f"✅ Contactos obtenidos: {len(contacts)}")
        print(f"📊 Claves en respuesta: {list(contacts_data.keys())}")
        
        if 'meta' in contacts_data:
            print(f"📄 Meta info: {contacts_data['meta']}")
        
        # Contar contactos asignados a Mafer
        mafer_contacts = [c for c in contacts if c.get('assignedTo') == mafer_user_id]
        print(f"👤 Contactos asignados a Mafer: {len(mafer_contacts)}")
        
    except Exception as e:
        print(f"❌ Error obteniendo contactos: {e}")
    
    print("\n" + "="*80)
    print("✅ DIAGNÓSTICO COMPLETADO")
    print("="*80)

if __name__ == "__main__":
    diagnose_ghl_api()
