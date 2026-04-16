# Code Snippet Manager API

FastAPI-based REST API for managing code snippets with JWT authentication.

## Features

- User registration and authentication
- Access + refresh token management
- Create, read, update, delete snippets
- Search and filter by language
- Public/private snippets
- PostgreSQL database

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL and SECRET_KEY

# Run
uvicorn main:app --reload
```

## API Endpoints

### Authentication
- POST /api/auth/register
- POST /api/auth/login
- POST /api/auth/refresh
- POST /api/auth/logout

### Snippets
- POST /api/snippets/
- GET /api/snippets/
- GET /api/snippets/{id}
- PUT /api/snippets/{id}
- DELETE /api/snippets/{id}
- GET /api/snippets/public

## Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## Deployment

Deploy to Render with PostgreSQL(Render) 
Visit https://code-snippet-manager-opjn.onrender.com for live api testing.
