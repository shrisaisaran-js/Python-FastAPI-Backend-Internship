# BookStore REST API with Pydantic Validation

A RESTful BookStore API built using **FastAPI, Python, and Pydantic**. This project implements asynchronous CRUD operations, request validation, query filtering, error handling, and automatically generated interactive API documentation.

## 🚀 Project Overview

The BookStore REST API provides endpoints to manage book records efficiently. It uses Pydantic schemas for request validation and FastAPI for building high-performance asynchronous APIs.

## ✨ Features

- **Create Books** – Add new books to the bookstore.
- **Retrieve Books** – Fetch book details using GET requests.
- **Update Books** – Modify existing book information.
- **Delete Books** – Remove book records.
- **Pydantic Validation** – Validate incoming request data.
- **Query Filtering** – Filter book records using query parameters.
- **Error Handling** – Handle invalid requests and missing records with appropriate HTTP status codes.
- **Swagger Documentation** – Automatically generated interactive API documentation.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Programming language |
| FastAPI | REST API framework |
| Pydantic | Data validation |
| Uvicorn | ASGI server |

## 📂 Project Structure

```text
BookStoreAPI/
│
├── main.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/shrisaisaran-js/Python-FastAPI-Backend-Internship.git
```

### 2. Navigate to the project folder

```bash
cd Python-FastAPI-Backend-Internship/BookStoreAPI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
uvicorn main:app --reload
```

The API server will be available at:

```text
http://127.0.0.1:8000
```

## 📖 API Documentation

FastAPI automatically generates interactive Swagger documentation.

**Swagger UI:**

```text
http://127.0.0.1:8000/docs
```

**ReDoc:**

```text
http://127.0.0.1:8000/redoc
```

Use Swagger UI to explore and test the available API endpoints.

## 🔗 HTTP Operations

| Method | Operation |
|---|---|
| GET | Retrieve books |
| POST | Create a new book |
| PUT | Update an existing book |
| DELETE | Delete a book |

## 🎯 Learning Outcomes

- Building RESTful APIs using FastAPI.
- Implementing asynchronous API operations.
- Understanding Pydantic models and request validation.
- Working with HTTP methods and status codes.
- Implementing query parameters and filtering.
- Exploring automatic API documentation using Swagger UI.

## 👨‍💻 Author

**Shri Sai Saran**

Second-Year Computer Science and Engineering Student.

GitHub: [@shrisaisaran-js](https://github.com/shrisaisaran-js)

---

*Developed as part of the Python + FastAPI Backend Development Internship.*
