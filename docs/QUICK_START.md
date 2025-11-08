# Quick Start Guide

## Prerequisites

1. **PostgreSQL** installed and running
2. **Python 3.12+** installed
3. **uv** package manager installed

## Setup Steps

### 1. Configure Database Credentials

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

### 2. Install Dependencies

```bash
uv sync
```

### 3. Start the Application

```bash
uv run uvicorn main:app --reload
```

The application will:
- ✅ Connect to PostgreSQL
- ✅ Create `knowledge_management` database
- ✅ Create `users` table
- ✅ Start the API server on `http://localhost:8000`

## API Endpoints

### Create User
```bash
curl -X POST "http://localhost:8000/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30
  }'
```

### Get All Users
```bash
curl "http://localhost:8000/users/"
```

### Get User by ID
```bash
curl "http://localhost:8000/users/1"
```

### Update User
```bash
curl -X PUT "http://localhost:8000/users/1" \
  -H "Content-Type: application/json" \
  -d '{
    "age": 31
  }'
```

### Delete User
```bash
curl -X DELETE "http://localhost:8000/users/1"
```

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
knowledge-agent/
├── app/
│   ├── config/
│   │   └── db_config.py              # Database configuration
│   ├── db/
│   │   └── initializer.py            # Database initializer
│   ├── models/
│   │   └── user.py                   # User data models
│   ├── routes/
│   │   └── user.py                   # User API endpoints
│   ├── services/
│   │   ├── user_service.py           # Business logic
│   │   └── user_storage.py           # PostgreSQL storage
│   └── initializer.py                # App initializer
├── db_config.json                    # Database credentials
├── main.py                           # FastAPI app
└── requirements.txt                  # Dependencies
```

## Key Features

✅ **PostgreSQL Database** - Persistent data storage
✅ **Auto Initialization** - Database created on startup
✅ **CRUD Operations** - Full user management
✅ **Error Handling** - Comprehensive error management
✅ **Logging** - Detailed application logs
✅ **API Documentation** - Interactive Swagger UI

## Troubleshooting

### PostgreSQL Connection Error
```
Failed to connect to PostgreSQL server
```
- Ensure PostgreSQL is running
- Check credentials in `db_config.json`
- Verify host and port

### Database Already Exists
```
Database 'knowledge_management' already exists.
```
- This is normal on subsequent runs
- Application will skip database creation

### Email Already Exists
```
duplicate key value violates unique constraint
```
- Email must be unique
- Use a different email address

## Documentation

- `docs/DATABASE_SETUP.md` - Detailed database setup
- `docs/MIGRATION_GUIDE.md` - Migration from JSON to PostgreSQL
- `docs/QUICK_START.md` - This file

## Next Steps

1. Test the API using Swagger UI at `/docs`
2. Create some users
3. Query and update users
4. Explore the codebase structure
5. Add more resources (products, orders, etc.)

