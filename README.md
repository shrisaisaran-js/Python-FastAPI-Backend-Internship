# Python & FastAPI Backend Development Internship

**Organization:** Datheon  
**Domain:** Python & FastAPI Backend Development  
**Duration:** 4 Weeks  
**Developer:** Shri Sai Saran

## About

This repository showcases the projects and practical assignments completed during my **Python + FastAPI Backend Development Internship at Datheon**.

Throughout the internship, I worked on backend development concepts, REST API design, authentication, authorization, asynchronous processing, and application containerization using Python and FastAPI.

## Tech Stack

- **Language:** Python 3
- **Framework:** FastAPI
- **Validation:** Pydantic
- **Server:** Uvicorn
- **Authentication:** JWT
- **Authorization:** Role-Based Access Control (RBAC)
- **Containerization:** Docker

## Completed Projects

### 1. BookStore REST API with Pydantic Validation

- Built a RESTful API using FastAPI.
- Implemented CRUD operations (Create, Read, Update, Delete).
- Used Pydantic schemas for request validation.
- Integrated automatic OpenAPI documentation.
- Tested API endpoints using Swagger UI.

### 2. User Authentication & RBAC with JWT

- Implemented user authentication using JWT.
- Explored secure password hashing.
- Implemented Role-Based Access Control (RBAC).
- Secured API endpoints through token-based authentication.

### 3. Microservice with Background Tasks & Docker

- Developed a notification microservice using FastAPI.
- Implemented asynchronous background processing.
- Explored FastAPI background tasks.
- Containerized the application using Docker.

## Repository Structure

```text
Python-FastAPI-Backend-Internship/
│
├── BookStoreAPI/
│   ├── main.py
│   └── requirements.txt
│
├── FastAPI JWT Authentication + RBAC/
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
│
└── FastAPI Notification Service/
    ├── main.py
    ├── Dockerfile
    ├── .dockerignore
    ├── requirements.txt
    └── README.md
```

## Running the Projects

1. Clone the repository:

```bash
git clone https://github.com/shrisaisaran-js/Python-FastAPI-Backend-Internship.git
```

2. Navigate to the desired project directory:

```bash
cd BookStoreAPI
```

3. Install the dependencies:

```bash
pip install -r requirements.txt
```

4. Run the FastAPI application:

```bash
uvicorn main:app --reload
```

5. Open Swagger UI in your browser:

```text
http://127.0.0.1:8000/docs
```

*Note: Follow the individual project README files for project-specific setup instructions.*

## Key Learnings

- Building RESTful APIs using FastAPI.
- Request validation using Pydantic.
- Implementing CRUD operations.
- JWT-based authentication and authorization.
- Role-Based Access Control.
- Asynchronous programming and background tasks.
- Docker-based application containerization.

## Acknowledgement

Grateful to **Datheon** for providing the opportunity to gain practical experience in Python and FastAPI backend development through hands-on projects and assignments.

---

**Developed by Shri Sai Saran**  
[GitHub Profile](https://github.com/shrisaisaran-js)
