# Overview

This is a Streamlit-based web application that serves as a CRM interface for GoHighLevel integration. The application provides user authentication and allows multiple users to interact with GoHighLevel's API for managing contacts, tasks, and other CRM operations. The app uses Claude AI (Anthropic) to potentially power intelligent features or conversational interfaces for CRM management.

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
- **Security Considerations**: Plaintext password storage (suitable only for development/demo)
- **User Properties**: Each user has associated GoHighLevel API credentials (token, location_id, user_id)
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

- Environment variables likely used for sensitive data (API keys)
- Hardcoded configuration for user credentials (development/demo setup)
- Reference to .env.example suggests environment-based configuration pattern