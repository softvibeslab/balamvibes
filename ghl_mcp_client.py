"""
GoHighLevel MCP Client
Implementa las 21 herramientas oficiales del servidor MCP de GoHighLevel
Documentación: https://help.gohighlevel.com/support/solutions/articles/155000005741
"""

import requests
from typing import Dict, Any, Optional, List


class GHLMCPClient:
    """Cliente para comunicarse con el servidor MCP de GoHighLevel"""
    
    MCP_URL = "https://services.leadconnectorhq.com/mcp/"
    
    def __init__(self, api_token: str, location_id: str, user_id: Optional[str] = None):
        """
        Inicializa el cliente MCP
        
        Args:
            api_token: Private Integration Token (PIT) de GoHighLevel
            location_id: ID de la ubicación/sub-cuenta
            user_id: ID del usuario (opcional, para filtrado)
        """
        self.api_token = api_token
        self.location_id = location_id
        self.user_id = user_id
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "locationId": location_id,
            "Content-Type": "application/json"
        }
    
    def _call_tool(self, tool_name: str, input_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Llama a una herramienta MCP
        
        Args:
            tool_name: Nombre de la herramienta (ej: "contacts_get-contact")
            input_params: Parámetros de entrada para la herramienta
            
        Returns:
            Respuesta de la API en formato dict
        """
        try:
            payload = {
                "tool": tool_name,
                "input": input_params
            }
            
            response = requests.post(
                self.MCP_URL,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            return {
                "error": str(e),
                "message": f"Error al llamar herramienta MCP: {tool_name}",
                "tool": tool_name
            }
    
    # ===========================================
    # CALENDAR TOOLS (2)
    # ===========================================
    
    def get_calendar_events(
        self, 
        user_id: Optional[str] = None,
        group_id: Optional[str] = None,
        calendar_id: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """Obtiene eventos del calendario"""
        params = {}
        if user_id or self.user_id:
            params["userId"] = user_id or self.user_id
        if group_id:
            params["groupId"] = group_id
        if calendar_id:
            params["calendarId"] = calendar_id
        if start_time:
            params["startTime"] = start_time
        if end_time:
            params["endTime"] = end_time
            
        return self._call_tool("calendars_get-calendar-events", params)
    
    def get_appointment_notes(self, appointment_id: str) -> Dict[str, Any]:
        """Obtiene notas de una cita específica"""
        return self._call_tool("calendars_get-appointment-notes", {
            "appointmentId": appointment_id
        })
    
    # ===========================================
    # CONTACT TOOLS (8)
    # ===========================================
    
    def get_all_tasks(self, contact_id: str) -> Dict[str, Any]:
        """Obtiene todas las tareas de un contacto"""
        return self._call_tool("contacts_get-all-tasks", {
            "contactId": contact_id
        })
    
    def add_tags(self, contact_id: str, tags: List[str]) -> Dict[str, Any]:
        """Agrega tags a un contacto"""
        return self._call_tool("contacts_add-tags", {
            "contactId": contact_id,
            "tags": tags
        })
    
    def remove_tags(self, contact_id: str, tags: List[str]) -> Dict[str, Any]:
        """Remueve tags de un contacto"""
        return self._call_tool("contacts_remove-tags", {
            "contactId": contact_id,
            "tags": tags
        })
    
    def get_contact(self, contact_id: str) -> Dict[str, Any]:
        """Obtiene detalles de un contacto"""
        return self._call_tool("contacts_get-contact", {
            "contactId": contact_id
        })
    
    def update_contact(self, contact_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Actualiza un contacto"""
        params = {"contactId": contact_id}
        params.update(data)
        return self._call_tool("contacts_update-contact", params)
    
    def upsert_contact(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Crea o actualiza un contacto"""
        return self._call_tool("contacts_upsert-contact", data)
    
    def create_contact(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Crea un nuevo contacto"""
        return self._call_tool("contacts_create-contact", data)
    
    def get_contacts(
        self, 
        limit: int = 20,
        query: Optional[str] = None,
        start_after: Optional[str] = None
    ) -> Dict[str, Any]:
        """Obtiene lista de contactos"""
        params = {"limit": limit}
        if query:
            params["query"] = query
        if start_after:
            params["startAfter"] = start_after
        return self._call_tool("contacts_get-contacts", params)
    
    # ===========================================
    # CONVERSATION TOOLS (3)
    # ===========================================
    
    def search_conversation(
        self,
        contact_id: Optional[str] = None,
        assigned_to: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """Busca y filtra conversaciones"""
        params = {"limit": limit}
        if contact_id:
            params["contactId"] = contact_id
        if assigned_to or self.user_id:
            params["assignedTo"] = assigned_to or self.user_id
        if status:
            params["status"] = status
        return self._call_tool("conversations_search-conversation", params)
    
    def get_messages(self, conversation_id: str, limit: int = 20) -> Dict[str, Any]:
        """Obtiene mensajes de una conversación"""
        return self._call_tool("conversations_get-messages", {
            "conversationId": conversation_id,
            "limit": limit
        })
    
    def send_message(
        self,
        conversation_id: str,
        message_type: str,
        message: str,
        contact_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Envía un mensaje a una conversación"""
        params = {
            "conversationId": conversation_id,
            "type": message_type,
            "message": message
        }
        if contact_id:
            params["contactId"] = contact_id
        return self._call_tool("conversations_send-a-new-message", params)
    
    # ===========================================
    # LOCATION TOOLS (2)
    # ===========================================
    
    def get_location(self, location_id: Optional[str] = None) -> Dict[str, Any]:
        """Obtiene detalles de una ubicación"""
        return self._call_tool("locations_get-location", {
            "locationId": location_id or self.location_id
        })
    
    def get_custom_fields(self, location_id: Optional[str] = None) -> Dict[str, Any]:
        """Obtiene custom fields de una ubicación"""
        return self._call_tool("locations_get-custom-fields", {
            "locationId": location_id or self.location_id
        })
    
    # ===========================================
    # OPPORTUNITY TOOLS (4)
    # ===========================================
    
    def search_opportunity(
        self,
        pipeline_id: Optional[str] = None,
        status: Optional[str] = None,
        assigned_to: Optional[str] = None,
        contact_id: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """Busca oportunidades por criterios"""
        params = {"limit": limit}
        if pipeline_id:
            params["pipelineId"] = pipeline_id
        if status:
            params["status"] = status
        if assigned_to or self.user_id:
            params["assignedTo"] = assigned_to or self.user_id
        if contact_id:
            params["contactId"] = contact_id
        return self._call_tool("opportunities_search-opportunity", params)
    
    def get_pipelines(self) -> Dict[str, Any]:
        """Obtiene todos los pipelines de oportunidades"""
        return self._call_tool("opportunities_get-pipelines", {})
    
    def get_opportunity(self, opportunity_id: str) -> Dict[str, Any]:
        """Obtiene detalles de una oportunidad"""
        return self._call_tool("opportunities_get-opportunity", {
            "opportunityId": opportunity_id
        })
    
    def update_opportunity(
        self,
        opportunity_id: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Actualiza una oportunidad"""
        params = {"opportunityId": opportunity_id}
        params.update(data)
        return self._call_tool("opportunities_update-opportunity", params)
    
    # ===========================================
    # PAYMENT TOOLS (2)
    # ===========================================
    
    def get_order_by_id(self, order_id: str) -> Dict[str, Any]:
        """Obtiene detalles de una orden de pago"""
        return self._call_tool("payments_get-order-by-id", {
            "orderId": order_id
        })
    
    def list_transactions(
        self,
        limit: int = 20,
        offset: int = 0,
        start_after: Optional[str] = None
    ) -> Dict[str, Any]:
        """Lista transacciones paginadas"""
        params = {
            "limit": limit,
            "offset": offset
        }
        if start_after:
            params["startAfter"] = start_after
        return self._call_tool("payments_list-transactions", params)
    
    # ===========================================
    # HELPER METHODS (compatibilidad con API REST)
    # ===========================================
    
    def search_opportunities(
        self,
        pipeline_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 20,
        assigned_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """Alias para search_opportunity (compatibilidad)"""
        return self.search_opportunity(
            pipeline_id=pipeline_id,
            status=status,
            assigned_to=assigned_to,
            limit=limit
        )
    
    def search_contacts(
        self,
        query: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """Alias para get_contacts (compatibilidad)"""
        return self.get_contacts(query=query, limit=limit)
    
    def get_calendar_events_compat(
        self,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """Alias para get_calendar_events (compatibilidad)"""
        return self.get_calendar_events(
            user_id=self.user_id,
            start_time=start_time,
            end_time=end_time
        )
    
    # ===========================================
    # COMPATIBILITY LAYER - Métodos que app.py espera
    # ===========================================
    
    def search_opportunities_paginated(
        self,
        pipeline_id: Optional[str] = None,
        status: Optional[str] = None,
        assigned_to: Optional[str] = None,
        max_results: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Implementación paginada usando MCP
        Retorna el mismo formato que GHLClient.search_opportunities_paginated()
        """
        all_opportunities = []
        page_count = 0
        max_pages = 50
        
        # MCP search_opportunity ya maneja paginación internamente
        # Solo hacemos una llamada con límite alto
        result = self.search_opportunity(
            pipeline_id=pipeline_id,
            status=status,
            assigned_to=assigned_to,
            limit=max_results if max_results else 100
        )
        
        if result and not result.get('error'):
            opps = result.get('opportunities', result.get('data', []))
            if isinstance(opps, list):
                all_opportunities = opps
        
        return {
            "opportunities": all_opportunities,
            "total_count": len(all_opportunities),
            "error": result.get('error') if result else None,
            "is_partial": False
        }
    
    def get_all_team_opportunities(
        self,
        user_ids: List[str],
        pipeline_id: Optional[str] = None,
        max_results_per_user: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Obtiene oportunidades de múltiples usuarios
        Compatible con GHLClient.get_all_team_opportunities()
        """
        all_opportunities = []
        errors = []
        is_partial = False
        
        for user_id in user_ids:
            result = self.search_opportunities_paginated(
                pipeline_id=pipeline_id,
                assigned_to=user_id,
                max_results=max_results_per_user
            )
            
            if result.get('error'):
                errors.append(f"Usuario {user_id}: {result['error']}")
                is_partial = True
            
            if result.get('is_partial'):
                is_partial = True
            
            opps = result.get('opportunities', [])
            for opp in opps:
                opp['assigned_user_id'] = user_id
                all_opportunities.append(opp)
        
        return {
            "opportunities": all_opportunities,
            "total_count": len(all_opportunities),
            "errors": errors if errors else None,
            "is_partial": is_partial
        }
    
    def get_pipeline_stage_summary(
        self,
        pipeline_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Resumen de etapas del pipeline
        Compatible con GHLClient (si existe ese método)
        """
        # Obtener todas las oportunidades del pipeline
        result = self.search_opportunities_paginated(
            pipeline_id=pipeline_id,
            max_results=500
        )
        
        if result.get('error'):
            return result
        
        # Agrupar por etapa
        opportunities = result.get('opportunities', [])
        stages = {}
        
        for opp in opportunities:
            stage = opp.get('pipelineStageId', 'unknown')
            if stage not in stages:
                stages[stage] = {
                    'count': 0,
                    'value': 0,
                    'stage_name': opp.get('pipelineStageName', 'Unknown')
                }
            stages[stage]['count'] += 1
            stages[stage]['value'] += float(opp.get('monetaryValue', 0) or 0)
        
        return {
            'pipeline_id': pipeline_id,
            'stages': stages,
            'total_opportunities': len(opportunities),
            'total_value': sum(s['value'] for s in stages.values())
        }
