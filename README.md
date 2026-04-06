# Zorvyn Fintech Backend

A robust Django REST Framework backend for a Finance Dashboard with Role-Based Access Control (RBAC).

## Architecture

```mermaid
flowchart LR
    Client["📱 Client App"]
    Auth["🔐 /api/auth/login/"]
    Guard["🛡️ Permissions"]
    Records["📋 /api/records/"]
    Dashboard["📊 /api/dashboard/summary/"]
    DB["🗄️ SQLite Database"]

    Client -->|"username + password"| Auth
    Auth -->|"JWT Token"| Client
    Client -->|"Token in header"| Guard
    Guard -->|"Admin/Analyst"| Records
    Guard -->|"All roles"| Dashboard
    Records --> DB
    Dashboard --> DB
```

## Refined Features
- **Role-Based Access Control (RBAC)**: Secure access management using three distinct roles: Admin, Analyst, and Viewer.
- **Real-time Analytics**: High-performance data aggregation utilizing Django Aggregation natively at the database level for optimal performance.
- **Double-Layer Validation**: Robust data integrity ensured via Serializer validation for user-friendly error messages and strict Database Constraints at the schema level.
- **JWT-based Authentication**: Secure, stateless session management.
- **Dynamic Endpoints**: Leveraging viewsets and filtered aggregated queries.

## Technical Setup

1. **Activate Virtual Environment** (assuming you're in the project root containing `venv`):
   ```bash
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**:
   Ensure `django`, `djangorestframework`, `djangorestframework-simplejwt`, `django-filter`, and `faker` are installed.

3. **Database Setup**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Seed Database**:
   Populate the database with 60 dynamically generated financial records authentic-looking descriptions and statements.
   ```bash
   python manage.py seed_data
   ```

> [!NOTE]
> The database seeder (`seed_data`) creates the following users with default roles:
> - **admin_user**
> - **analyst_user**
> - **viewer_user**
> 
> The default password for all generated users is `password123`.

5. **Run Server**:
   ```bash
   python manage.py runserver
   ```

6. **Running Tests**:
   ```bash
   python manage.py test
   ```

## API Documentation

### Interactive Docs
Once the server is running locally, recruiters and evaluators can visit:
- **http://127.0.0.1:8000/api/docs/** to access the interactive Swagger UI for testing all API endpoints.

### Key Endpoints
- `POST /api/auth/login/`: Retrieve JWT pair.
- `POST /api/auth/refresh/`: Refresh JWT token.
- `GET /api/records/`: Filterable list of transactions (Requires Analyst or Admin role).
- `GET /api/dashboard/summary/`: Filterable aggregation returning net_balance, total_income, and total_expense. Accessible by all authenticated users.

## Production Considerations
While SQLite is used here for portability and ease of review, the architecture is fully compatible with PostgreSQL for production fintech environments requiring high concurrency and ACID compliance.
