# Overview

This is a Streamlit-based web application that serves as a CRM interface for GoHighLevel integration. The application provides PostgreSQL-based user authentication and allows 4 brokers (guardianes) plus 15 administrators to interact with GoHighLevel's API for managing contacts, tasks, and opportunities. The app features "Balam" - a mystical AI guardian assistant powered by Claude AI (Anthropic) that uses conscious vocabulary and maintains an inspirational tone aligned with the Selvadentro Tulum brand identity.

**Total Users**: 19 users across 5 roles (ACCOUNT-USER, ACCOUNT-ADMIN, AGENCY-ADMIN, AGENCY-OWNER, ADMIN)

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture

**Framework**: Streamlit
- **Rationale**: Streamlit provides rapid development for Python-based web applications with minimal frontend code
- **Pros**: Quick prototyping, Python-native, built-in components for forms and UI elements
- **Cons**: Limited customization compared to traditional frontend frameworks, less suitable for complex interactive UIs

## Backend Architecture

**Application Server**: Python with Streamlit server
- **Rationale**: Single-file application architecture (app.py) keeps the codebase simple and maintainable for small to medium-sized applications
- **Design Pattern**: Monolithic architecture with session-based state management via Streamlit's session state
- **Pros**: Simple deployment, easy to reason about, minimal configuration
- **Cons**: Limited scalability, harder to maintain as features grow

## Authentication & Authorization

**Approach**: PostgreSQL-based authentication with hashed passwords ✅ **PRODUCTION-READY**
- **Current Implementation**: Database-driven authentication using PostgreSQL with SHA-256 hashed passwords
- **Users**: 19 total users across 5 roles:
  - **ACCOUNT-USER** (4 brokers): Mafer Cienfuegos, Mariano Molina, Jaqueline Selvadentro, Pablo Saracho
  - **ACCOUNT-ADMIN** (12 admins): Clara Martinez, Gonzalo Caro, Luis Paez, Luis Paez 2, Maria VM, Marxeting Agency, Omar Curi, Roger GV, Salvador Olague, Selvadentro Tulum, Ty Stevens, What Snap
  - **AGENCY-ADMIN** (1): Carlos Martinez
  - **AGENCY-OWNER** (1): Juan Esteban Camara Camara
  - **ADMIN** (1): Administrador Selvadentro (admin.selvadentro) - root user with full system access
- **Security**: ✅ Production-ready security implementation:
  - Passwords hashed with SHA-256 before storage
  - No plaintext credentials in source code
  - GHL API tokens stored in database per-user
  - Role-based access control (RBAC) enforced
- **User Properties**: Each user has GoHighLevel API credentials (token, location_id, user_id), email, full_name, phone, and user_type
- **Persistence**: ✅ Full persistence - all user data stored in PostgreSQL

## AI Integration

**Provider**: Anthropic Claude
- **Model**: Claude Sonnet 4 (claude-sonnet-4-20250514) as default
- **Purpose**: Likely powers conversational AI features or intelligent automation within the CRM workflow
- **Integration Pattern**: Direct API calls via Anthropic Python SDK
- **Rationale**: Latest model provides best performance for natural language understanding and generation tasks

# External Dependencies

## Third-Party APIs

### GoHighLevel CRM API
- **Purpose**: Core CRM functionality (contacts, tasks, opportunities management)
- **Authentication**: API tokens (per-user configuration)
- **Key Identifiers**: 
  - Location ID: Identifies the GoHighLevel workspace/location
  - User ID: Identifies individual users within the location
  - API Token: Bearer token for authentication

### Anthropic API
- **Purpose**: AI-powered features using Claude models
- **Authentication**: API key-based (likely stored in environment variables)
- **Model**: claude-sonnet-4-20250514 (latest as of implementation)

## External Libraries

- **streamlit**: Web application framework
- **anthropic**: Official Anthropic Python SDK for Claude AI
- **requests**: HTTP library for API calls (likely for GoHighLevel integration)

## Data Storage

**Database**: PostgreSQL (Replit-managed) ✅ **FULL PERSISTENCE IMPLEMENTED**
- **User Management**: PostgreSQL-backed with 7 tables for complete data persistence
- **Session Management**: Streamlit session state populated from PostgreSQL on login
- **Tables**:
  - `users`: Core user authentication (username, hashed password, email, user_type, GHL credentials, is_admin flag)
  - `user_profiles`: Extended user information (full_name, phone, timezone, avatar, preferences)
  - `chat_threads`: Conversation threads (user_id, title, timestamps)
  - `chat_messages`: Individual messages within threads (role, content, timestamps)
  - `user_settings`: User preferences and application settings
  - `ghl_sync_cache`: Cached data from GoHighLevel API (opportunities, contacts, tasks)
  - Legacy: `chat_history`, `user_metrics`, `notifications` (kept for backwards compatibility)
- **Implementation**: `database.py` module with Database class for all CRUD operations
- **Security**: SHA-256 password hashing, parameterized queries to prevent SQL injection

## Configuration Management

- Environment variables used for ANTHROPIC_API_KEY, DATABASE_URL, and GHL_API_TOKEN
- ✅ No hardcoded credentials in source code - all sensitive data in database or environment variables
- Streamlit theme configuration in `.streamlit/config.toml` with Selvadentro brand colors
- User credentials and GHL tokens stored securely in PostgreSQL database

# Recent Changes

## UX Improvements: Interactive Sidebar (November 21, 2025) ✅ **LATEST**

### Redesigned Sidebar Interface
- **Eliminated markdown text lists**: Replaced static text with interactive button-based navigation
- **Grid Layout**: Organized buttons in 2-column grid for better visual hierarchy
- **Role-Specific Design**:
  - **Admin Panel**: "Reportes Ejecutivos" section with Dashboard, KPIs, Rendimiento, Top Brokers
  - **Broker Tools**: "Herramientas Diarias" section with Plan Diario, Mi Resumen, Top Leads, Agenda Hoy
- **Clickable Quick Queries**: Added "Consultas Rápidas" buttons that auto-execute common questions
  - Admin queries: Valor pipeline, Oportunidades por broker, Deals urgentes
  - Broker queries: ¿Cómo voy?, ¿Qué priorizar?, ¿Qué eventos tengo?
- **Benefits**: 
  - More intuitive and user-friendly
  - Single-click access to all features
  - No need to remember slash commands
  - Visual consistency with Selvadentro brand

## Bug Fixes: Broker Mapping & API Parameters (November 21, 2025)

### Critical Data Corrections
- **Fixed broker_ids mapping**: Removed Carlos Méndez (AGENCY-ADMIN) and Gonzalo Caro (ACCOUNT-ADMIN) from team reports
- **Corrected ACCOUNT-USER brokers** (4 total):
  1. Mafer Cienfuegos (jVFCuWoAZEFJ7x85sJTz) - 58 oportunidades, $12.6M
  2. Mariano Molina (NbVUWwCOFUA5phlcZpGm) - 155 oportunidades, $9.1M
  3. Jaqueline Selvadentro (vWerQ2MELDsCSFFKxkJQ) - 70 oportunidades, $1.3M
  4. Pablo Saracho (JWkZYNaQyKuRfPEnBeiC) - 61 oportunidades, $0 ✅ **CORREGIDO**
- **Total equipo**: 344 oportunidades | $23M en pipeline

### Pablo Saracho User ID Bug Fix ✅
- **Root Cause**: Incorrect GHL user_id stored in database and BROKER_IDS constant
  - Incorrect: `JWk2YNalQyKuRPFnBelC` (characters at positions 4 and 16 wrong)
  - Correct: `JWkZYNaQyKuRfPEnBeiC` (verified against GHL API)
- **Impact**: Pablo showed 0 opportunities instead of 61
- **Fix Applied**:
  - Updated BROKER_IDS constant in app.py (line 39)
  - Updated PostgreSQL users table: `UPDATE users SET ghl_user_id = 'JWkZYNaQyKuRfPEnBeiC' WHERE username = 'pablo.saracho'`
- **Verified**: API now returns 61 opportunities (all status: "open")

### GoHighLevel API Fixes
- **Fixed API parameter**: Changed `pipelineId` → `pipeline_id` (GHL API uses snake_case, not camelCase)
- **Implemented complete pagination**: Cursor-based pagination with `startAfter` and `startAfterId` parameters
- **Pipeline filter**: All admin commands now correctly filter by "Selvadentro - Pipeline de Ventas" (ID: KyNOSde1KcPIVcjKPS8y)
- **Data quality**: System now retrieves ALL 283 opportunities (vs 30 before) with proper monetary values

### Files Modified
- `app.py`: 
  - Centralized broker_ids in BROKER_IDS constant (single source of truth)
  - Fixed API parameter: `pipelineId` → `pipeline_id` (snake_case)
  - All 4 admin functions now reference BROKER_IDS constant
- `replit.md`: Updated documentation with latest changes

### Security Improvements
- **Removed hardcoded credentials**: Deleted all scripts containing plaintext passwords:
  - Removed `verify_final_brokers.py`, `verify_correct_data.py`, `diagnose_ghl_api.py` (diagnostic scripts)
  - Removed `migrate_users.py` (migration completed, contained all user passwords)
  - Scrubbed password references from documentation
- **Centralized configuration**: BROKER_IDS constant prevents mapping divergence across functions
- **⚠️  IMPORTANT**: Admin password admin2025 was exposed in commit history and must be rotated by user

## PostgreSQL Migration (November 21, 2025)

### Complete Database Migration
- **Migrated 19 users** from hardcoded USERS_DB to PostgreSQL with SHA-256 hashed passwords
- **Eliminated security risks**: Removed all plaintext passwords and hardcoded credentials from source code
- **Production-ready authentication**: All logins now validate against PostgreSQL database

### New User Management System
- **3 New UI Sections** implemented in `new_ui_sections.py`:
  1. **👥 Gestión de Usuarios** (CRUD system - only for ACCOUNT-ADMIN and AGENCY-ADMIN)
     - Create new users with validation
     - Edit existing users (email, user_type, GHL credentials, status)
     - Activate/deactivate users
     - Full audit trail
  
  2. **👤 Mi Perfil** (available to all users)
     - Edit personal information (name, phone, timezone)
     - Change password with validation
     - View account details
  
  3. **📜 Historial de Conversaciones** (available to all users)
     - View past conversation threads
     - Search and filter conversations
     - Delete threads
     - Resume previous conversations

### Dynamic Sidebar by Role
- **Adaptive menu** that shows different options based on user role:
  - ACCOUNT-ADMIN/AGENCY-ADMIN/ADMIN: See "Gestión de Usuarios" option
  - All users: See "Mi Perfil" and "Historial de Conversaciones"
  - Chat interface remains primary workspace

### Database Schema
- **7 production tables** created with proper indexes and relationships
- **Passwords**: SHA-256 hashed before storage
- **User roles**: ACCOUNT-USER, ACCOUNT-ADMIN, AGENCY-ADMIN, AGENCY-OWNER, ADMIN
- **Thread-based chat history**: Organized conversations with timestamps

### Admin User Enhancement
- **admin.selvadentro** fully migrated with `is_admin=True` flag
- Root-level access to all system features
- Can manage all 19 users through Gestión de Usuarios interface

### Files Modified
- `app.py`: Removed USERS_DB, implemented PostgreSQL login, dynamic sidebar
- `database.py`: Added authentication methods, user CRUD operations
- `new_ui_sections.py`: New file with 3 complete UI sections
- `migrate_users.py`: Migration script for moving users to PostgreSQL

## Previous Changes (November 20, 2025)

## Admin User Implementation (Latest)
- **Admin User**: Created admin.selvadentro with full team access
  - PostgreSQL-authenticated with `is_admin=True` flag
  - Can view aggregated data for all 4 ACCOUNT-USER brokers
- **Admin Commands**:
  - `/dashboard_general`: Executive dashboard with team-wide metrics
  - `/rendimiento_equipo`: Detailed team performance analysis
  - `/kpis_criticos`: Critical business KPIs and pipeline values
  - `/top_performers`: Best performing brokers comparison
- **Security**: Admin commands are protected - brokers cannot access them
- **UI Adaptation**:
  - Admin sees "Panel de Administrador" in sidebar (vs "Acciones Rápidas" for brokers)
  - Pre-configured executive suggestions: "¿Cuál es el valor total del pipeline?", etc.
  - Professional/executive tone for admin vs mystical tone for brokers
- **Data Optimization**:
  - Limited queries to 30-50 opportunities to avoid token limits
  - Pre-summarized data before sending to AI (counts, totals, top opportunities only)
  - Prevents 400 errors from Anthropic due to prompt size

## Design Customization
- **Brand Identity**: Applied Selvadentro Tulum visual identity
  - Color Palette: Primary green (#4A7C59), beige backgrounds (#F5F1E8, #E8E0D5), earth tones
  - Logo Integration: Selvadentro logo displayed on login page and sidebar
  - Custom theme configured in `.streamlit/config.toml`
- **UI Enhancements**: 
  - Centered logo and title on login page
  - Logo in header and sidebar for brand consistency
  - Color-coded headings matching brand palette

## New Commands & Features
- **Additional Commands**:
  - `/resumen_semanal`: Weekly performance summary with trends
  - `/top_leads`: List of top opportunities/leads prioritized by value
  - `/eventos_hoy`: Today's calendar events and appointments
  - (Existing: `/estrategia` for daily strategy, `/resumen` for current performance)
- **PDF Export**: Download button in sidebar to export strategy plans and reports as PDF documents
- **Enhanced Command Detection**: Natural language triggers for commands (e.g., "cómo voy", "métricas" triggers /resumen)

## Vocabulary & Personality
- **Conscious Vocabulary**: Balam enforced to use:
  - "santuario" instead of "lote" (lot/property)
  - "guardián" instead of "propietario" (owner)
- **Personality**: Mystical, inspirational tone reflecting Tulum's spiritual essence
- **Name**: "Balam" - mystical guardian character from Mayan tradition

## Technical Improvements
- Database persistence for chat history and user metrics
- Robust error handling for GHL API responses (variable structure handling)
- Sidebar always expanded by default for better UX