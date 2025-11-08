# Knowledge Agent API

A modern FastAPI application for managing user resources with PostgreSQL database integration.

## 🚀 Quick Start

Get started in 3 simple steps:

```bash
# 1. Install dependencies
uv sync

# 2. Configure database (edit db_config.json with your PostgreSQL credentials)
# Already configured with admin/admin

# 3. Start the application
uv run uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## 📚 Documentation

- **[Quick Start Guide](docs/QUICK_START.md)** - Get up and running quickly
- **[Database Setup](docs/DATABASE_SETUP.md)** - Detailed database configuration
- **[Migration Guide](docs/MIGRATION_GUIDE.md)** - JSON to PostgreSQL migration details

## 🎯 Features

✅ **FastAPI** - Modern, fast web framework
✅ **PostgreSQL** - Robust relational database
✅ **Auto Initialization** - Database setup on startup
✅ **CRUD Operations** - Full user management
✅ **Error Handling** - Comprehensive error management
✅ **API Documentation** - Interactive Swagger UI at `/docs`
✅ **Logging** - Detailed application logs

## 📁 Project Structure

```
knowledge-agent/
├── app/
│   ├── config/              # Configuration management
│   ├── db/                  # Database initialization
│   ├── models/              # Data models
│   ├── routes/              # API endpoints
│   └── services/            # Business logic & storage
├── docs/                    # Documentation
├── db_config.json           # Database credentials
├── main.py                  # FastAPI application
└── requirements.txt         # Dependencies
```

## 🔌 API Endpoints

### Users Resource

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users/` | Create a new user |
| GET | `/users/` | Get all users |
| GET | `/users/{id}` | Get a specific user |
| PUT | `/users/{id}` | Update a user |
| DELETE | `/users/{id}` | Delete a user |

## 📖 Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🛠️ Technology Stack

- **Framework**: FastAPI 0.121.0
- **Database**: PostgreSQL with psycopg2
- **ORM**: SQLAlchemy 2.0.44
- **Server**: Uvicorn 0.38.0
- **Package Manager**: uv

## 📋 Prerequisites

- Python 3.12+
- PostgreSQL 12+
- uv package manager

## 🔧 Configuration

Edit `db_config.json` with your PostgreSQL credentials:

```json
{
  "host": "localhost",
  "port": 5432,
  "user": "admin",
  "password": "admin",
  "database": "postgres"
}
```

## 📝 License

This project is part of the Knowledge Agent learning series.
