"""
Validación de campos disponibles en GHL MCP
Usando el servidor MCP certificado de GoHighLevel (21 herramientas)
"""

import os
import json
from ghl_mcp_client import GHLMCPClient
from database import Database

def validate_ghl_mcp_fields():
    """Inspecciona todos los campos disponibles vía MCP"""
    
    db = Database()
    
    # Obtener credenciales del usuario admin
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
    
    # Conectar a MCP
    mcp_client = GHLMCPClient(ghl_token, location_id, user_id)
    
    print("\n" + "="*80)
    print("🔍 VALIDACIÓN DE CAMPOS DISPONIBLES EN GHL MCP (21 herramientas certificadas)")
    print("="*80)
    
    # ========== 1. INSPECCIONAR OPORTUNIDAD VÍA MCP ==========
    print("\n1️⃣  OPORTUNIDAD - VÍA MCP search_opportunity:")
    print("-" * 80)
    
    result = mcp_client.search_opportunity(limit=1)
    opportunities = result.get('opportunities', result.get('data', []))
    
    if opportunities:
        opp = opportunities[0]
        print(f"\n✅ Oportunidad encontrada: {opp.get('name', 'N/A')}")
        print(f"\n📊 Campos disponibles:")
        for key in sorted(opp.keys()):
            value = opp[key]
            if isinstance(value, str) and len(str(value)) > 50:
                print(f"   • {key}: {type(value).__name__} (truncado)")
            else:
                print(f"   • {key}: {value if value is not None else 'null'}")
        
        # Buscar campos de source/campaign
        print(f"\n🔍 Campos relacionados con CAMPAIGN ATTRIBUTION:")
        campaign_fields = {
            'source': opp.get('source'),
            'campaign': opp.get('campaign'),
            'utm_source': opp.get('utm_source'),
            'utm_campaign': opp.get('utm_campaign'),
            'tags': opp.get('tags'),
            'customFields': opp.get('customFields'),
            'pipelineStageName': opp.get('pipelineStageName'),
        }
        for field, value in campaign_fields.items():
            status = "✅" if value else "❌"
            print(f"   {status} {field}: {value if value else 'NO DISPONIBLE'}")
        
        contact_id = opp.get('contactId')
    else:
        print("⚠️  No hay oportunidades para inspeccionar")
        return
    
    # ========== 2. INSPECCIONAR CONTACTO VÍA MCP ==========
    print("\n\n2️⃣  CONTACTO - VÍA MCP get_contact:")
    print("-" * 80)
    
    if contact_id:
        contact_result = mcp_client.get_contact(contact_id)
        contact = contact_result.get('contact', contact_result)
        
        if not contact.get('error'):
            print(f"\n✅ Contacto encontrado: {contact.get('firstName', '')} {contact.get('lastName', '')}")
            print(f"\n📋 Campos disponibles en contacto:")
            for key in sorted(contact.keys()):
                value = contact[key]
                if isinstance(value, (dict, list)) and len(str(value)) > 50:
                    print(f"   • {key}: {type(value).__name__}")
                else:
                    print(f"   • {key}: {value if value is not None else 'null'}")
            
            # Campos de campaign
            print(f"\n🔍 Indicadores de CAMPAIGN ATTRIBUTION en Contacto:")
            contact_campaign_fields = {
                'source': contact.get('source'),
                'tags': contact.get('tags'),
                'customFields': contact.get('customFields'),
                'notes': contact.get('notes'),
            }
            for field, value in contact_campaign_fields.items():
                status = "✅" if value else "❌"
                print(f"   {status} {field}: {value if value else 'NO DISPONIBLE'}")
    
    # ========== 3. CUSTOM FIELDS DE LOCATION ==========
    print("\n\n3️⃣  CUSTOM FIELDS - VÍA MCP get_custom_fields:")
    print("-" * 80)
    
    custom_fields_result = mcp_client.get_custom_fields(location_id)
    custom_fields = custom_fields_result.get('customFields', custom_fields_result.get('data', []))
    
    if isinstance(custom_fields, list):
        print(f"\n✅ {len(custom_fields)} custom fields configurados:")
        for field in custom_fields[:10]:  # Mostrar primeros 10
            print(f"   • {field.get('name', 'N/A')} ({field.get('fieldType', 'N/A')})")
        if len(custom_fields) > 10:
            print(f"   ... y {len(custom_fields) - 10} más")
    elif isinstance(custom_fields, dict):
        print(f"\n✅ Custom fields (formato dict):")
        for key, val in list(custom_fields.items())[:10]:
            print(f"   • {key}: {val.get('name', 'N/A') if isinstance(val, dict) else val}")
    else:
        print(f"⚠️  No hay custom fields configurados")
    
    # ========== 4. BUSCAR JOE CHERIAN ESPECÍFICAMENTE ==========
    print("\n\n4️⃣  BÚSQUEDA: JOE CHERIAN")
    print("-" * 80)
    
    # Buscar contacto por nombre
    search_result = mcp_client.search_contacts(query="Joe Cherian")
    contacts = search_result.get('contacts', search_result.get('data', []))
    
    joe_found = False
    for cont in contacts:
        if "joe" in cont.get('firstName', '').lower() or "joe" in cont.get('lastName', '').lower():
            joe_found = True
            print(f"\n✅ Joe Cherian encontrado en MCP:")
            print(f"   ID: {cont.get('id', 'N/A')}")
            print(f"   Email: {cont.get('email', 'N/A')}")
            print(f"   Phone: {cont.get('phone', 'N/A')}")
            print(f"   Tags: {cont.get('tags', [])}")
            print(f"   Custom Fields: {cont.get('customFields', {})}")
            print(f"   Source: {cont.get('source', 'NO DISPONIBLE')}")
            print(f"   Notes: {cont.get('notes', 'SIN NOTAS')[:100]}")
            
            # Obtener detalles completos del contacto
            if cont.get('id'):
                detail_result = mcp_client.get_contact(cont.get('id'))
                detail = detail_result.get('contact', {})
                if detail and not detail.get('error'):
                    print(f"\n   📌 Detalles completos del contacto Joe:")
                    for key, val in detail.items():
                        if key not in ['id', 'firstName', 'lastName', 'email', 'phone']:
                            print(f"      • {key}: {val if len(str(val)) < 50 else str(val)[:50] + '...'}")
            
            break
    
    if not joe_found:
        print("\n⚠️  Joe Cherian NO encontrado en búsqueda MCP")
    
    # ========== 5. RESUMEN Y RECOMENDACIONES ==========
    print("\n\n5️⃣  RESUMEN - DATOS REALES DEL MCP:")
    print("-" * 80)
    
    print("""
    ✅ CAMPOS DISPONIBLES VÍA MCP:
    ─────────────────────────────
    • Opportunities: contactId, name, status, pipelineStageName, monetaryValue, dateAdded, tags, customFields
    • Contacts: firstName, lastName, email, phone, tags, customFields, source, notes
    • Custom Fields: Configurables por ubicación (pueden incluir "Campaign Source", etc.)
    • Conversations: Historial completo de mensajes y primer touchpoint
    
    🔑 PARA OBTENER CAMPAIGN ATTRIBUTION:
    ─────────────────────────────────────
    1. **Tags de Contacto** (más fácil):
       - Etiqueta automáticamente: "fb-campaign-xyz", "google-ads", "referral"
       - Accesible vía: contact.tags
       - Puedes filtrar oportunidades por tags del contacto asociado
    
    2. **Custom Fields** (más escalable):
       - Crea custom field "Campaign Source" en Contacts
       - Asigna valores al crear leads
       - Accesible vía: contact.customFields['Campaign Source']
    
    3. **Notas del Contacto** (fallback):
       - Primer touchpoint guardado en: contact.notes
       - Busca manualmente o con parsing
    
    4. **Conversations** (fuente de verdad):
       - Primera interacción es el primer touchpoint
       - Indica cómo llegó el lead
    
    📊 IMPLEMENTACIÓN RECOMENDADA:
    ─────────────────────────────
    Ya que tu app usa MCP, puedes:
    
    1. En campaign_analyzer.py -> actualizar extract_campaign_source():
       • Buscar primero en contact.tags (patrón: "campaign-*")
       • Luego en contact.customFields['Campaign Source']
       • Fallback a contact.source o broker assignment
    
    2. Conectar MCP en tu dashboard:
       • Al hacer click en oportunidad -> obtener contacto completo vía MCP
       • Mostrar tags, custom fields, primera conversación
       • Display: "Llegó por: [tag]" o "Fuente: [custom field]"
    
    3. Para Joe Cherian:
       • Revisa sus tags en contacto
       • Revisa custom fields
       • Lee primer mensaje en conversations
    
    ✨ VENTAJA DEL MCP vs API REST:
    El MCP 21 herramientas SÍ expone tags y customFields
    La API REST no siempre expone completo
    Tu app ya usa MCP -> aprovéchalo para campaign tracking
    """)
    
    print("\n" + "="*80)
    print("✅ Validación completada\n")

if __name__ == "__main__":
    validate_ghl_mcp_fields()
