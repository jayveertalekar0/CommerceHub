# CommerceHub — Multi-Vendor Marketplace Backend

A backend system for a multi-vendor e-commerce marketplace built using **Python, FastAPI, PostgreSQL and SQLAlchemy**.

CommerceHub provides APIs for customers, sellers and administrators to manage marketplace operations, including product management, shopping carts, orders, payments and seller-specific workflows.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| PostgreSQL | Relational database |
| SQLAlchemy 2.x | ORM and database operations |
| Pydantic | Request validation and response schemas |
| JWT | Authentication |
| Argon2 | Password hashing |
| Razorpay | Payment gateway integration |
| Pytest | Automated testing |
| Locust | Load and performance testing |
| Swagger UI | API documentation |

## Key Features

### 1. Authentication and Authorization
- User registration and login.
- JWT-based authentication.
- Secure password hashing using Argon2.
- Role-based access control.
- Three user roles: Customer, Seller and Admin.
- Ownership-based access restrictions.

### 2. Store Management
- Seller store creation and management.
- Store retrieval and updates.
- Ownership verification for seller operations.

### 3. Product Management
- Product creation, retrieval, updating and deletion.
- Product filtering and sorting.
- Pagination for product listings.
- Seller ownership validation.

### 4. Shopping Cart
- Add products to cart.
- Update product quantities.
- Remove cart items.
- Retrieve cart details.
- Stock and quantity validation.

### 5. Order Management
- Checkout and order creation.
- Order item management.
- Stock validation and deduction.
- Customer order history.
- Seller-specific order visibility.
- Order status management.

### 6. Payment Integration
- Razorpay Test Mode integration.
- Razorpay order creation.
- Payment signature verification.
- Payment status management.
- Webhook signature verification.
- Handling successful and failed payment events.

### 7. Advanced Backend Engineering
- Database transactions and rollback handling.
- Row-level locking for concurrency control.
- Query optimization.
- Pagination and filtering.
- Modular application architecture.
- Centralized configuration and logging.

## Project Architecture

CommerceHub follows a modular backend architecture with separate layers for routes, services, repositories, schemas and database models.

```text
CommerceHub/
│
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── exceptions.py
│   │   └── logging.py
│   │
│   ├── db/
│   │   └── database.py
│   │
│   ├── models/
│   ├── schemas/
│   ├── routes/
│   ├── services/
│   ├── repositories/
│   │
│   └── main.py
│
├── tests/
│   ├── conftest.py
│   ├── database.py
│   ├── test_main.py
│   ├── test_database.py
│   └── test_users.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/CommerceHub.git
cd CommerceHub
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/commercehub2

TEST_DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/commercehub_test

JWT_SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

RAZORPAY_KEY_ID=your_razorpay_test_key
RAZORPAY_KEY_SECRET=your_razorpay_test_secret
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret
```

Use your own PostgreSQL credentials and Razorpay test credentials. Never commit `.env` or real secrets to GitHub.

Create the development and test databases in PostgreSQL before starting the application.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The application will be available at:

```text
http://localhost:8000
```

### 6. Explore API documentation

Swagger UI:

```text
http://localhost:8000/docs
```

ReDoc:

```text
http://localhost:8000/redoc
```

## Automated Testing

CommerceHub uses Pytest and FastAPI TestClient for automated API testing.

Run the complete test suite:

```bash
pytest -v
```

Run user module tests:

```bash
pytest tests/test_users.py -v
```

A separate PostgreSQL test database is configured to prevent automated tests from using the development database.

## Performance Testing

Locust is used to evaluate API performance under simulated concurrent users.

Run Locust:

```bash
locust -f locustfile.py
```

Open the Locust interface:

```text
http://localhost:8089
```

Performance testing has been performed locally on selected endpoints at different concurrent user levels. Results depend on the local hardware and environment and should not be interpreted as production capacity.

## Security and Engineering Practices

- Password hashing using Argon2.
- JWT authentication.
- Role-based authorization.
- Resource ownership verification.
- Input validation using Pydantic.
- Database transaction handling.
- Concurrency control using row-level locking.
- Separate test database configuration.
- Query optimization and pagination.

## Project Status

Core marketplace functionality and advanced backend engineering phases have been implemented.

Automated testing with Pytest is currently in progress, followed by further infrastructure and deployment improvements.

## Author

**Jayveer Talekar**

- GitHub: https://github.com/jayveertalekar0
- LinkedIn: https://www.linkedin.com/in/jayveer-talekar

---

*CommerceHub — Building reliable and secure backend systems.*
