#!/usr/bin/env python3
"""
Script para migrar 18 usuarios de USERS_DB hardcoded a PostgreSQL
Ejecutar UNA VEZ: python migrate_users.py
"""

from database import Database
import os

USERS_TO_MIGRATE = {
    "carlos.martinez": {
        "password": "carlos123",
        "full_name": "Carlos Martinez",
        "email": "carloshmartinez.biz@gmail.com",
        "user_type": "AGENCY-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "gDXm4rIBBlnBqkt5uzJY"
    },
    "clara.martinez": {
        "password": "clara123",
        "full_name": "Clara Martinez",
        "email": "clara.marxeting@gmail.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "tWduuT0rn3qVlgWKJiRx"
    },
    "gonzalo.caro": {
        "password": "gonzalo123",
        "full_name": "Gonzalo Caro",
        "email": "gonzalo.selvadentro@gmail.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "UZa6pmz2KCBTAXgEGXE8"
    },
    "jaqueline.selvadentro": {
        "password": "jaqueline123",
        "full_name": "Jaqueline Selvadentro",
        "email": "crodriguez@selvadentrotulum.com",
        "user_type": "ACCOUNT-USER",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "vWerQ2MELDsCSFFKxkJQ"
    },
    "juan.esteban": {
        "password": "juanesteban123",
        "full_name": "Juan Esteban Camara Camara",
        "email": "d.general@selvadentrotulum.com",
        "user_type": "AGENCY-OWNER",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "oMl1JU0hkLyWDhkTwCS"
    },
    "luis.paez": {
        "password": "luis123",
        "full_name": "Luis Paez",
        "email": "luis@whatsnap.ai",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "IDRYy2kJeYnt7sQhsXfa"
    },
    "luis.paez.2": {
        "password": "luis123",
        "full_name": "Luis Paez (Whatsnap)",
        "email": "supporr@whatsnap.ai",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "1SNwHCyKPl2ujvlZnTD6"
    },
    "mafer.cienfuegos": {
        "password": "mafer123",
        "full_name": "Mafer Cienfuegos",
        "email": "mcienfuegos@selvadentrotulum.com",
        "user_type": "ACCOUNT-USER",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "jVFCuWoAZEFJ7x85sJTz"
    },
    "maria.vm": {
        "password": "maria123",
        "full_name": "Maria VM",
        "email": "recepcion@selvadentrotulum.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "vhdm6etm8bf1ntO6fg9g"
    },
    "mariano.molina": {
        "password": "mariano123",
        "full_name": "Mariano Molina",
        "email": "mmolina@selvadentrotulum.com",
        "user_type": "ACCOUNT-USER",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "NbVUWwCOFUA5phlcZpGm"
    },
    "marxeting.agency": {
        "password": "marxeting123",
        "full_name": "Marxeting Agency",
        "email": "marxeting.biz@gmail.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "p5x13k9kFJj85OpQ1abk"
    },
    "omar.curi": {
        "password": "omar123",
        "full_name": "Omar Curi",
        "email": "d.comercial@selvadentrotulum.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "TKzZQuHqRG9x4upwpJx"
    },
    "pablo.saracho": {
        "password": "pablo123",
        "full_name": "Pablo Saracho",
        "email": "psaracho@selvadentrotulum.com",
        "user_type": "ACCOUNT-USER",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "JWk2YNalQyKuRPFnBelC"
    },
    "roger.gv": {
        "password": "roger123",
        "full_name": "Roger GV",
        "email": "rgarciavital@gmail.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "xpV3Pz9lNSFZs3AXhkFe"
    },
    "salvador.olague": {
        "password": "salvador123",
        "full_name": "Salvador Olague",
        "email": "topsal.olague@gmail.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "SJ3nlkwrSwabUJQ8g1ti"
    },
    "selvadentro.tulum": {
        "password": "selvadentro123",
        "full_name": "Selvadentro Tulum",
        "email": "selvadentromarketing@gmail.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "CztE6G4AkTVsmt5n2ENW"
    },
    "ty.stevens": {
        "password": "ty123",
        "full_name": "Ty Stevens",
        "email": "tothemaxbase@gmail.com",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "hqAMUirc1HnKrwTCgkDO"
    },
    "what.snap": {
        "password": "whatsnap123",
        "full_name": "What Snap",
        "email": "support@whatsnap.ai",
        "user_type": "ACCOUNT-ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": "YRLuyOgwwlN1S8iEGskn"
    },
    "admin.selvadentro": {
        "password": "admin2025",
        "full_name": "Administrador Selvadentro",
        "email": "admin@selvadentrotulum.com",
        "user_type": "ADMIN",
        "ghl_api_token": os.getenv("GHL_API_TOKEN", "pit-17aa73f9-a5de-4102-8750-5632d6c6dba3"),
        "ghl_location_id": "crN2IhAuOBAl7D8324yI",
        "ghl_user_id": None
    }
}

def migrate_users():
    db = Database()
    
    print("🔄 Iniciando migración de usuarios...")
    print(f"📊 Total de usuarios a migrar: {len(USERS_TO_MIGRATE)}")
    
    created = 0
    failed = 0
    
    for username, user_data in USERS_TO_MIGRATE.items():
        # Verificar si usuario ya existe
        if db.user_exists(username):
            print(f"  ⏭️  {username} - Ya existe, omitido")
            continue
        
        # Crear usuario
        success, user_id = db.create_user(
            username=username,
            password=user_data["password"],
            email=user_data["email"],
            user_type=user_data["user_type"],
            ghl_api_token=user_data.get("ghl_api_token"),
            ghl_location_id=user_data.get("ghl_location_id"),
            ghl_user_id=user_data.get("ghl_user_id"),
            full_name=user_data.get("full_name")
        )
        
        if success:
            print(f"  ✅ {username} ({user_data['user_type']}) - Creado")
            created += 1
        else:
            print(f"  ❌ {username} - Error: {user_id}")
            failed += 1
    
    print(f"\n✨ Migración completada:")
    print(f"  ✅ Creados: {created}")
    print(f"  ❌ Fallidos: {failed}")
    print(f"  ⏭️  Duplicados/Omitidos: {len(USERS_TO_MIGRATE) - created - failed}")

if __name__ == "__main__":
    migrate_users()
