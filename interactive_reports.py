"""
Interactive Reports System - Reportes progresivos con drill-down
En lugar de data dumps completos, este sistema permite exploración interactiva
"""

import streamlit as st
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
import json
from ai_intelligence import ConversationAnalyzer, ScriptGenerator, LeadIntelligence
from campaign_analyzer import CampaignAnalyzer


@dataclass
class ReportFilter:
    """Filtros para reportes interactivos"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    pipeline_ids: Optional[List[str]] = None
    broker_ids: Optional[List[str]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    status: Optional[str] = None
    source: Optional[str] = None
    

class InteractiveReportState:
    """Maneja el estado de reportes interactivos en session_state"""
    
    @staticmethod
    def init_state():
        """Inicializa el estado si no existe"""
        if 'interactive_report' not in st.session_state:
            st.session_state.interactive_report = {
                'active': False,
                'type': None,  # 'admin_dashboard', 'broker_assistant', etc.
                'step': 0,  # Paso actual del flujo
                'filters': {},
                'drill_down_context': None,  # Contexto de drill-down (ej: broker_id específico)
                'data_cache': {},  # Cache de datos para evitar re-fetching
                'history': []  # Historial de pasos para navegación
            }
    
    @staticmethod
    def start_report(report_type: str):
        """Inicia un nuevo reporte interactivo"""
        InteractiveReportState.init_state()
        st.session_state.interactive_report = {
            'active': True,
            'type': report_type,
            'step': 0,
            'filters': {},
            'drill_down_context': None,
            'data_cache': {},
            'history': []
        }
    
    @staticmethod
    def next_step():
        """Avanza al siguiente paso"""
        InteractiveReportState.init_state()
        st.session_state.interactive_report['step'] += 1
    
    @staticmethod
    def set_step(step: int):
        """Establece el paso actual directamente"""
        InteractiveReportState.init_state()
        st.session_state.interactive_report['step'] = step
    
    @staticmethod
    def get_step() -> int:
        """Obtiene el paso actual"""
        InteractiveReportState.init_state()
        return st.session_state.interactive_report.get('step', 0)
    
    @staticmethod
    def set_filter(filter_name: str, value: Any):
        """Establece un filtro"""
        InteractiveReportState.init_state()
        st.session_state.interactive_report['filters'][filter_name] = value
    
    @staticmethod
    def get_filter(filter_name: str, default=None):
        """Obtiene un filtro"""
        InteractiveReportState.init_state()
        return st.session_state.interactive_report['filters'].get(filter_name, default)
    
    @staticmethod
    def set_drill_down(context: Any):
        """Establece contexto de drill-down"""
        InteractiveReportState.init_state()
        st.session_state.interactive_report['drill_down_context'] = context
    
    @staticmethod
    def cache_data(key: str, data: Any):
        """Cachea datos para evitar re-fetching"""
        InteractiveReportState.init_state()
        st.session_state.interactive_report['data_cache'][key] = data
    
    @staticmethod
    def get_cached_data(key: str):
        """Recupera datos cacheados"""
        InteractiveReportState.init_state()
        return st.session_state.interactive_report['data_cache'].get(key)
    
    @staticmethod
    def clear():
        """Limpia el estado del reporte"""
        if 'interactive_report' in st.session_state:
            st.session_state.interactive_report = {
                'active': False,
                'type': None,
                'step': 0,
                'filters': {},
                'drill_down_context': None,
                'data_cache': {},
                'history': []
            }


class AdminInteractiveDashboard:
    """
    Dashboard interactivo para administradores
    Flujo: Overview → Filtros → Drill-down → Insights específicos
    """
    
    def __init__(self, ghl_client, broker_ids: List[str], pipeline_id: str):
        self.ghl_client = ghl_client
        self.broker_ids = broker_ids
        self.pipeline_id = pipeline_id
    
    def render(self):
        """Renderiza el dashboard interactivo"""
        InteractiveReportState.init_state()
        
        state = st.session_state.interactive_report
        
        if not state['active'] or state['type'] != 'admin_dashboard':
            self._render_welcome()
        else:
            step = state['step']
            
            if step == 0:
                self._render_overview_selection()
            elif step == 1:
                self._render_filtered_view()
            elif step == 2:
                self._render_drill_down()
    
    def _render_welcome(self):
        """Pantalla de bienvenida del dashboard"""
        st.markdown("## 📊 Dashboard Ejecutivo Interactivo")
        st.markdown("""
        Este dashboard te permite explorar los datos del equipo de manera progresiva.
        En lugar de mostrarte todo de una vez, te guiaré paso a paso.
        """)
        
        st.markdown("### ¿Qué te gustaría ver primero?")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🎯 Top Oportunidades", use_container_width=True):
                InteractiveReportState.start_report('admin_dashboard')
                InteractiveReportState.set_filter('view_type', 'top_opportunities')
                InteractiveReportState.next_step()
                st.rerun()
            
            if st.button("📈 Pipeline Overview", use_container_width=True):
                InteractiveReportState.start_report('admin_dashboard')
                InteractiveReportState.set_filter('view_type', 'pipeline_overview')
                InteractiveReportState.next_step()
                st.rerun()
        
        with col2:
            if st.button("👥 Rendimiento por Broker", use_container_width=True):
                InteractiveReportState.start_report('admin_dashboard')
                InteractiveReportState.set_filter('view_type', 'broker_performance')
                InteractiveReportState.next_step()
                st.rerun()
            
            if st.button("🚨 Alertas y Urgencias", use_container_width=True):
                InteractiveReportState.start_report('admin_dashboard')
                InteractiveReportState.set_filter('view_type', 'alerts')
                InteractiveReportState.next_step()
                st.rerun()
        
        col3, col4 = st.columns(2)
        
        with col3:
            if st.button("🤖 AI Intelligence", use_container_width=True):
                InteractiveReportState.start_report('admin_dashboard')
                InteractiveReportState.set_filter('view_type', 'ai_intelligence')
                InteractiveReportState.next_step()
                st.rerun()
        
        st.divider()
        if st.button("❌ Cerrar Dashboard Interactivo"):
            InteractiveReportState.clear()
            st.rerun()
    
    def _render_overview_selection(self):
        """Muestra overview basado en selección"""
        view_type = InteractiveReportState.get_filter('view_type')
        
        st.markdown("## 📊 Dashboard Ejecutivo")
        
        # Filtros superiores (comunes a todas las vistas)
        with st.expander("🔍 Filtros Avanzados", expanded=False):
            self._render_filters()
        
        if view_type == 'top_opportunities':
            self._render_top_opportunities()
        elif view_type == 'pipeline_overview':
            self._render_pipeline_overview()
        elif view_type == 'broker_performance':
            self._render_broker_performance()
        elif view_type == 'alerts':
            self._render_alerts()
        elif view_type == 'ai_intelligence':
            self._render_ai_intelligence()
        
        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Volver al menú principal"):
                InteractiveReportState.clear()
                st.rerun()
        with col2:
            if st.button("🔄 Cambiar vista"):
                InteractiveReportState.start_report('admin_dashboard')
                st.rerun()
    
    def _render_filters(self):
        """Renderiza filtros avanzados"""
        # Leer valores previos de filtros
        prev_start_date = InteractiveReportState.get_filter('start_date', datetime.now() - timedelta(days=30))
        prev_min_value = InteractiveReportState.get_filter('min_value', 0)
        prev_end_date = InteractiveReportState.get_filter('end_date', datetime.now())
        prev_status = InteractiveReportState.get_filter('status', None)
        prev_broker_ids = InteractiveReportState.get_filter('broker_ids', [])
        
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input(
                "Fecha inicio",
                value=prev_start_date,
                key="filter_start_date"
            )
            InteractiveReportState.set_filter('start_date', start_date)
            
            min_value = st.number_input(
                "Valor mínimo (USD)",
                min_value=0,
                value=int(prev_min_value),
                step=1000,
                key="filter_min_value"
            )
            InteractiveReportState.set_filter('min_value', min_value)
        
        with col2:
            end_date = st.date_input(
                "Fecha fin",
                value=prev_end_date,
                key="filter_end_date"
            )
            InteractiveReportState.set_filter('end_date', end_date)
            
            status_options = ["all", "open", "won", "lost", "abandoned"]
            current_status_val = prev_status if prev_status else "all"
            status_index = status_options.index(current_status_val) if current_status_val in status_options else 0
            
            status = st.selectbox(
                "Estado",
                options=status_options,
                index=status_index,
                key="filter_status"
            )
            InteractiveReportState.set_filter('status', status if status != "all" else None)
        
        # Filtro de brokers (multiselect)
        st.markdown("**Filtrar por Brokers:**")
        
        # Obtener nombres de brokers desde las oportunidades cacheadas
        opportunities = InteractiveReportState.get_cached_data('opportunities')
        broker_options = {}
        if opportunities:
            for opp in opportunities:
                broker_id = opp.get('assigned_user_id')
                broker_name = opp.get('assignedUserName', 'Unknown')
                if broker_id and broker_id not in broker_options:
                    broker_options[broker_id] = broker_name
        else:
            # Fallback: usar los broker_ids pasados al dashboard
            broker_options = {broker_id: f"Broker {i+1}" for i, broker_id in enumerate(self.broker_ids)}
        
        # Determinar default_brokers
        if prev_broker_ids:
            default_brokers = [broker_id for broker_id in prev_broker_ids if broker_id in broker_options]
        else:
            default_brokers = []
        
        selected_brokers = st.multiselect(
            "Seleccionar brokers (vacío = todos)",
            options=list(broker_options.keys()),
            default=default_brokers,
            format_func=lambda x: broker_options.get(x, x),
            key="filter_brokers"
        )
        InteractiveReportState.set_filter('broker_ids', selected_brokers if selected_brokers else [])
        
        if st.button("Aplicar Filtros"):
            # Limpiar todo el cache cuando se aplican filtros
            st.session_state.interactive_report['data_cache'] = {}
            st.rerun()
    
    def _render_top_opportunities(self):
        """Muestra top oportunidades con opción de drill-down"""
        st.markdown("### 🎯 Top Oportunidades del Equipo")
        
        # Obtener datos (con cache)
        opportunities = InteractiveReportState.get_cached_data('opportunities')
        if opportunities is None:
            with st.spinner("Cargando oportunidades..."):
                result = self.ghl_client.get_all_team_opportunities(
                    user_ids=self.broker_ids,
                    pipeline_id=self.pipeline_id,
                    max_results_per_user=100
                )
                opportunities = result.get('opportunities', [])
                InteractiveReportState.cache_data('opportunities', opportunities)
        
        # Aplicar filtros
        filtered_opps = self._apply_filters(opportunities)
        
        # Ordenar por valor
        sorted_opps = sorted(
            filtered_opps,
            key=lambda x: float(x.get('monetaryValue', 0) or 0),
            reverse=True
        )[:10]
        
        # Mostrar métricas principales
        total_value = sum(float(opp.get('monetaryValue', 0) or 0) for opp in sorted_opps)
        st.metric("Valor Total (Top 10)", f"${total_value:,.0f} USD")
        
        # Mostrar tabla interactiva
        for i, opp in enumerate(sorted_opps, 1):
            with st.expander(
                f"#{i} - {opp.get('name', 'Sin nombre')} - ${float(opp.get('monetaryValue', 0) or 0):,.0f}",
                expanded=(i <= 3)
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Estado:** {opp.get('status', 'N/A')}")
                    st.write(f"**Etapa:** {opp.get('pipelineStageName', 'N/A')}")
                    st.write(f"**Contacto:** {opp.get('contactName', 'N/A')}")
                
                with col2:
                    st.write(f"**Broker:** {opp.get('assignedUserName', 'N/A')}")
                    st.write(f"**Creada:** {opp.get('dateAdded', 'N/A')[:10] if opp.get('dateAdded') else 'N/A'}")
                
                if st.button(f"Ver detalles completos", key=f"detail_{opp.get('id', i)}"):
                    InteractiveReportState.set_drill_down({'opportunity_id': opp.get('id'), 'opportunity': opp})
                    InteractiveReportState.set_step(2)
                    st.rerun()
    
    def _render_pipeline_overview(self):
        """Muestra overview del pipeline"""
        st.markdown("### 📈 Pipeline Overview")
        
        # Obtener datos
        opportunities = InteractiveReportState.get_cached_data('opportunities')
        if opportunities is None:
            with st.spinner("Cargando pipeline..."):
                result = self.ghl_client.get_all_team_opportunities(
                    user_ids=self.broker_ids,
                    pipeline_id=self.pipeline_id,
                    max_results_per_user=100
                )
                opportunities = result.get('opportunities', [])
                InteractiveReportState.cache_data('opportunities', opportunities)
        
        # Aplicar filtros
        filtered_opps = self._apply_filters(opportunities)
        
        # Agrupar por etapa
        stages = {}
        for opp in filtered_opps:
            stage_id = opp.get('pipelineStageId', 'unknown')
            stage_name = opp.get('pipelineStageName', 'Desconocida')
            
            if stage_id not in stages:
                stages[stage_id] = {
                    'name': stage_name,
                    'count': 0,
                    'value': 0,
                    'opps': []
                }
            
            value = float(opp.get('monetaryValue', 0) or 0)
            stages[stage_id]['count'] += 1
            stages[stage_id]['value'] += value
            stages[stage_id]['opps'].append(opp)
        
        # Mostrar overview
        st.markdown(f"**Total de oportunidades:** {len(filtered_opps)}")
        st.markdown(f"**Valor total:** ${sum(s['value'] for s in stages.values()):,.0f} USD")
        
        # Mostrar por etapa
        for stage_id, stage_data in sorted(stages.items(), key=lambda x: x[1]['value'], reverse=True):
            with st.expander(
                f"📍 {stage_data['name']} - {stage_data['count']} opps - ${stage_data['value']:,.0f}",
                expanded=True
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Oportunidades", stage_data['count'])
                with col2:
                    st.metric("Valor Total", f"${stage_data['value']:,.0f}")
                
                # Listar top 5 opps de esta etapa
                st.markdown("**Top 5 oportunidades:**")
                for opp in sorted(stage_data['opps'], key=lambda x: float(x.get('monetaryValue', 0) or 0), reverse=True)[:5]:
                    st.write(f"- {opp.get('name', 'Sin nombre')} - ${float(opp.get('monetaryValue', 0) or 0):,.0f}")
                
                # Botón de drill-down
                if st.button(f"Ver todas las oportunidades de {stage_data['name']}", key=f"stage_{stage_id}"):
                    InteractiveReportState.set_drill_down({
                        'stage_id': stage_id,
                        'stage_name': stage_data['name'],
                        'opportunities': stage_data['opps']
                    })
                    InteractiveReportState.set_step(2)
                    st.rerun()
    
    def _render_broker_performance(self):
        """Muestra rendimiento por broker"""
        st.markdown("### 👥 Rendimiento por Broker")
        
        # Obtener datos
        opportunities = InteractiveReportState.get_cached_data('opportunities')
        if opportunities is None:
            with st.spinner("Cargando datos del equipo..."):
                result = self.ghl_client.get_all_team_opportunities(
                    user_ids=self.broker_ids,
                    pipeline_id=self.pipeline_id,
                    max_results_per_user=100
                )
                opportunities = result.get('opportunities', [])
                InteractiveReportState.cache_data('opportunities', opportunities)
        
        # Aplicar filtros
        filtered_opps = self._apply_filters(opportunities)
        
        # Agrupar por broker
        broker_stats = {}
        for opp in filtered_opps:
            broker_id = opp.get('assigned_user_id', 'unknown')
            broker_name = opp.get('assignedUserName', 'Unknown')
            
            if broker_id not in broker_stats:
                broker_stats[broker_id] = {
                    'name': broker_name,
                    'count': 0,
                    'value': 0,
                    'won_count': 0,
                    'won_value': 0
                }
            
            value = float(opp.get('monetaryValue', 0) or 0)
            broker_stats[broker_id]['count'] += 1
            broker_stats[broker_id]['value'] += value
            
            if opp.get('status') == 'won':
                broker_stats[broker_id]['won_count'] += 1
                broker_stats[broker_id]['won_value'] += value
        
        # Mostrar stats por broker
        for broker_id, stats in sorted(broker_stats.items(), key=lambda x: x[1]['value'], reverse=True):
            with st.expander(f"👤 {stats['name']} - {stats['count']} opps - ${stats['value']:,.0f}", expanded=True):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Oportunidades", stats['count'])
                    st.metric("Ganadas", stats['won_count'])
                
                with col2:
                    st.metric("Valor Pipeline", f"${stats['value']:,.0f}")
                    st.metric("Valor Ganado", f"${stats['won_value']:,.0f}")
                
                with col3:
                    win_rate = (stats['won_count'] / stats['count'] * 100) if stats['count'] > 0 else 0
                    st.metric("Tasa de Conversión", f"{win_rate:.1f}%")
                
                if st.button(f"Ver oportunidades de {stats['name']}", key=f"broker_{broker_id}"):
                    InteractiveReportState.set_drill_down({'broker_id': broker_id, 'broker_name': stats['name']})
                    InteractiveReportState.set_step(2)
                    st.rerun()
    
    def _render_ai_intelligence(self):
        """Renderiza análisis AI - Campañas, Leads, Propensidad"""
        st.markdown("## 🤖 AI Intelligence - Análisis Estratégico")
        
        # Cargar oportunidades
        opportunities = InteractiveReportState.get_cached_data('opportunities')
        if opportunities is None:
            with st.spinner("Analizando datos con IA..."):
                result = self.ghl_client.get_all_team_opportunities(
                    user_ids=self.broker_ids,
                    pipeline_id=self.pipeline_id,
                    max_results_per_user=100
                )
                opportunities = result.get('opportunities', [])
                InteractiveReportState.cache_data('opportunities', opportunities)
        
        filtered_opps = self._apply_filters(opportunities)
        
        # ============ SECCIÓN 1: ANÁLISIS DE CAMPAÑAS ============
        with st.expander("📊 Análisis de Campañas & ROI", expanded=True):
            try:
                analyzer = CampaignAnalyzer(filtered_opps)
                analysis = analyzer.analyze_campaigns()
                recommendations = analyzer.get_campaign_recommendations()
                
                # Métricas principales
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Campañas Activas", analysis['total_campaigns'])
                with col2:
                    st.metric("Total Oportunidades", analysis['total_opportunities'])
                with col3:
                    st.metric("Conversión Promedio", f"{analysis['avg_conversion_rate']:.1f}%")
                with col4:
                    st.metric("Pipeline Total", f"${analysis['total_pipeline_value']:,.0f}")
                
                st.divider()
                
                # Mejor campaña
                best = analysis['best_campaign']
                if best:
                    st.markdown(f"### ⭐ Mejor Campaña: **{best['campaign']}**")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Opps", best['total_opportunities'])
                    with col2:
                        st.metric("Valor Total", f"${best['total_value']:,.0f}")
                    with col3:
                        st.metric("Conversión", f"{best['conversion_rate']:.1f}%")
                    with col4:
                        st.metric("Promedio/Lead", f"${best['avg_opportunity_value']:,.0f}")
                
                # Recomendaciones
                st.markdown("### 🎯 Recomendaciones Estratégicas")
                for i, rec in enumerate(recommendations, 1):
                    st.info(rec)
                
                # Top 5 campañas
                st.markdown("### 📈 Ranking de Campañas")
                for i, camp in enumerate(analysis['summary'][:5], 1):
                    with st.expander(f"{i}. {camp['campaign']} - ${camp['total_value']:,.0f}"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Oportunidades", camp['total_opportunities'])
                            st.metric("Ganadas", camp['won_opportunities'])
                        with col2:
                            st.metric("Conversión", f"{camp['conversion_rate']:.1f}%")
                            st.metric("Win Rate", f"{camp['win_rate']:.1f}%")
                        
                        if camp['top_opps']:
                            st.markdown("**Top Oportunidades:**")
                            for opp in camp['top_opps'][:3]:
                                st.caption(f"• {opp.get('name', 'N/A')} - ${float(opp.get('monetaryValue', 0) or 0):,.0f}")
                                
            except Exception as e:
                st.error(f"Error en análisis de campañas: {str(e)}")
        
        # ============ SECCIÓN 2: LEAD INTELLIGENCE ============
        with st.expander("🔍 Lead Intelligence & Propensidad", expanded=True):
            try:
                # Análisis de fuentes
                source_analysis = LeadIntelligence.analyze_lead_source_value(filtered_opps)
                
                if source_analysis['best_source']:
                    st.markdown(f"### 🏆 Mejor Fuente: **{source_analysis['best_source']}")
                    best_metrics = source_analysis['best_source_metrics']
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Leads", best_metrics['count'])
                    with col2:
                        st.metric("Valor Promedio", f"${best_metrics['avg_value']:,.0f}")
                    with col3:
                        st.metric("Valor Total", f"${best_metrics['total_value']:,.0f}")
                    with col4:
                        st.metric("Conversión", f"{best_metrics['conversion_rate']:.1f}%")
                
                # Top leads por propensidad
                st.markdown("### 🎯 Top 10 Leads - Propensidad a Compra")
                
                scored_opps = []
                for opp in filtered_opps[:50]:  # Analizar top 50
                    propensity = LeadIntelligence.predict_propensity_to_buy(opp)
                    scored_opps.append({
                        'name': opp.get('name', 'Sin nombre'),
                        'contact': opp.get('contactName', 'N/A'),
                        'broker': opp.get('assignedUserName', 'N/A'),
                        'value': float(opp.get('monetaryValue', 0) or 0),
                        'stage': opp.get('pipelineStageName', 'N/A'),
                        **propensity
                    })
                
                top_10 = sorted(scored_opps, key=lambda x: x['propensity_score'], reverse=True)[:10]
                
                for i, lead in enumerate(top_10, 1):
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.write(f"**#{i}** {lead['name']} ({lead['contact']})")
                        st.caption(f"🏢 {lead['broker']} | 💰 ${lead['value']:,.0f} | 📊 {lead['stage']}")
                        st.caption(lead['recommendation'])
                    with col2:
                        st.metric("Score", f"{lead['propensity_score']:.0f}", delta=None)
                    with col3:
                        st.write(lead['category'])
                    
                    st.divider()
                        
            except Exception as e:
                st.error(f"Error en Lead Intelligence: {str(e)}")
        
        # ============ SECCIÓN 3: DATA HEALTH CHECK ============
        with st.expander("⚠️ Data Health & Atribución de Campañas", expanded=False):
            st.markdown("""
            ### ✅ DATOS DISPONIBLES VÍA MCP (Sistema Actual):
            
            Tu app usa **MCP de GoHighLevel (21 herramientas certificadas)** que SÍ expone:
            - **Tags de Contacto**: contact.tags → puedes filtrar por "fb-campaign-xyz", "google-ads"
            - **Custom Fields**: contact.customFields → campos configurables tipo "Campaign Source"
            - **Conversaciones Completas**: Primer mensaje indica cómo llegó el lead
            - **Notas del Contacto**: contact.notes → primer touchpoint documentado
            
            ### 🎯 ATRIBUCIÓN DE CAMPAÑAS - Implementación:
            
            **Opción 1 - Tags (Más Simple):**
            ```
            - Etiqueta contactos al crearlos: "fb-campaign-1", "google-ads", "referral"
            - Sistema automáticamente agrupa por tag
            - Visible en dashboard como "Mejor Campaña: fb-campaign-1"
            ```
            
            **Opción 2 - Custom Fields (Más Escalable):**
            ```
            - Ve a GHL → Settings → Contacts → Custom Fields
            - Crea field: "Campaign Source" (tipo texto)
            - Asigna al crear leads
            - Sistema lee: contact.customFields['Campaign Source']
            ```
            
            **Opción 3 - Conversaciones (Fuente de Verdad):**
            ```
            - Primera interacción = primer touchpoint
            - Sistema puede parsear de primer mensaje
            ```
            
            ### 📊 Cómo Encontrar de Dónde Vino Joe Cherian:
            1. Ve a GHL → Busca contacto Joe Cherian
            2. Pestaña "Contact" → busca:
               - **Tags**: busca patrones como "facebook", "campaign", "source"
               - **Custom Fields**: revisa campo "Campaign Source" o similar
               - **Notas**: primer contacto documentado
            3. O revisa **Conversations** → primer mensaje será el primer touchpoint
            
            ### ⚡ Próximos Pasos:
            1. Implementa **tagging automático** en GHL flujos
            2. O configura **custom field "Campaign Source"**
            3. Dashboard automáticamente reconocerá y reportará campañas
            
            **Sin acción**: Solo ves por broker (porque es lo disponible de oportunidades)
            **Con acción**: Ves por campaña, ROI por fuente, mejor lead source → **Decisiones estratégicas**
            """)
    
    def _render_alerts(self):
        """Muestra alertas y urgencias"""
        st.markdown("### 🚨 Alertas y Urgencias")
        
        # Obtener datos
        opportunities = InteractiveReportState.get_cached_data('opportunities')
        if opportunities is None:
            with st.spinner("Analizando alertas..."):
                result = self.ghl_client.get_all_team_opportunities(
                    user_ids=self.broker_ids,
                    pipeline_id=self.pipeline_id,
                    max_results_per_user=100
                )
                opportunities = result.get('opportunities', [])
                InteractiveReportState.cache_data('opportunities', opportunities)
        
        # Aplicar filtros
        filtered_opps = self._apply_filters(opportunities)
        
        # Alertas de alto valor (top 5)
        high_value_opps = sorted(
            [opp for opp in filtered_opps if opp.get('status') == 'open'],
            key=lambda x: float(x.get('monetaryValue', 0) or 0),
            reverse=True
        )[:5]
        
        if high_value_opps:
            st.markdown("#### 💰 Oportunidades de Alto Valor (Atención Prioritaria)")
            for i, opp in enumerate(high_value_opps, 1):
                value = float(opp.get('monetaryValue', 0) or 0)
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.warning(
                        f"**{opp.get('name', 'Sin nombre')}** - ${value:,.0f}\n\n"
                        f"Broker: {opp.get('assignedUserName', 'N/A')} | "
                        f"Etapa: {opp.get('pipelineStageName', 'N/A')}"
                    )
                with col2:
                    if st.button("Ver", key=f"alert_high_{i}"):
                        InteractiveReportState.set_drill_down({'opportunity_id': opp.get('id'), 'opportunity': opp})
                        InteractiveReportState.set_step(2)
                        st.rerun()
        else:
            st.info("No hay oportunidades de alto valor abiertas actualmente")
        
        # Alertas de aging (oportunidades antiguas sin cambios)
        st.markdown("#### ⏰ Oportunidades con Aging Crítico")
        now = datetime.now()
        aging_opps = []
        
        for opp in filtered_opps:
            if opp.get('status') != 'open':
                continue
            
            date_added = opp.get('dateAdded')
            if date_added:
                try:
                    # Parse ISO datetime
                    created_date = datetime.fromisoformat(date_added.replace('Z', '+00:00'))
                    days_old = (now - created_date.replace(tzinfo=None)).days
                    
                    if days_old > 30:  # Más de 30 días
                        aging_opps.append({
                            'opp': opp,
                            'days_old': days_old
                        })
                except:
                    pass
        
        if aging_opps:
            aging_opps_sorted = sorted(aging_opps, key=lambda x: x['days_old'], reverse=True)[:5]
            for i, item in enumerate(aging_opps_sorted, 1):
                opp = item['opp']
                days_old = item['days_old']
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.error(
                        f"**{opp.get('name', 'Sin nombre')}** - {days_old} días sin movimiento\n\n"
                        f"Broker: {opp.get('assignedUserName', 'N/A')} | "
                        f"Valor: ${float(opp.get('monetaryValue', 0) or 0):,.0f}"
                    )
                with col2:
                    if st.button("Ver", key=f"alert_aging_{i}"):
                        InteractiveReportState.set_drill_down({'opportunity_id': opp.get('id'), 'opportunity': opp})
                        InteractiveReportState.set_step(2)
                        st.rerun()
        else:
            st.success("No hay oportunidades con aging crítico")
        
        # Resumen
        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Alertas Alto Valor", len(high_value_opps))
        with col2:
            st.metric("Alertas Aging", len(aging_opps))
        with col3:
            st.metric("Total Alertas", len(high_value_opps) + len(aging_opps))
    
    def _render_drill_down(self):
        """Renderiza vista de drill-down"""
        st.markdown("## 🔍 Vista Detallada")
        
        context = st.session_state.interactive_report.get('drill_down_context')
        
        if context and 'opportunity_id' in context:
            self._render_opportunity_detail(context['opportunity'])
        elif context and 'broker_id' in context:
            self._render_broker_detail(context['broker_id'], context['broker_name'])
        elif context and 'stage_id' in context:
            self._render_stage_detail(context['stage_id'], context['stage_name'], context['opportunities'])
        
        if st.button("← Volver al overview"):
            InteractiveReportState.set_step(1)
            InteractiveReportState.set_drill_down(None)
            st.rerun()
    
    def _render_stage_detail(self, stage_id: str, stage_name: str, opportunities: List[Dict]):
        """Muestra detalles de una etapa específica"""
        st.markdown(f"### Etapa: {stage_name}")
        
        total_value = sum(float(opp.get('monetaryValue', 0) or 0) for opp in opportunities)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Oportunidades", len(opportunities))
        with col2:
            st.metric("Valor Total", f"${total_value:,.0f}")
        
        st.divider()
        
        # Listar todas las oportunidades
        st.markdown("### 📋 Todas las Oportunidades")
        for opp in sorted(opportunities, key=lambda x: float(x.get('monetaryValue', 0) or 0), reverse=True):
            with st.expander(f"{opp.get('name', 'Sin nombre')} - ${float(opp.get('monetaryValue', 0) or 0):,.0f}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Estado:** {opp.get('status', 'N/A')}")
                    st.write(f"**Broker:** {opp.get('assignedUserName', 'N/A')}")
                with col2:
                    st.write(f"**Contacto:** {opp.get('contactName', 'N/A')}")
                    st.write(f"**Creada:** {opp.get('dateAdded', 'N/A')[:10] if opp.get('dateAdded') else 'N/A'}")
    
    def _render_opportunity_detail(self, opp: Dict):
        """Muestra detalles completos de una oportunidad"""
        st.markdown(f"### Oportunidad: {opp.get('name', 'Sin nombre')}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Información General**")
            st.write(f"ID: {opp.get('id', 'N/A')}")
            st.write(f"Estado: {opp.get('status', 'N/A')}")
            st.write(f"Valor: ${float(opp.get('monetaryValue', 0) or 0):,.0f}")
            st.write(f"Etapa: {opp.get('pipelineStageName', 'N/A')}")
        
        with col2:
            st.markdown("**Asignación**")
            st.write(f"Broker: {opp.get('assignedUserName', 'N/A')}")
            st.write(f"Contacto: {opp.get('contactName', 'N/A')}")
            st.write(f"Creada: {opp.get('dateAdded', 'N/A')[:10] if opp.get('dateAdded') else 'N/A'}")
        
        st.markdown("**Datos Completos (JSON)**")
        st.json(opp)
    
    def _render_broker_detail(self, broker_id: str, broker_name: str):
        """Muestra detalles de un broker específico"""
        st.markdown(f"### Broker: {broker_name}")
        
        opportunities = InteractiveReportState.get_cached_data('opportunities') or []
        broker_opps = [opp for opp in opportunities if opp.get('assigned_user_id') == broker_id]
        
        # Aplicar filtros
        filtered_opps = self._apply_filters(broker_opps)
        
        st.metric("Oportunidades", len(filtered_opps))
        
        # Listar oportunidades
        for opp in sorted(filtered_opps, key=lambda x: float(x.get('monetaryValue', 0) or 0), reverse=True)[:20]:
            st.write(f"- {opp.get('name', 'Sin nombre')} - ${float(opp.get('monetaryValue', 0) or 0):,.0f} - {opp.get('status', 'N/A')}")
    
    def _apply_filters(self, opportunities: List[Dict]) -> List[Dict]:
        """Aplica filtros a las oportunidades"""
        filtered = opportunities.copy()
        
        # Filtro de fechas
        start_date = InteractiveReportState.get_filter('start_date')
        end_date = InteractiveReportState.get_filter('end_date')
        
        if start_date or end_date:
            date_filtered = []
            for opp in filtered:
                date_added = opp.get('dateAdded')
                if date_added:
                    try:
                        opp_date = datetime.fromisoformat(date_added.replace('Z', '+00:00')).replace(tzinfo=None).date()
                        
                        if start_date and end_date:
                            if start_date <= opp_date <= end_date:
                                date_filtered.append(opp)
                        elif start_date:
                            if opp_date >= start_date:
                                date_filtered.append(opp)
                        elif end_date:
                            if opp_date <= end_date:
                                date_filtered.append(opp)
                    except:
                        # Si hay error parseando fecha, incluir la opp
                        date_filtered.append(opp)
                else:
                    # Si no tiene fecha, incluir la opp
                    date_filtered.append(opp)
            filtered = date_filtered
        
        # Filtro de valor mínimo
        min_value = InteractiveReportState.get_filter('min_value', 0)
        if min_value > 0:
            filtered = [opp for opp in filtered if float(opp.get('monetaryValue', 0) or 0) >= min_value]
        
        # Filtro de estado
        status = InteractiveReportState.get_filter('status')
        if status:
            filtered = [opp for opp in filtered if opp.get('status') == status]
        
        # Filtro de brokers (si está configurado)
        broker_filter = InteractiveReportState.get_filter('broker_ids')
        if broker_filter and len(broker_filter) > 0:
            filtered = [opp for opp in filtered if opp.get('assigned_user_id') in broker_filter]
        
        return filtered


class BrokerInteractiveAssistant:
    """
    Asistente interactivo para brokers
    Enfoque: Leads individuales con contexto completo (conversaciones, custom fields, tags)
    """
    
    def __init__(self, ghl_client, broker_id: str, broker_name: str, pipeline_id: str):
        self.ghl_client = ghl_client
        self.broker_id = broker_id
        self.broker_name = broker_name
        self.pipeline_id = pipeline_id
    
    def render(self):
        """Renderiza el asistente interactivo"""
        InteractiveReportState.init_state()
        
        state = st.session_state.interactive_report
        
        if not state['active'] or state['type'] != 'broker_assistant':
            self._render_welcome()
        else:
            step = state.get('step', 0)
            
            if step == 0:
                self._render_leads_overview()
            elif step == 1:
                self._render_lead_detail()
    
    def _render_welcome(self):
        """Pantalla de bienvenida del asistente"""
        st.markdown(f"## 🎯 Asistente de Leads - {self.broker_name}")
        st.markdown("""
        Este asistente te ayuda a gestionar tus leads de manera más efectiva.
        Próximamente incluirá análisis de conversaciones y recomendaciones personalizadas.
        """)
        
        if st.button("Ver Mis Leads", use_container_width=True, type="primary"):
            InteractiveReportState.start_report('broker_assistant')
            st.rerun()
        
        if st.button("❌ Cerrar Asistente"):
            InteractiveReportState.clear()
            st.rerun()
    
    def _render_leads_overview(self):
        """Muestra overview de leads del broker"""
        st.markdown(f"## 🎯 Mis Leads - {self.broker_name}")
        
        # Obtener datos
        opportunities = InteractiveReportState.get_cached_data('broker_opportunities')
        if opportunities is None:
            with st.spinner("Cargando tus leads..."):
                result = self.ghl_client.search_opportunities_paginated(
                    pipeline_id=self.pipeline_id,
                    assigned_to=self.broker_id,
                    max_results=100
                )
                opportunities = result.get('opportunities', [])
                InteractiveReportState.cache_data('broker_opportunities', opportunities)
        
        # Filtros simples (persistentes)
        with st.expander("🔍 Filtros", expanded=False):
            # Leer valores previos
            prev_status = InteractiveReportState.get_filter('broker_status', 'all')
            prev_min_value = InteractiveReportState.get_filter('broker_min_value', 0)
            
            col1, col2 = st.columns(2)
            with col1:
                status_options = ["all", "open", "won", "lost"]
                status_index = status_options.index(prev_status) if prev_status in status_options else 0
                status_filter = st.selectbox(
                    "Estado",
                    options=status_options,
                    index=status_index,
                    key="broker_status_filter"
                )
                InteractiveReportState.set_filter('broker_status', status_filter)
            with col2:
                min_value = st.number_input(
                    "Valor mínimo",
                    min_value=0,
                    value=int(prev_min_value),
                    step=1000,
                    key="broker_min_value"
                )
                InteractiveReportState.set_filter('broker_min_value', min_value)
        
        # Aplicar filtros
        filtered_opps = opportunities
        if status_filter != "all":
            filtered_opps = [opp for opp in filtered_opps if opp.get('status') == status_filter]
        if min_value > 0:
            filtered_opps = [opp for opp in filtered_opps if float(opp.get('monetaryValue', 0) or 0) >= min_value]
        
        # Métricas
        total_value = sum(float(opp.get('monetaryValue', 0) or 0) for opp in filtered_opps)
        open_opps = [opp for opp in filtered_opps if opp.get('status') == 'open']
        won_opps = [opp for opp in filtered_opps if opp.get('status') == 'won']
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Leads", len(filtered_opps))
        with col2:
            st.metric("Valor Pipeline", f"${total_value:,.0f}")
        with col3:
            st.metric("Tasa Conversión", f"{(len(won_opps)/len(filtered_opps)*100) if len(filtered_opps) > 0 else 0:.1f}%")
        
        st.divider()
        
        # Listar leads
        st.markdown("### 📋 Tus Leads")
        
        if not filtered_opps:
            st.info("No hay leads que coincidan con los filtros seleccionados")
        else:
            sorted_opps = sorted(
                filtered_opps,
                key=lambda x: float(x.get('monetaryValue', 0) or 0),
                reverse=True
            )
            
            for i, opp in enumerate(sorted_opps[:20], 1):
                status_emoji = {
                    'open': '🟢',
                    'won': '✅',
                    'lost': '❌',
                    'abandoned': '⚠️'
                }.get(opp.get('status', 'open'), '⚪')
                
                with st.expander(
                    f"{status_emoji} {opp.get('name', 'Sin nombre')} - ${float(opp.get('monetaryValue', 0) or 0):,.0f}",
                    expanded=(i <= 5)
                ):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Estado:** {opp.get('status', 'N/A')}")
                        st.write(f"**Etapa:** {opp.get('pipelineStageName', 'N/A')}")
                    with col2:
                        st.write(f"**Contacto:** {opp.get('contactName', 'N/A')}")
                        st.write(f"**Creada:** {opp.get('dateAdded', 'N/A')[:10] if opp.get('dateAdded') else 'N/A'}")
                    
                    if st.button(f"Ver análisis detallado", key=f"lead_detail_{opp.get('id', i)}"):
                        InteractiveReportState.set_drill_down({'lead': opp})
                        InteractiveReportState.set_step(1)
                        st.rerun()
        
        st.divider()
        if st.button("❌ Cerrar Asistente"):
            InteractiveReportState.clear()
            st.rerun()
    
    def _render_lead_detail(self):
        """Muestra detalles completos de un lead"""
        st.markdown("## 🔍 Análisis Detallado del Lead")
        
        context = st.session_state.interactive_report.get('drill_down_context')
        if not context or 'lead' not in context:
            st.error("No se encontró información del lead")
            if st.button("← Volver"):
                InteractiveReportState.set_step(0)
                st.rerun()
            return
        
        lead = context['lead']
        
        st.markdown(f"### {lead.get('name', 'Sin nombre')}")
        
        # Información básica
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Valor", f"${float(lead.get('monetaryValue', 0) or 0):,.0f}")
        with col2:
            st.metric("Estado", lead.get('status', 'N/A'))
        with col3:
            st.metric("Etapa", lead.get('pipelineStageName', 'N/A')[:20])
        
        st.divider()
        
        # Detalles completos
        tab1, tab2 = st.tabs(["📋 Información", "🔮 AI Intelligence (Próximamente)"])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Contacto**")
                st.write(f"Nombre: {lead.get('contactName', 'N/A')}")
                st.write(f"ID: {lead.get('contactId', 'N/A')}")
            
            with col2:
                st.markdown("**Timeline**")
                st.write(f"Creada: {lead.get('dateAdded', 'N/A')[:10] if lead.get('dateAdded') else 'N/A'}")
                st.write(f"Actualizada: {lead.get('lastStatusChangeAt', 'N/A')[:10] if lead.get('lastStatusChangeAt') else 'N/A'}")
            
            st.markdown("**Datos Completos (JSON)**")
            st.json(lead)
        
        with tab2:
            st.info("🚧 Próximamente: Análisis de conversaciones, scripts personalizados, recomendaciones AI")
        
        if st.button("← Volver a Mis Leads"):
            InteractiveReportState.set_step(0)
            InteractiveReportState.set_drill_down(None)
            st.rerun()
