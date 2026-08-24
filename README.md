# A Skeleton Rest API built with FastAPI

A RESTful backend API built with FastAPI that serves as a skeleton app with PostgreSQL integration.

## Tech Stack

*   **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
*   **Database**: [PostgreSQL](https://www.postgresql.org/)
*   **ORM**: [SQLAlchemy](https://www.sqlalchemy.org/)
*   **Data Validation**: [SQLModel](https://docs.pydantic.dev/)
*   **Security**: [Passlib](https://passlib.readthedocs.io/) (bcrypt) & [PyJWT](https://pyjwt.readthedocs.io/)

## Prerequisites

Before running the project, ensure you have the following installed locally:
*   Python 3.10+
*   PostgreSQL server (running and accessible)

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/fastapi-api-skeleton.git
cd fastapi-api-skeleton
```

### 2. Create a Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: source .venv\Scripts\activate
```

### 3. Install Dependencies
```bash
uv add package_name
```

### 4. Environment Configuration
Create a `.env` file in the root directory and configure your PostgreSQL credentials along with JWT security keys:

```ini
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/db_name
SECRET_KEY=your_super_secret_jwt_signing_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Running the Application
Start the local development server using Uvicorn:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The application will be accessible at `http://127.0.0.1:8000`.

## API Endpoints

### Hello
*   `GET /hello` - Hello world endpoint.

## Interactive API Documentation

Once the server is running, you can explore, test, and interact with the endpoints directly using the built-in documentation UIs:
*   **Swagger UI**: [http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs)
*   **ReDoc UI**: [http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs)
