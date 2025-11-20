# Overview

This is a Streamlit-based web application that serves as a CRM interface for GoHighLevel integration. The application provides user authentication and allows 5 brokers (guardianes) to interact with GoHighLevel's API for managing contacts, tasks, and opportunities. The app features "Balam" - a mystical AI guardian assistant powered by Claude AI (Anthropic) that uses conscious vocabulary and maintains an inspirational tone aligned with the Selvadentro Tulum brand identity.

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

**Approach**: In-memory user database (dictionary-based)
- **Current Implementation**: Hardcoded user credentials in USERS_DB dictionary
- **Users**: 18 total users including:
  - **ACCOUNT-USER**: Mafer Cienfuegos, Mariano Molina, Jaqueline Selvadentro, Pablo Saracho (brokers/sales users)
  - **ACCOUNT-ADMIN**: Clara Martinez, Gonzalo Caro, Luis Paez (2 accounts), Maria VM, Marxeting Agency, Omar Curi, Roger GV, Salvador Olague, Selvadentro Tulum, Ty Stevens, What Snap
  - **AGENCY-ADMIN**: Carlos Martinez
  - **AGENCY-OWNER**: Juan Esteban Camara Camara
  - **ADMIN**: Administrador Selvadentro (admin.selvadentro) - special system admin with team-wide access
- **Security Considerations**: ⚠️ Plaintext password storage and hardcoded API tokens in source code (suitable only for development/demo)
  - **TODO for Production**: Move credentials to environment variables or secure secrets manager
  - **Security Risk**: Current implementation exposes sensitive credentials in version control
- **User Properties**: Each user has associated GoHighLevel API credentials (token, location_id, user_id), email, and user_type classification
- **Limitation**: No persistence - user data resets on application restart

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

**Database**: PostgreSQL (Replit-managed)
- **User Management**: In-memory dictionary (hardcoded for demo)
- **Session Management**: Streamlit session state + PostgreSQL persistence
- **Tables**:
  - `chat_history`: Stores conversation history for all users
  - `user_metrics`: Stores performance metrics and CRM data snapshots
  - `notifications`: Stores proactive notifications for follow-ups and reminders
- **Implementation**: `database.py` module with Database class for all DB operations

## Configuration Management

- Environment variables used for ANTHROPIC_API_KEY and DATABASE_URL
- ⚠️ Hardcoded configuration for user credentials and GHL tokens (development/demo setup)
- Streamlit theme configuration in `.streamlit/config.toml` with Selvadentro brand colors

# Recent Changes (November 20, 2025)

## Admin User Implementation (Latest)
- **Admin User**: Created admin.selvadentro with full team access
  - Credentials: admin.selvadentro / admin2025 (is_admin: true)
  - Can view aggregated data for all 5 brokers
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