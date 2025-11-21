# Overview

This project is a Streamlit-based CRM interface for GoHighLevel, designed for Selvadentro Tulum. It integrates with GoHighLevel's API to manage contacts, tasks, and opportunities, supported by PostgreSQL-based user authentication for 19 users across 5 roles. A key feature is "Balam," an AI assistant powered by Anthropic's Claude, which provides guidance using conscious vocabulary and an inspirational tone aligned with the brand's identity. The application aims to streamline CRM operations, provide interactive reporting, and enhance user experience for brokers and administrators.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture

**Framework**: Streamlit for rapid web application development with a Python-native approach, focusing on quick prototyping and built-in UI components.

## Backend Architecture

**Application Server**: Python with Streamlit server, utilizing a monolithic architecture with session-based state management via Streamlit's session state for simplicity and maintainability.

## Authentication & Authorization

**Approach**: PostgreSQL-based authentication with SHA-256 hashed passwords and role-based access control (RBAC). User data, including GoHighLevel API credentials, email, full name, phone, and user type, are stored in PostgreSQL. The system supports 19 users across roles like ACCOUNT-USER (brokers), ACCOUNT-ADMIN, AGENCY-ADMIN, AGENCY-OWNER, and a root ADMIN.

## AI Integration

**Provider**: Anthropic Claude (Sonnet 4 model) for AI-powered features, likely for conversational AI and intelligent automation within the CRM workflow, integrated via direct API calls. "Balam" personality uses conscious vocabulary and an inspirational tone.

## UX/UI Design

The application incorporates Selvadentro Tulum's brand identity through a custom Streamlit theme, color palette (primary green, beige backgrounds), and logo integration. The sidebar features an interactive, role-specific design with a 2-column grid layout, eliminating markdown text lists in favor of buttons and clickable quick queries for intuitive navigation.

## Core Features

- **GoHighLevel MCP Integration**: Utilizes an official GoHighLevel MCP client with 21 certified tools (contacts, opportunities, calendars, etc.) for enhanced CRM functionality. A factory pattern allows switching between API REST and MCP based on user preference.
- **Interactive Reports System**: Features a progressive interactive reporting system with drill-down capabilities and advanced filters. Includes specialized views for Admin Dashboards (Top Opportunities, Performance by Broker, Pipeline Overview, Critical Alerts) and Broker Assistants (Lead Overview).
- **User Management System**: Comprehensive CRUD (Create, Read, Update, Delete) system for users, accessible to ACCOUNT-ADMIN and AGENCY-ADMIN roles. Includes "Mi Perfil" for personal information management and "Historial de Conversaciones" for chat history.
- **Dynamic Sidebar**: Menu options adapt based on the user's role, displaying relevant tools and features.
- **Enhanced Command Detection**: Supports natural language triggers for common commands, alongside traditional slash commands.

# External Dependencies

## Third-Party APIs

- **GoHighLevel CRM API**: For core CRM functionalities such as managing contacts, tasks, and opportunities. Authenticated via per-user API tokens, location IDs, and user IDs.
- **Anthropic API**: Provides AI capabilities through Claude models for features like "Balam." Authenticated via API keys.

## External Libraries

- **streamlit**: Web application framework.
- **anthropic**: Official Python SDK for Anthropic Claude AI.
- **requests**: HTTP library for making API calls.

## Data Storage

- **PostgreSQL**: Primary database for all persistent data, including user authentication (hashed passwords), user profiles, chat threads, messages, user settings, and cached GoHighLevel data. It comprises 7 tables designed for complete data persistence and security (e.g., SHA-256 password hashing, parameterized queries).

## Configuration Management

Environment variables are used for sensitive information (ANTHROPIC_API_KEY, DATABASE_URL, GHL_API_TOKEN), ensuring no hardcoded credentials. Streamlit theme configuration is managed in `.streamlit/config.toml`.