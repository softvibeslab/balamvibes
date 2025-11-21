"""
Nuevas secciones de UI para CRUD de usuarios, Mi Perfil e Historial de Conversaciones
"""

import streamlit as st
from database import Database

def show_user_management():
    """CRUD de usuarios - solo ACCOUNT-ADMIN y AGENCY-ADMIN"""
    db = Database()
    
    st.subheader("👥 Gestión de Usuarios")
    st.markdown("Crear, editar y gestionar usuarios del sistema")
    
    tab1, tab2, tab3 = st.tabs(["Crear Usuario", "Lista de Usuarios", "Editar Usuario"])
    
    with tab1:
        st.markdown("### Crear Nuevo Usuario")
        with st.form("create_user_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input("Username (único)", placeholder="ej: juan.perez")
                new_email = st.text_input("Email (único)", placeholder="ej: juan@email.com")
                new_full_name = st.text_input("Nombre Completo", placeholder="ej: Juan Pérez")
            with col2:
                new_password = st.text_input("Contraseña", type="password", placeholder="Contraseña segura")
                new_password_confirm = st.text_input("Confirmar Contraseña", type="password")
                new_user_type = st.selectbox("Tipo de Usuario", 
                    ["ACCOUNT-USER", "ACCOUNT-ADMIN", "AGENCY-ADMIN", "AGENCY-OWNER", "ADMIN"])
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                ghl_token = st.text_input("Token GHL", type="password", placeholder="Opcional")
            with col2:
                ghl_location = st.text_input("Location ID GHL", placeholder="Opcional")
            with col3:
                ghl_user = st.text_input("User ID GHL", placeholder="Opcional")
            
            create_submit = st.form_submit_button("Crear Usuario", use_container_width=True)
            
            if create_submit:
                if not new_username or not new_email or not new_password:
                    st.error("❌ Username, email y contraseña son requeridos")
                elif new_password != new_password_confirm:
                    st.error("❌ Las contraseñas no coinciden")
                elif len(new_password) < 6:
                    st.error("❌ La contraseña debe tener al menos 6 caracteres")
                else:
                    success, user_id = db.create_user(
                        username=new_username,
                        password=new_password,
                        email=new_email,
                        user_type=new_user_type,
                        ghl_api_token=ghl_token or None,
                        ghl_location_id=ghl_location or None,
                        ghl_user_id=ghl_user or None,
                        full_name=new_full_name
                    )
                    if success:
                        st.success(f"✅ Usuario '{new_username}' creado exitosamente")
                        st.rerun()
                    else:
                        st.error(f"❌ Error al crear usuario: {user_id}")
    
    with tab2:
        st.markdown("### Lista de Usuarios")
        users = db.get_all_users()
        
        if users:
            for user in users:
                with st.container(border=True):
                    col1, col2, col3 = st.columns([2, 2, 1])
                    with col1:
                        st.markdown(f"**{user.get('full_name', user['username'])}**")
                        st.caption(f"@{user['username']}")
                    with col2:
                        st.caption(f"📧 {user['email']}")
                        st.caption(f"🏷️ {user['user_type']}")
                    with col3:
                        status_text = "✅ Activo" if user.get('is_active', True) else "🔴 Inactivo"
                        st.caption(status_text)
        else:
            st.info("No hay usuarios creados aún")
    
    with tab3:
        st.markdown("### Editar Usuario")
        users = db.get_all_users()
        if users:
            user_options = {f"{u['full_name']} (@{u['username']})": u['id'] for u in users}
            selected_user_name = st.selectbox("Selecciona usuario a editar", list(user_options.keys()))
            selected_user_id = user_options[selected_user_name]
            
            user = db.get_user_by_id(selected_user_id)
            
            with st.form("edit_user_form"):
                col1, col2 = st.columns(2)
                with col1:
                    edit_email = st.text_input("Email", value=user.get('email', ''))
                    edit_full_name = st.text_input("Nombre Completo", value=user.get('full_name', ''))
                with col2:
                    edit_user_type = st.selectbox("Tipo de Usuario", 
                        ["ACCOUNT-USER", "ACCOUNT-ADMIN", "AGENCY-ADMIN", "AGENCY-OWNER", "ADMIN"],
                        index=["ACCOUNT-USER", "ACCOUNT-ADMIN", "AGENCY-ADMIN", "AGENCY-OWNER", "ADMIN"].index(user.get('user_type', 'ACCOUNT-USER')))
                    edit_is_active = st.checkbox("Usuario Activo", value=user.get('is_active', True))
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    edit_ghl_token = st.text_input("Token GHL", value=user.get('ghl_api_token', '') or '', type="password", placeholder="Dejar vacío para no cambiar")
                with col2:
                    edit_ghl_location = st.text_input("Location ID", value=user.get('ghl_location_id', '') or '')
                with col3:
                    edit_ghl_user = st.text_input("User ID", value=user.get('ghl_user_id', '') or '')
                
                edit_submit = st.form_submit_button("Guardar Cambios", use_container_width=True)
                
                if edit_submit:
                    db.update_user(
                        selected_user_id,
                        email=edit_email,
                        user_type=edit_user_type,
                        is_active=edit_is_active,
                        ghl_api_token=edit_ghl_token or user.get('ghl_api_token'),
                        ghl_location_id=edit_ghl_location,
                        ghl_user_id=edit_ghl_user
                    )
                    db.update_user_profile(selected_user_id, full_name=edit_full_name)
                    st.success("✅ Usuario actualizado")
                    st.rerun()

def show_my_profile():
    """Mi Perfil - disponible para todos"""
    db = Database()
    
    st.subheader("👤 Mi Perfil")
    
    user_id = st.session_state.get('user_id')
    if not user_id:
        st.error("Usuario no identificado")
        return
    
    user = db.get_user_by_id(user_id)
    
    tab1, tab2, tab3 = st.tabs(["Información", "Cambiar Contraseña", "Configuración"])
    
    with tab1:
        st.markdown("### Información Personal")
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_full_name = st.text_input("Nombre Completo", value=user.get('full_name', ''))
                new_phone = st.text_input("Teléfono", value=user.get('phone', '') or '', placeholder="+52 999 123 4567")
            with col2:
                st.text_input("Email", value=user.get('email', ''), disabled=True)
                st.text_input("Tipo de Usuario", value=user.get('user_type', ''), disabled=True)
            
            timezone = st.selectbox("Zona Horaria", 
                ["America/Mexico_City", "America/New_York", "America/Los_Angeles", "UTC"],
                index=0 if user.get('timezone') is None else ["America/Mexico_City", "America/New_York", "America/Los_Angeles", "UTC"].index(user.get('timezone', 'America/Mexico_City')))
            
            submit = st.form_submit_button("Guardar Cambios", use_container_width=True)
            
            if submit:
                db.update_user_profile(user_id, full_name=new_full_name, phone=new_phone, timezone=timezone)
                st.success("✅ Perfil actualizado")
                st.rerun()
    
    with tab2:
        st.markdown("### Cambiar Contraseña")
        with st.form("change_password_form"):
            old_pass = st.text_input("Contraseña Actual", type="password")
            new_pass = st.text_input("Nueva Contraseña", type="password", placeholder="Mínimo 6 caracteres")
            confirm_pass = st.text_input("Confirmar Nueva Contraseña", type="password")
            
            submit = st.form_submit_button("Cambiar Contraseña", use_container_width=True)
            
            if submit:
                if len(new_pass) < 6:
                    st.error("❌ La contraseña debe tener al menos 6 caracteres")
                elif new_pass != confirm_pass:
                    st.error("❌ Las contraseñas no coinciden")
                else:
                    success = db.change_password(user_id, old_pass, new_pass)
                    if success:
                        st.success("✅ Contraseña actualizada")
                    else:
                        st.error("❌ Contraseña actual incorrecta")
    
    with tab3:
        show_ghl_configuration()

def show_chat_history():
    """Historial de Conversaciones"""
    db = Database()
    
    st.subheader("📜 Historial de Conversaciones")
    
    user_id = st.session_state.get('user_id')
    if not user_id:
        st.error("Usuario no identificado")
        return
    
    threads = db.get_chat_threads(user_id, limit=50)
    
    if not threads:
        st.info("📭 No hay conversaciones aún. ¡Comienza a chatear con Balam!")
        return
    
    # Buscar/filtrar conversaciones
    col1, col2 = st.columns([3, 1])
    with col1:
        search_term = st.text_input("🔍 Buscar conversaciones...", placeholder="Ej: ventas, estrategia")
    with col2:
        sort_by = st.selectbox("Ordenar por", ["Más reciente", "Más antiguo"])
    
    # Filtrar
    filtered_threads = threads
    if search_term:
        filtered_threads = [t for t in threads if search_term.lower() in (t.get('title', '') or '').lower()]
    
    if sort_by == "Más antiguo":
        filtered_threads = list(reversed(filtered_threads))
    
    # Mostrar threads
    for thread in filtered_threads:
        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                thread_title = thread.get('title') or 'Sin título'
                msg_count = thread.get('message_count', 0)
                created_at = thread.get('created_at', '').split('T')[0] if thread.get('created_at') else 'Unknown'
                
                st.markdown(f"**{thread_title}**")
                st.caption(f"📅 {created_at} · 💬 {msg_count} mensajes")
            
            with col2:
                if st.button("📖 Ver", key=f"view_{thread['id']}", use_container_width=True):
                    st.session_state.selected_thread_id = thread['id']
                    st.session_state.show_thread_detail = True
                    st.rerun()
            
            with col3:
                if st.button("🗑️ Borrar", key=f"delete_{thread['id']}", use_container_width=True):
                    db.delete_chat_thread(thread['id'])
                    st.success("✅ Conversación eliminada")
                    st.rerun()
    
    # Mostrar detalle de thread si está seleccionado
    if st.session_state.get('show_thread_detail') and st.session_state.get('selected_thread_id'):
        st.divider()
        st.markdown("### 📖 Detalle de Conversación")
        
        selected_thread_id = st.session_state.selected_thread_id
        messages = db.get_chat_thread_messages(selected_thread_id)
        
        if messages:
            for msg in messages:
                with st.chat_message(msg['role']):
                    st.markdown(msg['content'])
        
        if st.button("← Volver al listado"):
            st.session_state.show_thread_detail = False
            st.session_state.selected_thread_id = None
            st.rerun()

def show_ghl_configuration():
    """Configuración de GoHighLevel - elegir entre API REST y MCP"""
    from ghl_client_factory import GHLClientFactory
    
    db = Database()
    user_id = st.session_state.get('user_id')
    
    if not user_id:
        st.error("Usuario no identificado")
        return
    
    st.markdown("### ⚙️ Configuración de GoHighLevel")
    st.markdown("Elige cómo obtener datos de GoHighLevel y personaliza tu experiencia")
    
    # Obtener preferencias actuales
    preferences = db.get_user_ghl_preferences(user_id)
    current_client_type = preferences.get('client_type', 'api_rest')
    current_report_style = preferences.get('report_style', 'complete')
    
    # Información sobre los tipos de cliente
    available_types = GHLClientFactory.get_available_types()
    
    st.markdown("#### 🔌 Modo de Conexión a GoHighLevel")
    
    col1, col2 = st.columns(2)
    
    with col1:
        api_data = available_types['api_rest']
        selected_api = st.button(
            f"{api_data['icon']} {api_data['name']}",
            use_container_width=True,
            type="primary" if current_client_type == 'api_rest' else "secondary"
        )
        st.caption(api_data['description'])
        if current_client_type == 'api_rest':
            st.success("✅ Actualmente activo")
    
    with col2:
        mcp_data = available_types['mcp']
        selected_mcp = st.button(
            f"{mcp_data['icon']} {mcp_data['name']}",
            use_container_width=True,
            type="primary" if current_client_type == 'mcp' else "secondary"
        )
        st.caption(mcp_data['description'])
        if current_client_type == 'mcp':
            st.success("✅ Actualmente activo")
    
    # Actualizar si se seleccionó uno nuevo
    if selected_api and current_client_type != 'api_rest':
        db.update_user_ghl_preferences(user_id, {'client_type': 'api_rest'})
        st.success("✅ Cambiado a API REST. Recarga la página para aplicar cambios.")
        st.rerun()
    
    if selected_mcp and current_client_type != 'mcp':
        db.update_user_ghl_preferences(user_id, {'client_type': 'mcp'})
        st.success("✅ Cambiado a MCP. Recarga la página para aplicar cambios.")
        st.rerun()
    
    st.divider()
    
    # Estilo de reportes
    st.markdown("#### 📊 Estilo de Reportes")
    
    col1, col2 = st.columns(2)
    
    with col1:
        selected_complete = st.button(
            "📋 Reporte Completo",
            use_container_width=True,
            type="primary" if current_report_style == 'complete' else "secondary"
        )
        st.caption("Muestra toda la información disponible de una vez")
        if current_report_style == 'complete':
            st.success("✅ Actualmente activo")
    
    with col2:
        selected_interactive = st.button(
            "💬 Reporte Interactivo",
            use_container_width=True,
            type="primary" if current_report_style == 'interactive' else "secondary"
        )
        st.caption("Conversación guiada, información progresiva y relevante")
        if current_report_style == 'interactive':
            st.success("✅ Actualmente activo")
    
    if selected_complete and current_report_style != 'complete':
        db.update_user_ghl_preferences(user_id, {'report_style': 'complete'})
        st.success("✅ Cambiado a Reporte Completo")
        st.rerun()
    
    if selected_interactive and current_report_style != 'interactive':
        db.update_user_ghl_preferences(user_id, {'report_style': 'interactive'})
        st.success("✅ Cambiado a Reporte Interactivo")
        st.rerun()
    
    st.divider()
    
    # Información adicional
    with st.expander("ℹ️ ¿Cuál es la diferencia?"):
        st.markdown("""
        **API REST Directa:**
        - Llamadas HTTP directas a endpoints específicos
        - Más rápido para consultas predefinidas
        - Ideal para reportes estándar
        
        **MCP (Model Context Protocol):**
        - Protocolo unificado con 21 herramientas
        - Más datos y contexto (custom fields, tags, conversaciones)
        - Ideal para exploración dinámica con IA
        - Permite que Claude elija la mejor herramienta según el contexto
        
        **Reporte Completo vs Interactivo:**
        - **Completo**: Muestra todos los datos disponibles inmediatamente
        - **Interactivo**: Pregunta qué deseas ver primero, información progresiva
        """)
    
    # Comparativa (próximamente)
    st.divider()
    st.markdown("#### 🔬 Comparativa de Datos")
    st.info("🚧 Próximamente: Comparar datos obtenidos por API REST vs MCP lado a lado")
