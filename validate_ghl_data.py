"""
Validación de campos disponibles en GHL API
Identifica qué datos están disponibles vs qué falta para campaign attribution
"""

import os
import json
from ghl_client_factory import GHLClientFactory
from database import Database

def validate_ghl_opportunity_fields():
    """Inspecciona todos los campos disponibles en una oportunidad de GHL"""
    
    db = Database()
    
    # Obtener credenciales de usuario admin para validación
    admin_user = db.get_user("admin")
    if not admin_user:
        print("❌ Usuario admin no encontrado")
        return
    
    ghl_token = admin_user.get('ghl_api_token')
    location_id = admin_user.get('ghl_location_id')
    user_id = admin_user.get('ghl_user_id')
    
    if not all([ghl_token, location_id, user_id]):
        print("❌ Credenciales incompletas")
        return
    
    # Conectar a GHL
    factory = GHLClientFactory(ghl_token, location_id, user_id)
    ghl_client = factory.get_client("rest")
    
    print("\n" + "="*70)
    print("🔍 VALIDACIÓN DE CAMPOS EN GHL API")
    print("="*70)
    
    # ========== 1. INSPECCIONAR OPORTUNIDADES ==========
    print("\n1️⃣  OPPORTUNITY FIELDS:")
    print("-" * 70)
    
    result = ghl_client.search_opportunities_paginated(limit=5, max_results_per_user=5)
    opportunities = result.get('opportunities', [])
    
    if opportunities:
        opp = opportunities[0]
        print(f"\n📊 Campos disponibles en oportunidad:")
        print(json.dumps(opp, indent=2, default=str)[:1000] + "...")
        
        print(f"\n✅ Campos encontrados:")
        for key in sorted(opp.keys()):
            print(f"   • {key}: {type(opp[key]).__name__}")
        
        print(f"\n⚠️  Campos FALTANTES para campaign tracking:")
        missing_fields = [
            "source", "campaign", "utm_source", "utm_campaign", 
            "utm_medium", "utm_content", "facebook_ad_id", "google_ad_id"
        ]
        for field in missing_fields:
            if field not in opp:
                print(f"   ❌ {field}")
        
        print(f"\n📌 Custom fields en esta oportunidad:")
        custom = opp.get('customFields', {})
        if isinstance(custom, dict):
            for key, val in custom.items():
                print(f"   • {key}: {val}")
        else:
            print(f"   (Formato: {type(custom).__name__}) - {custom}")
    else:
        print("⚠️  No hay oportunidades para inspeccionar")
    
    # ========== 2. INSPECCIONAR CONTACTOS ==========
    print("\n\n2️⃣  CONTACT FIELDS:")
    print("-" * 70)
    
    if opportunities and opportunities[0].get('contactId'):
        contact_id = opportunities[0].get('contactId')
        contact_result = ghl_client.get_contact(contact_id)
        contact = contact_result.get('contact', {})
        
        print(f"\n📋 Campos disponibles en contacto:")
        print(f"\n✅ Campos encontrados:")
        for key in sorted(contact.keys()):
            print(f"   • {key}: {type(contact[key]).__name__}")
        
        print(f"\n📌 Tags en contacto:")
        tags = contact.get('tags', [])
        if tags:
            for tag in tags:
                print(f"   • {tag}")
        else:
            print("   (Sin tags)")
        
        print(f"\n📌 Custom fields en contacto:")
        contact_custom = contact.get('customFields', {})
        if isinstance(contact_custom, dict):
            for key, val in contact_custom.items():
                print(f"   • {key}: {val}")
        else:
            print(f"   (Sin custom fields)")
    
    # ========== 3. BUSCAR JOE CHERIAN ==========
    print("\n\n3️⃣  BÚSQUEDA: JOE CHERIAN")
    print("-" * 70)
    
    # Buscar en las oportunidades descargadas
    joe_found = False
    for opp in opportunities:
        if "joe" in opp.get('contactName', '').lower():
            joe_found = True
            print(f"\n✅ Encontrado: {opp.get('name', 'N/A')}")
            print(f"   Contacto: {opp.get('contactName', 'N/A')}")
            print(f"   Valor: ${float(opp.get('monetaryValue', 0) or 0):,.2f}")
            print(f"   Estado: {opp.get('status', 'N/A')}")
            print(f"   Pipeline Stage: {opp.get('pipelineStageName', 'N/A')}")
            print(f"   Broker: {opp.get('assignedUserName', 'N/A')}")
            print(f"   Fecha creación: {opp.get('dateAdded', 'N/A')}")
            
            # Buscar source/campaign
            print(f"\n   📌 Indicadores de Fuente:")
            print(f"   • source: {opp.get('source', '❌ NO DISPONIBLE')}")
            print(f"   • tags: {opp.get('tags', []) or '❌ SIN TAGS'}")
            
            if opp.get('customFields'):
                print(f"   • Custom fields: {opp.get('customFields', {})}")
            
            break
    
    if not joe_found:
        print("\n⚠️  Joe Cherian no encontrado en primeras 5 oportunidades")
        print("    (La búsqueda es limitada - revisar GHL directamente para confirmación)")
    
    # ========== 4. RESUMEN Y RECOMENDACIONES ==========
    print("\n\n4️⃣  RESUMEN Y RECOMENDACIONES:")
    print("-" * 70)
    
    print("""
    ❌ LIMITACIÓN IDENTIFICADA:
    GHL API NO expone campos de campaign attribution por defecto.
    Esto es limitación del servidor MCP de GHL, no del cliente.
    
    ✅ SOLUCIONES DISPONIBLES:
    
    1. **Usar Custom Fields** (Recomendado):
       - Ve a GHL → Settings → Contacts → Custom Fields
       - Crea custom field: "Campaign Source" (tipo texto)
       - Asigna valor al crear leads: "facebook-campaign-xyz", "google-ads", etc.
       - Luego accesible vía API en contact.customFields
    
    2. **Usar Tags**:
       - Etiqueta automáticamente: "fb-campaign-1", "gads-search"
       - Tags disponible en: opportunity.tags y contact.tags
    
    3. **Usar Notas del Contacto**:
       - Guarda primer touchpoint en notas
       - Accesible vía conversation history
    
    4. **Google Analytics 4** (Para web):
       - UTM tracking está en GA4, no en GHL
       - Integra GA4 para completar el cuadro de campaign attribution
    
    📊 PRÓXIMOS PASOS PARA RESOLVER:
    1. Revisa el perfil de Joe Cherian en GHL directamente
    2. Busca en "Custom Fields" o "Tags"
    3. Si no tiene source registrado, implementa tagging automático en flujos
    4. Configura custom field "Campaign Source" en todos los contactos futuros
    """)
    
    print("\n" + "="*70)
    print("✅ Validación completada\n")

if __name__ == "__main__":
    validate_ghl_opportunity_fields()
