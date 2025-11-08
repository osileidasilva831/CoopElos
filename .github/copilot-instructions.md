# CoopElos AI Development Guide

This document provides essential information for AI agents working with the CoopElos codebase.

## Project Overview

CoopElos is a Django-based cooperative management system with the following key components:

- `cooperativa/` - Main application containing member management logic
- `coop_elos_project/` - Core Django project configuration
- `scripts/` - Data management and migration utilities
- `templates/`, `static/` - Frontend assets and templates

## Architecture Patterns

### Data Models

Core domain models in `cooperativa/models.py`:
- `Cooperado` - Cooperative member with extensive profile data
- `AtividadeProfissional` - Professional activities/specialties
- `Documentacao` - Document management for member credentials

### Authentication & Security

- Custom user authentication using Django's built-in auth system
- Environment-based configuration via python-dotenv
- Login required for member management views
- Password reset flow configured in main URLs

### Development Workflow

1. Environment Setup:
   - Python with Django 5.2.8
   - Local sqlite3 database
   - Required packages in `requirements.txt`

2. Local Development:
   ```bash
   python manage.py runserver
   ```

3. Database Operations:
   ```bash
   python manage.py migrate  # Apply migrations
   python manage.py makemigrations  # Create new migrations
   ```

## Key Conventions

### URL Structure
- Public routes under `/`
- Admin interface at `/admin/`
- Authentication at `/login/`, `/logout/`
- Member management under `/cooperativa/`

### Settings
- Development settings in `coop_elos_project/settings.py`
- Environment variables loaded from `.env`
- Debug toolbar enabled in development
- Timezone set to 'America/Sao_Paulo'
- Brazilian Portuguese (pt-br) as default language

### File Management
- Member documents stored in 'documentos/' directory
- Static files served from 'static/' directory
- Templates follow Django's template inheritance using base.html

## Integration Points

1. REST Framework:
   - API endpoints for member data
   - Token authentication for API access

2. Debug Toolbar:
   - Development debugging enabled at `/__debug__/`
   - Only active when `DEBUG=True`

3. Data Scripts:
   - Various utilities in `scripts/` for data management
   - Excel import/export functionality
   - Data verification and analysis tools

## Common Tasks

### Adding New Member Fields
1. Update `cooperativa/models.py`
2. Create and apply migrations
3. Update relevant forms and templates
4. Update admin configuration if needed

### Running Tests
1. Configure test environment
2. Run: `python manage.py test cooperativa`

### Data Management
- Use scripts in `scripts/` directory for bulk operations
- Always backup data before running migrations
- Verify data integrity after imports