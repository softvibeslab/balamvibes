"""
Campaign Analysis Module - Analiza performance de campañas usando datos de oportunidades
Identifica mejor campaña, ROI, CPL, volumen, tasa conversión
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta
from collections import defaultdict

class CampaignAnalyzer:
    """Analiza performance de campañas basado en oportunidades y contactos"""
    
    def __init__(self, opportunities: List[Dict[str, Any]], contacts: List[Dict[str, Any]] = None):
        """
        Args:
            opportunities: Lista de oportunidades de GHL
            contacts: Lista de contactos de GHL (opcional)
        """
        self.opportunities = opportunities
        self.contacts = contacts or []
        self.campaigns = defaultdict(lambda: {
            'opps': [],
            'total_value': 0,
            'won_count': 0,
            'lost_count': 0,
            'open_count': 0,
            'contacts': set(),
            'sources': set(),
            'avg_value': 0,
            'conversion_rate': 0,
        })
    
    def extract_campaign_source(self, opp: Dict[str, Any], contact_id: str = None) -> str:
        """Extrae la fuente/campaña de una oportunidad"""
        # Prioridad: custom field "campaign" > "source" > "pipelineStageName" > "default"
        
        # 1. Buscar en campos customizados
        if 'customFields' in opp:
            custom = opp.get('customFields', {})
            if isinstance(custom, dict):
                campaign = custom.get('campaign') or custom.get('source') or custom.get('source_campaign')
                if campaign:
                    return str(campaign).strip()
        
        # 2. Buscar en propiedades directas
        if opp.get('source'):
            return str(opp.get('source')).strip()
        
        # 3. Usar broker/usuario como grouping
        if opp.get('assignedUserName'):
            return f"Broker: {opp.get('assignedUserName')}"
        
        # 4. Default
        return "Sin Fuente Asignada"
    
    def analyze_campaigns(self) -> Dict[str, Any]:
        """Analiza todas las campañas y retorna métricas completas"""
        
        # Agrupar oportunidades por campaña
        for opp in self.opportunities:
            campaign_name = self.extract_campaign_source(opp)
            
            value = float(opp.get('monetaryValue', 0) or 0)
            status = opp.get('status', 'open').lower()
            contact_id = opp.get('contactId', 'unknown')
            
            self.campaigns[campaign_name]['opps'].append(opp)
            self.campaigns[campaign_name]['total_value'] += value
            self.campaigns[campaign_name]['contacts'].add(contact_id)
            self.campaigns[campaign_name]['sources'].add(opp.get('pipelineStageName', 'Unknown'))
            
            if status == 'won':
                self.campaigns[campaign_name]['won_count'] += 1
            elif status == 'lost':
                self.campaigns[campaign_name]['lost_count'] += 1
            else:
                self.campaigns[campaign_name]['open_count'] += 1
        
        # Calcular métricas
        summary = []
        for campaign_name, data in self.campaigns.items():
            total_opps = len(data['opps'])
            total_contacts = len(data['contacts'])
            total_value = data['total_value']
            won = data['won_count']
            lost = data['lost_count']
            open_opps = data['open_count']
            
            # Métricas
            avg_value = total_value / total_opps if total_opps > 0 else 0
            conversion_rate = (won / total_opps * 100) if total_opps > 0 else 0
            pipeline_value = data['total_value']  # Oportunidades abiertas + ganadas
            
            summary.append({
                'campaign': campaign_name,
                'total_opportunities': total_opps,
                'total_contacts': total_contacts,
                'total_value': total_value,
                'avg_opportunity_value': avg_value,
                'won_opportunities': won,
                'lost_opportunities': lost,
                'open_opportunities': open_opps,
                'conversion_rate': conversion_rate,
                'win_rate': (won / (won + lost) * 100) if (won + lost) > 0 else 0,
                'stages': list(data['sources']),
                'top_opps': sorted(data['opps'], key=lambda x: float(x.get('monetaryValue', 0) or 0), reverse=True)[:3]
            })
        
        # Ordenar por valor total (descendente)
        summary = sorted(summary, key=lambda x: x['total_value'], reverse=True)
        
        return {
            'summary': summary,
            'total_campaigns': len(self.campaigns),
            'total_opportunities': len(self.opportunities),
            'best_campaign': summary[0] if summary else None,
            'total_pipeline_value': sum(c['total_value'] for c in summary),
            'avg_conversion_rate': sum(c['conversion_rate'] for c in summary) / len(summary) if summary else 0,
        }
    
    def get_best_campaign(self) -> Dict[str, Any]:
        """Retorna la mejor campaña según criterios múltiples"""
        analysis = self.analyze_campaigns()
        
        if not analysis['summary']:
            return None
        
        # Criterio: campaña con mejor balance entre volumen y conversión + valor
        scored = []
        for camp in analysis['summary']:
            # Score = (valor_total * 0.4) + (conversion_rate * 0.3) + (volumen * 0.2) + (win_rate * 0.1)
            score = (
                (camp['total_value'] / 100000 * 0.4) +  # Normalizar valor
                (camp['conversion_rate'] * 0.3) +
                (camp['total_opportunities'] / 50 * 0.2) +  # Normalizar volumen
                (camp['win_rate'] * 0.1)
            )
            camp['score'] = score
            scored.append(camp)
        
        best = max(scored, key=lambda x: x['score'])
        return best
    
    def get_campaign_recommendations(self) -> List[str]:
        """Retorna recomendaciones basadas en análisis de campañas"""
        analysis = self.analyze_campaigns()
        recommendations = []
        
        if not analysis['summary']:
            return ["No hay datos de campañas disponibles"]
        
        best = analysis['best_campaign']
        worst = analysis['summary'][-1] if len(analysis['summary']) > 1 else None
        
        # Recomendación 1: Mejor campaña
        recommendations.append(
            f"🎯 Mejor Campaña: '{best['campaign']}' con {best['total_opportunities']} oportunidades "
            f"(${best['total_value']:,.0f} en valor, {best['conversion_rate']:.1f}% conversión)"
        )
        
        # Recomendación 2: Alto volumen vs conversión
        high_volume = max(analysis['summary'], key=lambda x: x['total_opportunities'])
        if high_volume['conversion_rate'] < analysis['avg_conversion_rate']:
            recommendations.append(
                f"📊 Oportunidad: '{high_volume['campaign']}' tiene alto volumen ({high_volume['total_opportunities']} opps) "
                f"pero baja conversión ({high_volume['conversion_rate']:.1f}%). Considera optimizar calidad de leads."
            )
        
        # Recomendación 3: Mejor ROI (más valor por lead)
        best_roi = max(analysis['summary'], key=lambda x: x['avg_opportunity_value'])
        recommendations.append(
            f"💰 Mejor ROI: '{best_roi['campaign']}' genera leads de alto valor "
            f"(${best_roi['avg_opportunity_value']:,.0f} promedio por guardián potencial)"
        )
        
        # Recomendación 4: Worse performer
        if worst and worst['campaign'] != best['campaign']:
            recommendations.append(
                f"⚠️  Revisión Necesaria: '{worst['campaign']}' tiene bajo rendimiento "
                f"({worst['total_opportunities']} opps, {worst['conversion_rate']:.1f}% conversión). "
                f"Considera parar o pivotear esta campaña."
            )
        
        # Recomendación 5: Focus areas
        if len(analysis['summary']) > 1:
            top_two = analysis['summary'][:2]
            recommendations.append(
                f"🚀 Estrategia: Enfócate en '{top_two[0]['campaign']}' y '{top_two[1]['campaign']}' "
                f"que representan ${top_two[0]['total_value'] + top_two[1]['total_value']:,.0f} (mejor ROI demostrado)"
            )
        
        return recommendations
    
    def get_campaign_by_name(self, campaign_name: str) -> Dict[str, Any]:
        """Obtiene análisis detallado de una campaña específica"""
        analysis = self.analyze_campaigns()
        
        for camp in analysis['summary']:
            if camp['campaign'] == campaign_name:
                return camp
        
        return None
