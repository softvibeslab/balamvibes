"""
AI Intelligence Layer - Análisis avanzado con Claude
ConversationAnalyzer: Sentiment y objeciones desde conversations
ScriptGenerator: Scripts de ventas personalizados
LeadIntelligence: Análisis de fuentes y comportamiento
"""

import os
from anthropic import Anthropic
from typing import Dict, List, Any, Optional

client = Anthropic()

class ConversationAnalyzer:
    """Analiza conversations de GHL para sentimiento y objeciones"""
    
    @staticmethod
    def analyze_sentiment_and_objections(
        conversations: List[Dict[str, Any]],
        lead_name: str = "Guardián Potencial"
    ) -> Dict[str, Any]:
        """Analiza sentiment y objeciones en conversations"""
        
        if not conversations:
            return {
                "sentiment": "neutral",
                "objections": [],
                "key_points": [],
                "next_action": "Iniciar contacto",
                "recommendation": "Sin historial de conversación disponible"
            }
        
        # Compilar conversación
        conversation_text = "\n".join([
            f"[{msg.get('role', 'unknown')}]: {msg.get('content', '')}"
            for msg in conversations[:20]  # Últimas 20 mensajes
        ])
        
        prompt = f"""Analiza esta conversación con un guardián potencial llamado {lead_name}:

{conversation_text}

Proporciona un análisis JSON con:
1. sentiment: "positivo", "negativo", "neutral", "indeciso"
2. objections: Lista de objeciones mencionadas
3. key_points: Puntos clave de la conversación
4. next_action: Próxima acción recomendada
5. recommendation: Recomendación personal para cerrar el trato

Usa lenguaje inspirador y consciente. Responde SOLO en formato JSON válido."""

        try:
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}]
            )
            
            import json
            result_text = response.content[0].text
            
            # Intentar parsear JSON
            try:
                start = result_text.find('{')
                end = result_text.rfind('}') + 1
                if start >= 0 and end > start:
                    result = json.loads(result_text[start:end])
                    return result
            except:
                pass
            
            return {
                "sentiment": "neutral",
                "analysis": result_text,
                "recommendation": "Revisar análisis en texto"
            }
        except Exception as e:
            return {
                "error": str(e),
                "recommendation": "No disponible en este momento"
            }


class ScriptGenerator:
    """Genera scripts de ventas personalizados basados en contexto del lead"""
    
    @staticmethod
    def generate_sales_script(
        lead_data: Dict[str, Any],
        broker_name: str = "Guardián",
        opportunity_stage: str = "Inicio"
    ) -> Dict[str, Any]:
        """Genera script de ventas personalizado"""
        
        lead_name = lead_data.get('contactName', 'Guardián Potencial')
        opp_value = lead_data.get('monetaryValue', 0)
        stage = lead_data.get('pipelineStageName', opportunity_stage)
        sentiment = lead_data.get('sentiment', 'neutral')
        objections = lead_data.get('objections', [])
        
        objections_text = "\n".join(f"- {obj}" for obj in objections) if objections else "Ninguna"
        
        prompt = f"""Genera un script de ventas personalizado para esta situación:

**Lead:** {lead_name}
**Broker:** {broker_name}
**Etapa:** {stage}
**Valor Potencial:** ${opp_value:,.0f}
**Sentimiento Actual:** {sentiment}
**Objeciones:** 
{objections_text}

Crea un script que:
1. Abra la conversación de manera inspiradora y consciente
2. Aborde directamente las objeciones
3. Destaque el valor del santuario/propiedad
4. Termine con una llamada a la acción clara

Usa vocabulario "guardián", "santuario". Tono: inspirador y místico.
Responde en formato:
APERTURA: [texto]
ABORDAJE DE OBJECIONES: [texto]
PROPUESTA DE VALOR: [texto]
CIERRE: [texto]"""

        try:
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=800,
                messages=[{"role": "user", "content": prompt}]
            )
            
            script_text = response.content[0].text
            return {
                "success": True,
                "script": script_text,
                "lead": lead_name,
                "broker": broker_name,
                "stage": stage
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "recommendation": "Script generation no disponible"
            }
    
    @staticmethod
    def generate_objection_handling(
        objection: str,
        opportunity_value: float = 0
    ) -> str:
        """Genera respuesta a una objeción específica"""
        
        prompt = f"""Eres Balam, un asistente de ventas inspirado y místico para Selvadentro Tulum.

Un guardián potencial presenta esta objeción:
"{objection}"

Genera una respuesta breve (2-3 frases) que:
1. Valide su preocupación
2. Presente el valor del santuario
3. Invite a explorar juntos

Usa vocabulario: guardián, santuario, conexión consciente.
Tono: Inspirador, empático, profesional."""

        try:
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.content[0].text
        except:
            return "Exploremos juntos cómo este santuario se alinea con tu visión. 🌿"


class LeadIntelligence:
    """Analiza fuentes, comportamiento y propensión a compra"""
    
    @staticmethod
    def analyze_lead_source_value(
        opportunities: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analiza valor por fuente de lead"""
        
        from collections import defaultdict
        
        sources = defaultdict(lambda: {
            'count': 0,
            'total_value': 0,
            'won': 0,
            'avg_value': 0,
            'conversion_rate': 0
        })
        
        for opp in opportunities:
            source = opp.get('source', 'Sin fuente')
            value = float(opp.get('monetaryValue', 0) or 0)
            status = opp.get('status', 'open').lower()
            
            sources[source]['count'] += 1
            sources[source]['total_value'] += value
            if status == 'won':
                sources[source]['won'] += 1
        
        # Calcular métricas
        for source, data in sources.items():
            data['avg_value'] = data['total_value'] / data['count'] if data['count'] > 0 else 0
            data['conversion_rate'] = (data['won'] / data['count'] * 100) if data['count'] > 0 else 0
        
        # Ordenar por valor
        ranked = sorted(sources.items(), key=lambda x: x[1]['total_value'], reverse=True)
        
        return {
            "sources": dict(ranked),
            "best_source": ranked[0][0] if ranked else None,
            "best_source_metrics": ranked[0][1] if ranked else None,
            "total_sources": len(sources)
        }
    
    @staticmethod
    def predict_propensity_to_buy(
        lead_data: Dict[str, Any],
        similar_leads: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Predice propensión a compra basado en características"""
        
        score = 0
        factors = []
        
        # Factor 1: Valor de oportunidad (leads de mayor valor tienen más probabilidad)
        value = float(lead_data.get('monetaryValue', 0) or 0)
        if value > 50000:
            score += 30
            factors.append("✅ Alto valor de oportunidad")
        elif value > 10000:
            score += 15
            factors.append("✓ Valor medio-alto")
        
        # Factor 2: Etapa del pipeline (más avanzado = más probable)
        stage = lead_data.get('pipelineStageName', '').lower()
        if 'proposal' in stage or 'negotiation' in stage or 'decision' in stage:
            score += 25
            factors.append("✅ Etapa avanzada del pipeline")
        elif 'qualification' in stage or 'discovery' in stage:
            score += 10
            factors.append("✓ En etapa de descubrimiento")
        
        # Factor 3: Tiempo en pipeline (más días = mayor compromiso)
        try:
            from datetime import datetime
            if lead_data.get('dateAdded'):
                days_in_pipeline = (datetime.now() - datetime.fromisoformat(lead_data.get('dateAdded').replace('Z', '+00:00'))).days
                if days_in_pipeline > 90:
                    score += 20
                    factors.append("✅ Largo engagement (>90 días)")
                elif days_in_pipeline > 30:
                    score += 10
                    factors.append("✓ Engagement moderado (>30 días)")
        except:
            pass
        
        # Factor 4: Status abierto = en progreso
        if lead_data.get('status', '').lower() == 'open':
            score += 15
            factors.append("✅ Oportunidad abierta y activa")
        
        # Normalizar score a 0-100
        propensity = min(score, 100)
        
        # Categorizar
        if propensity >= 70:
            category = "🔥 Alta Probabilidad"
            recommendation = "Contactar AHORA - Guardian potencial muy receptivo"
        elif propensity >= 50:
            category = "⚡ Probabilidad Media"
            recommendation = "Seguimiento consistente - Guardian muestra interés"
        elif propensity >= 30:
            category = "📈 Probabilidad Baja-Media"
            recommendation = "Nurturing - Mantener engagement"
        else:
            category = "❄️ Probabilidad Baja"
            recommendation = "Revisar periódicamente - Posible reactivación"
        
        return {
            "propensity_score": propensity,
            "category": category,
            "factors": factors,
            "recommendation": recommendation,
            "next_action": "Contacto directo" if propensity >= 70 else "Seguimiento"
        }
    
    @staticmethod
    def get_behavioral_insights(
        lead_data: Dict[str, Any],
        conversations: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Proporciona insights sobre comportamiento del lead"""
        
        insights = {
            "engagement_level": "Media",
            "communication_preference": "Email",
            "buying_signals": [],
            "risk_factors": []
        }
        
        # Analizar engagement
        activity = lead_data.get('lastActivity', 'unknown')
        if activity and activity != 'unknown':
            try:
                from datetime import datetime, timedelta
                last_activity_date = datetime.fromisoformat(activity.replace('Z', '+00:00'))
                days_since = (datetime.now(last_activity_date.tzinfo) - last_activity_date).days
                
                if days_since < 7:
                    insights["engagement_level"] = "🔥 Muy Alta"
                elif days_since < 30:
                    insights["engagement_level"] = "⚡ Alta"
                elif days_since < 90:
                    insights["engagement_level"] = "📈 Media"
                else:
                    insights["engagement_level"] = "❄️ Baja"
            except:
                pass
        
        # Buying signals
        if lead_data.get('status') == 'won':
            insights["buying_signals"].append("✅ YA COMPRÓ")
        
        stage = lead_data.get('pipelineStageName', '').lower()
        if 'interested' in stage or 'engaged' in stage:
            insights["buying_signals"].append("✅ Guardian interesado")
        if 'proposal' in stage:
            insights["buying_signals"].append("✅ Propuesta enviada")
        if 'negotiation' in stage:
            insights["buying_signals"].append("✅ Negociando términos")
        
        # Risk factors
        if lead_data.get('status') == 'lost':
            insights["risk_factors"].append("⚠️ Oportunidad perdida")
        
        if insights["engagement_level"] == "❄️ Baja":
            insights["risk_factors"].append("⚠️ Sin actividad reciente")
        
        return insights
