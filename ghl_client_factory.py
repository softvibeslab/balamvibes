"""
Factory Pattern para clientes de GoHighLevel
Permite intercambiar entre API REST y MCP según preferencia del usuario
"""

from typing import Union, Optional
from database import Database


class GHLClientFactory:
    """Factory para crear el cliente GHL apropiado según preferencia del usuario"""
    
    @staticmethod
    def create_client(
        api_token: str,
        location_id: str,
        user_id: Optional[str] = None,
        user_db_id: Optional[int] = None,
        client_type: Optional[str] = None
    ) -> Union['GHLClient', 'GHLMCPClient']:
        """
        Crea un cliente GHL basado en preferencias del usuario
        
        Args:
            api_token: Token de API de GoHighLevel
            location_id: ID de ubicación
            user_id: ID de usuario en GHL
            user_db_id: ID de usuario en base de datos (para leer preferencias)
            client_type: Forzar tipo de cliente ("api_rest" o "mcp"), si None lee de DB
            
        Returns:
            Instancia de GHLClient (API REST) o GHLMCPClient (MCP)
        """
        # Si no se especifica tipo, leer preferencias del usuario
        if client_type is None and user_db_id is not None:
            db = Database()
            preferences = db.get_user_ghl_preferences(user_db_id)
            client_type = preferences.get('client_type', 'api_rest')
        
        # Default a API REST si no hay preferencia
        if client_type is None:
            client_type = 'api_rest'
        
        # Crear cliente apropiado
        if client_type == 'mcp':
            from ghl_mcp_client import GHLMCPClient
            return GHLMCPClient(api_token, location_id, user_id)
        else:
            # Importar GHLClient del módulo app.py
            # (se moverá a módulo separado eventualmente)
            from app import GHLClient
            return GHLClient(api_token, location_id, user_id)
    
    @staticmethod
    def get_client_type_name(client_type: str) -> str:
        """Retorna nombre legible del tipo de cliente"""
        return {
            'api_rest': 'API REST Directa',
            'mcp': 'MCP (Model Context Protocol)'
        }.get(client_type, 'API REST Directa')
    
    @staticmethod
    def get_available_types() -> dict:
        """Retorna tipos de cliente disponibles"""
        return {
            'api_rest': {
                'name': 'API REST Directa',
                'description': 'Llamadas HTTP directas a endpoints específicos. Rápido y directo.',
                'icon': '⚡'
            },
            'mcp': {
                'name': 'MCP (Model Context Protocol)',
                'description': 'Protocolo unificado con 21 herramientas. Más datos y contexto.',
                'icon': '🔮'
            }
        }
