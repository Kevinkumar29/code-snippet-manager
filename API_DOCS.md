# API Documentation

Base URL: `http://localhost:8000`

## Authentication Endpoints

### Register User

**POST** `/api/auth/register`

Request:
```json
{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "securepass123"
}
```

Response (201):
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z"
}
```

Errors:
- 400: Email/username already exists

---

### Login

**POST** `/api/auth/login`

Request (form data):
```
username=johndoe
password=securepass123
```

Response (200):
```json
{
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

Errors:
- 401: Invalid credentials
- 403: User inactive

---

### Refresh Token

**POST** `/api/auth/refresh`

Request:
```json
{
  "refresh_token": "eyJhbGci..."
}
```

Response (200):
```json
{
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

Errors:
- 401: Invalid/expired/revoked token

---

### Logout

**POST** `/api/auth/logout`

Request:
```json
{
  "refresh_token": "eyJhbGci..."
}
```

Response (200):
```json
{
  "message": "Logged out successfully"
}
```

---

## Snippet Endpoints

All snippet endpoints require authentication.

Header: `Authorization: Bearer <access_token>`

### Create Snippet

**POST** `/api/snippets/`

Request:
```json
{
  "title": "Quick Sort Implementation",
  "description": "Efficient sorting algorithm",
  "code": "def quick_sort(arr):\n    ...",
  "language": "python",
  "tags": "algorithm,sorting",
  "is_public": false
}
```

Response (201):
```json
{
  "id": 1,
  "title": "Quick Sort Implementation",
  "description": "Efficient sorting algorithm",
  "code": "def quick_sort(arr):\n    ...",
  "language": "python",
  "tags": "algorithm,sorting",
  "is_public": false,
  "owner_id": 1,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": null
}
```

Errors:
- 401: Unauthorized
- 422: Validation error

---

### Get My Snippets

**GET** `/api/snippets/`

Query Parameters:
- `skip` (int, default: 0): Offset for pagination
- `limit` (int, default: 10, max: 100): Number of results
- `language` (string): Filter by language
- `search` (string): Search in title/description

Examples:
```
GET /api/snippets/
GET /api/snippets/?language=python
GET /api/snippets/?search=sort
GET /api/snippets/?skip=10&limit=20
```

Response (200):
```json
[
  {
    "id": 1,
    "title": "Quick Sort",
    "description": "...",
    "code": "...",
    "language": "python",
    "tags": "algorithm",
    "is_public": false,
    "owner_id": 1,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": null
  }
]
```

---

### Get Public Snippets

**GET** `/api/snippets/public`

No authentication required.

Query Parameters:
- `skip` (int, default: 0)
- `limit` (int, default: 10, max: 100)
- `language` (string)

Response (200):
```json
[
  {
    "id": 2,
    "title": "Binary Search",
    "code": "...",
    "language": "python",
    "is_public": true,
    "owner_id": 5,
    "created_at": "2024-01-15T11:00:00Z"
  }
]
```

---

### Get Single Snippet

**GET** `/api/snippets/{snippet_id}`

Response (200):
```json
{
  "id": 1,
  "title": "Quick Sort",
  "description": "...",
  "code": "...",
  "language": "python",
  "tags": "algorithm",
  "is_public": false,
  "owner_id": 1,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": null
}
```

Errors:
- 401: Unauthorized
- 403: Not authorized (snippet is private and not yours)
- 404: Snippet not found

---

### Update Snippet

**PUT** `/api/snippets/{snippet_id}`

Partial update allowed (only include fields to update).

Request:
```json
{
  "title": "Updated Title",
  "is_public": true
}
```

Response (200):
```json
{
  "id": 1,
  "title": "Updated Title",
  "description": "...",
  "code": "...",
  "language": "python",
  "tags": "algorithm",
  "is_public": true,
  "owner_id": 1,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T12:00:00Z"
}
```

Errors:
- 401: Unauthorized
- 403: Not your snippet
- 404: Snippet not found
- 422: Validation error

---

### Delete Snippet

**DELETE** `/api/snippets/{snippet_id}`

Response (204): No content

Errors:
- 401: Unauthorized
- 403: Not your snippet
- 404: Snippet not found

---

## Common Response Codes

- 200: Success
- 201: Created
- 204: No Content
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 422: Validation Error
- 500: Internal Server Error

## Authentication Flow

1. Register: `POST /api/auth/register`
2. Login: `POST /api/auth/login` → Get tokens
3. Use access token in header: `Authorization: Bearer <token>`
4. When access token expires (30 min):
   - Use refresh token: `POST /api/auth/refresh`
   - Get new access token
5. Logout: `POST /api/auth/logout`

## Rate Limits

Currently no rate limits implemented.

Recommended for production:
- 100 requests/minute per IP
- 1000 requests/hour per user

## Error Response Format

```json
{
  "detail": "Error message here"
}
```

Validation errors:
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```
