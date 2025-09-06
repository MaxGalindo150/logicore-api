# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

LogiCore API is a warehouse management system built with FastAPI and PostgreSQL. This is an MVP implementation focused on inventory tracking, client management, and billing for a 3PL (third-party logistics) operation.

## Architecture

### Core Structure
- **FastAPI Application**: Modern async Python web framework
- **SQLAlchemy**: ORM with PostgreSQL backend
- **Pydantic**: Data validation and serialization via schemas
- **Alembic**: Database migrations (configured but no migrations exist yet)
- **Service Layer Pattern**: Business logic separated into services with CRUD base classes

### Directory Layout
```
app/
├── api/v1/           # API endpoints (auth, users, clients)
├── core/             # Configuration and security
├── db/               # Database session and base classes  
├── models/           # SQLAlchemy models (User, Client)
├── schemas/          # Pydantic schemas for API contracts
├── services/         # Business logic layer with CRUD operations
└── utils/            # Email utilities
```

### Database Design
The system uses a comprehensive schema defined in `init_db.sql` with:
- **Multi-tenant**: Clients with associated users and products
- **Inventory Management**: Products, inventory tracking, movement history
- **Order Processing**: Inbound/outbound orders with items
- **Billing System**: Hybrid pricing model (base fee + overages)
- **User Roles**: admin, operator, client with role-based access

Key entities: clients → users, products → inventory → movements

## Development Commands

### Database Setup
```bash
# Initialize database with full schema and sample data
./scripts/init-db.sh

# Run with Docker (includes PostgreSQL)
docker-compose up -d
```

### Running the Application
```bash
# Development mode with auto-reload
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Or via Python
python main.py

# Via Docker
docker-compose up api
```

### Testing
```bash
# Run tests
pytest

# Async tests supported via pytest-asyncio
```

## Key Implementation Details

### Authentication & Security
- JWT tokens with configurable expiration (default 8 days)
- Password hashing with bcrypt via passlib
- Role-based access control (client, operator, admin)
- CORS and trusted host middleware configured

### Database Connection
- Connection pooling via SQLAlchemy engine
- Database URL constructed from environment variables
- PostgreSQL-specific features (UUID, enums) extensively used

### Service Pattern
- Base CRUD service (`app/services/base.py`) handles common operations
- Specialized services extend base for entity-specific logic
- Generic typing for type safety across CRUD operations

### Environment Configuration
- Pydantic Settings for type-safe configuration
- Supports .env files with comprehensive defaults
- Separate configs for database, email, security, pagination

## Database Considerations

### Schema Features
- All primary keys use UUID for security and scalability
- Comprehensive enum types for status fields
- Trigger-based `updated_at` timestamp management
- Complex billing calculations via stored procedures
- Client isolation built into data model

### Initial Data
- Admin user: admin@logicore.mx  
- Demo client: "Empresa Demo" (juan@demo.com)
- Default pricing configuration for demo client

### Functions Available
- `get_available_stock(product_id)`: Real-time inventory lookup
- `calculate_monthly_usage(client_id, month)`: Billing calculations with overages

## Testing Strategy
- Uses pytest with async support
- httpx for HTTP client testing
- Test configuration should use separate test database

## Email Integration
- SMTP configuration via environment variables
- Email utilities in `app/utils/email.py`
- Templates use Jinja2

## Docker Configuration
- Multi-stage build optimized for production
- Non-root user for security
- PostgreSQL client tools included
- Volume mounting for development hot reload