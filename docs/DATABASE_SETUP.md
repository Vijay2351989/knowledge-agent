# Database Setup Guide

## Overview

The Knowledge Agent API uses PostgreSQL as its database. The application includes an automatic database initializer that runs on startup.

## Prerequisites

1. **PostgreSQL Server** - Must be installed and running
   - Default: `localhost:5432`
   - Can be configured in `db_config.json`

2. **Database Credentials** - Create a `db_config.json` file in the project root

## Configuration

### 1. Create `db_config.json`

Create a file named `db_config.json` in the project root with your PostgreSQL credentials:

```json
{
  "host": "localhost",
  "port": 5432,
  "user": "postgres",
  "password": "postgres",
  "database": "postgres"
}
```

**Configuration Fields:**
- `host` - PostgreSQL server hostname (default: localhost)
- `port` - PostgreSQL server port (default: 5432)
- `user` - PostgreSQL username (default: postgres)
- `password` - PostgreSQL password
- `database` - Default database to connect to (usually "postgres")

## Automatic Initialization

When the FastAPI application starts, it automatically:

1. **Connects to PostgreSQL** using credentials from `db_config.json`
2. **Creates Database** - Creates `knowledge_management` database if it doesn't exist
3. **Creates Schema** - Creates `users` table with the following structure:

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    age INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
```

## Running the Application

### 1. Install Dependencies
```bash
uv sync
```

### 2. Update `db_config.json`
Edit the file with your PostgreSQL credentials

### 3. Start the Application
```bash
uv run uvicorn main:app --reload
```

The application will:
- Initialize the database on startup
- Create the `knowledge_management` database
- Create the `users` table
- Start the FastAPI server

## Troubleshooting

### Connection Error
```
Failed to connect to PostgreSQL server
```
- Check PostgreSQL is running
- Verify credentials in `db_config.json`
- Ensure host and port are correct

### Database Already Exists
```
Database 'knowledge_management' already exists.
```
- This is normal on subsequent runs
- The application will skip database creation

### Permission Denied
```
permission denied for schema public
```
- Ensure the PostgreSQL user has proper permissions
- Try connecting with a superuser account

## Database Structure

### Users Table

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| name | VARCHAR(255) | NOT NULL |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| age | INTEGER | NULLABLE |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |

## API Endpoints

Once the database is initialized, you can use the following endpoints:

- `POST /users/` - Create a new user
- `GET /users/` - Get all users
- `GET /users/{user_id}` - Get a specific user
- `PUT /users/{user_id}` - Update a user
- `DELETE /users/{user_id}` - Delete a user

## Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

