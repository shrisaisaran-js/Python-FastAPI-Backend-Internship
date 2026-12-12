# FastAPI JWT Authentication & RBAC

A secure backend authentication and authorization system built using Python and FastAPI.

## Features

- User registration with bcrypt password hashing.
- JWT-based authentication.
- OAuth2 password bearer authentication.
- 30-minute JWT token expiration.
- Protected user profile endpoint.
- Role-Based Access Control (RBAC).
- Admin-only user management.
- Automatic admin account initialization.

## Tech Stack

- Python
- FastAPI
- Uvicorn
- python-jose
- Passlib
- bcrypt

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/token` | Authenticate and generate JWT |
| GET | `/me` | Retrieve authenticated user |
| GET | `/admin/users` | Admin-only user listing |

## Run Locally

Clone the repository and navigate to this project directory.

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables:

```powershell
$env:SECRET_KEY="your-secret-key"
$env:ADMIN_PASSWORD="your-admin-password"
```

Start the server:

```bash
uvicorn main:app --reload
```

Open Swagger UI:

http://127.0.0.1:8000/docs

## Security

- Password hashing using bcrypt.
- Signed JWT authentication.
- Token expiration.
- Role-based endpoint protection.
- Admin privileges assigned securely.

## Note

This implementation uses an in-memory user store for demonstration. A production implementation should use a persistent database, HTTPS, secure secret management, and login rate limiting.
