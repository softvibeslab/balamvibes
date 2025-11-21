#!/usr/bin/env python3
"""
Script de verificación: Comprobar que los datos ahora son correctos
"""
import sys
sys.path.insert(0, '/home/runner/workspace')

from database import Database
from app import GHLClient, SELVADENTRO_PIPELINE_ID

def verify_data():
    """Verificar que los datos del pipeline sean correctos"""
    
    # Autenticar como admin
    db = Database()
    admin = db.authenticate_user("admin.selvadentro", "admin2025")
    
    if not admin:
        print("❌ No se pudo autenticar admin")
        return
    
    # Crear cliente GHL
    ghl_client = GHLClient(
        api_token=admin['ghl_api_token'],
        location_id=admin['ghl_location_id'],
        user_id=admin.get('ghl_user_id')
    )
    
    print("="*80)
    print("🔍 VERIFICACIÓN DE DATOS CORREGIDOS")
    print("="*80)
    
    # IDs de los 5 brokers
    broker_ids = {
        "jVFCuWoAZEFJ7x85sJTz": "Mafer Cienfuegos",
        "NbVUWwCOFUA5phlcZpGm": "Mariano Molina",
        "gDXm4rIB6In8qkt5uzJY": "Carlos Méndez",
        "UZa6pmz2KCBTAXgEGXE8": "Gonzalo Caro",
        "vWerQ2MELDsCSFFKxkJQ": "Jaqueline Selvadentro"
    }
    
    print("\n📊 Obteniendo datos del Pipeline de Ventas (con paginación completa)...")
    print(f"   Pipeline ID: {SELVADENTRO_PIPELINE_ID}")
    print(f"   Pipeline Name: Selvadentro - Pipeline de Ventas")
    
    # Usar el nuevo método con paginación
    result = ghl_client.get_all_team_opportunities(
        list(broker_ids.keys()),
        pipeline_id=SELVADENTRO_PIPELINE_ID
    )
    
    all_opps = result.get('opportunities', [])
    total_count = result.get('total_count', 0)
    errors = result.get('errors')
    is_partial = result.get('is_partial', False)
    
    print(f"\n✅ Datos obtenidos:")
    print(f"   Total de oportunidades: {total_count}")
    print(f"   Calidad de datos: {'PARCIAL (con errores)' if is_partial else 'COMPLETA'}")
    
    if errors:
        print(f"\n⚠️  Advertencias de API:")
        for error in errors:
            print(f"   - {error}")
    
    # Análisis por broker
    print(f"\n📋 ANÁLISIS POR BROKER:")
    print(f"{'='*80}")
    
    for broker_id, broker_name in broker_ids.items():
        broker_opps = [opp for opp in all_opps if opp.get('assigned_user_id') == broker_id]
        
        # Contar por status
        status_counts = {}
        for opp in broker_opps:
            status = opp.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Calcular valor total
        total_value = sum(opp.get('monetaryValue', 0) for opp in broker_opps)
        
        print(f"\n👤 {broker_name}")
        print(f"   Total oportunidades: {len(broker_opps)}")
        print(f"   Valor pipeline: ${total_value:,.2f}")
        print(f"   Por status:")
        for status, count in status_counts.items():
            print(f"      - {status}: {count}")
    
    # Verificación específica para Mafer
    print(f"\n" + "="*80)
    print(f"🎯 VERIFICACIÓN ESPECÍFICA: Mafer Cienfuegos")
    print(f"="*80)
    
    mafer_opps = [opp for opp in all_opps if opp.get('assigned_user_id') == "jVFCuWoAZEFJ7x85sJTz"]
    
    print(f"\n✅ Según el usuario, Mafer debería tener:")
    print(f"   - 55 oportunidades en 'Selvadentro - Pipeline de Ventas'")
    print(f"   - 51 abiertas, 1 ganada, 2 perdidas, 1 abandonada")
    
    print(f"\n📊 Datos obtenidos del sistema:")
    print(f"   - {len(mafer_opps)} oportunidades en 'Selvadentro - Pipeline de Ventas'")
    
    mafer_status = {}
    for opp in mafer_opps:
        status = opp.get('status', 'unknown')
        mafer_status[status] = mafer_status.get(status, 0) + 1
    
    print(f"   - Desglose por status:")
    for status, count in mafer_status.items():
        print(f"      • {status}: {count}")
    
    # Comparación
    print(f"\n🔍 Comparación:")
    expected_total = 55
    actual_total = len(mafer_opps)
    
    if actual_total == expected_total:
        print(f"   ✅ CORRECTO: {actual_total} oportunidades (coincide con GHL)")
    else:
        diff = abs(expected_total - actual_total)
        print(f"   ⚠️  DIFERENCIA: {actual_total} vs {expected_total} esperadas (diferencia: {diff})")
        print(f"   Nota: Esta diferencia puede ser normal si:")
        print(f"   - Se agregaron/eliminaron oportunidades desde la última verificación en GHL")
        print(f"   - Hay oportunidades en otros pipelines no contadas")
    
    print(f"\n" + "="*80)
    print(f"✅ VERIFICACIÓN COMPLETADA")
    print(f"="*80)

if __name__ == "__main__":
    verify_data()
