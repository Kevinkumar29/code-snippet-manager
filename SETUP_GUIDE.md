# Complete Setup Guide

## Prerequisites

- Python 3.11+
- PostgreSQL database (local or Supabase)
- Git

## Step-by-Step Setup

### 1. Clone/Download Project

```bash
cd snippet-manager-final
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Database Setup

#### Option A: Supabase (Recommended)

1. Go to https://supabase.com
2. Create new project
3. Wait 2 minutes for setup
4. Go to Settings → Database
5. Copy connection string (URI format)

#### Option B: Local PostgreSQL

```bash
# Install PostgreSQL
brew install postgresql  # Mac
sudo apt install postgresql  # Ubuntu

# Start PostgreSQL
brew services start postgresql  # Mac
sudo service postgresql start  # Ubuntu

# Create database
createdb snippet_db
```

### 5. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Supabase
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres

# OR Local
DATABASE_URL=postgresql://localhost:5432/snippet_db

# Generate secret key
SECRET_KEY=<run: openssl rand -hex 32>
```

### 6. Generate Secret Key

```bash
openssl rand -hex 32
```

Copy output to `.env` SECRET_KEY

### 7. Run Application

```bash
uvicorn main:app --reload
```

### 8. Test API

Open browser: http://localhost:8000/docs

## Testing Flow

### 1. Register User

```
POST /api/auth/register
{
  "email": "test@example.com",
  "username": "testuser",
  "password": "password123"
}
```

### 2. Login

```
POST /api/auth/login
Form data:
  username: testuser
  password: password123
```

Copy `access_token` from response

### 3. Authorize

Click "Authorize" button in /docs
Paste token

### 4. Create Snippet

```
POST /api/snippets/
{
  "title": "Hello World",
  "code": "print('Hello, World!')",
  "language": "python",
  "is_public": false
}
```

### 5. Get Snippets

```
GET /api/snippets/
```

## Deployment to Render

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo-url>
git push -u origin main
```

### 2. Create Render Web Service

1. Go to https://render.com
2. New → Web Service
3. Connect GitHub repository
4. Configure:
   - Name: snippet-manager
   - Environment: Python
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### 3. Add Environment Variables

In Render dashboard:

```
DATABASE_URL=<your-supabase-url>
SECRET_KEY=<your-secret-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
APP_NAME=Code Snippet Manager
DEBUG=False
```

### 4. Deploy

Click "Create Web Service"

Wait 5-10 minutes for deployment

Your API will be live at: `https://snippet-manager.onrender.com`

## Troubleshooting

### Database Connection Error

```
Check DATABASE_URL format
Ensure database exists
Check network access (Supabase: allow all IPs in dashboard)
```

### Import Errors

```bash
# Ensure in venv
which python  # Should show venv path

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9  # Mac/Linux
netstat -ano | findstr :8000   # Windows (find PID and kill)

# Or use different port
uvicorn main:app --reload --port 8001
```

### Tables Not Created

```python
# Run manually
python -c "from app.core.database import Base, engine; Base.metadata.create_all(engine)"
```

## API Testing with cURL

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","username":"test","password":"password123"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test&password=password123"

# Create snippet (replace TOKEN)
curl -X POST http://localhost:8000/api/snippets/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","code":"print(1)","language":"python"}'

# Get snippets
curl -X GET http://localhost:8000/api/snippets/ \
  -H "Authorization: Bearer TOKEN"
```

## Development Tips

### Hot Reload

```bash
uvicorn main:app --reload
```

Server restarts automatically on code changes

### Database Inspection

```bash
# Using psql (local)
psql snippet_db
\dt  # List tables
SELECT * FROM users;
SELECT * FROM snippets;

# Using Supabase
Go to Table Editor in Supabase dashboard
```

### Clear Database

```python
python -c "from app.core.database import Base, engine; Base.metadata.drop_all(engine); Base.metadata.create_all(engine)"
```

### View Logs

```bash
# Development
Watch terminal output

# Production (Render)
Check Logs tab in Render dashboard
```

## Project Structure Explained

```
app/core/       - Configuration, database, security
app/models/     - Database table definitions
app/schemas/    - Request/response validation
app/api/        - Route handlers
main.py         - Application entry point
```

## Next Steps

1. Add tests (pytest)
2. Add code execution feature
3. Implement caching (Redis)
4. Add rate limiting
5. Set up monitoring (Sentry)
