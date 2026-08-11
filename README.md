# Microservices System - FastAPI + NATS

> An event-driven microservices system built with Python, FastAPI, NATS, JetStream, MySQL, and JWT.

---

## Architecture

```mermaid
graph TD
    Client[Client / Browser] -->|HTTP| Gateway[API Gateway :8000]
    Gateway -->|NATS Request-Reply| UserSvc[User Service :8001]
    UserSvc -->|SQL| MySQL[(MySQL users_db)]
    UserSvc -->|Publish user.created| NATS[NATS + JetStream]
    NATS -->|Subscribe| NotifSvc[Notification Service]
    NotifSvc -->|Welcome Notification| Email[SMTP / Mock]

    style Gateway fill:#f9f,stroke:#333,stroke-width:2px
    style UserSvc fill:#ccf,stroke:#333,stroke-width:2px
    style NotifSvc fill:#cfc,stroke:#333,stroke-width:2px
    style NATS fill:#ffc,stroke:#333,stroke-width:2px
    style MySQL fill:#fcc,stroke:#333,stroke-width:2px
```

## Communication Flow

1. Client sends an HTTP request to the API Gateway.
2. API Gateway sends a NATS request to the User Service.
3. User Service processes the request and stores user data in MySQL.
4. User Service publishes a `user.created` event.
5. NATS JetStream delivers the event to the Notification Service.
6. Notification Service processes the event.
7. The message is acknowledged after successful processing.

---

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python 3.10+ |
| API Framework | FastAPI |
| Inter-Service Communication | NATS |
| Reliable Messaging | NATS JetStream |
| Database | MySQL |
| Authentication | JWT |
| Frontend | HTML, CSS, JavaScript |
| API Server | Uvicorn |
| Environment Management | python-dotenv |
| Version Control | Git / GitHub |

---

## Project Structure

```text
microservices-system/
│
├── api-gateway/
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── middleware.py
│       ├── nats_client.py
│       └── routes.py
│
├── user-service/
│   └── app/
│       ├── __init__.py
│       ├── handlers.py
│       ├── main.py
│       ├── models.py
│       ├── publisher.py
│       ├── repository.py
│       └── service.py
│
├── notification-service/
│   └── app/
│       ├── __init__.py
│       ├── consumer.py
│       └── main.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── .env.example
├── .gitignore
├── nats.conf.example
├── requirements.txt
├── test_register.py
└── README.md
```

---

## Prerequisites

Install the following:

- Python 3.10+
- MySQL Server
- NATS Server
- Git

---

# Setup

## 1. Clone the Repository

```powershell
git clone https://github.com/Manjunath9346/microservices-system.git
cd microservices-system
```

## 2. Create Virtual Environment

```powershell
python -m venv venv
```

Activate it:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

# Database Configuration

## 3. Start MySQL

On Windows:

```powershell
net start MySQL80
```

Create the database:

```sql
CREATE DATABASE users_db;
```

The User Service uses this database for storing user information.

---

# Environment Configuration

The actual `.env` files are intentionally excluded from GitHub.

Create the following files locally:

```text
api-gateway/.env
user-service/.env
notification-service/.env
```

The repository contains `.env.example` as a reference.

## API Gateway `.env`

```env
NATS_URL=nats://gateway:gateway123@localhost:4222
JWT_SECRET=your-super-secret-key-change-this
```

## User Service `.env`

```env
NATS_URL=nats://user_service:user123@localhost:4222
DATABASE_URL=mysql+asyncmy://root:YOUR_MYSQL_PASSWORD@localhost:3306/users_db
JWT_SECRET=your-super-secret-key-change-this
```

Replace `YOUR_MYSQL_PASSWORD` with your actual MySQL password.

## Notification Service `.env`

```env
NATS_URL=nats://notification:notif123@localhost:4222
SMTP_MOCK=true
```

---

# NATS Configuration

The actual `nats.conf` file is excluded from GitHub because it contains authentication credentials.

The repository contains:

```text
nats.conf.example
```

Create the actual configuration file locally:

```text
nats.conf
```

Example configuration:

```conf
jetstream: enabled

authorization {
  users: [
    {user: "gateway", password: "gateway123"}
    {user: "user_service", password: "user123"}
    {user: "notification", password: "notif123"}
  ]
}
```

---

# Running the Project

The system requires four terminals.

---

## Terminal 1 - NATS Server

Navigate to the directory containing `nats-server.exe`.

Example:

```powershell
cd "C:\path\to\nats-server"
```

Start NATS using the project configuration:

```powershell
.\nats-server.exe -c "C:\path\to\microservices-system\nats.conf"
```

NATS runs on:

```text
localhost:4222
```

Expected output:

```text
Listening for client connections on 0.0.0.0:4222
Server is ready
```

Keep this terminal running.

---

## Terminal 2 - User Service

Open a new PowerShell terminal.

Navigate to the project:

```powershell
cd "C:\path\to\microservices-system"
```

Activate the virtual environment:

```powershell
venv\Scripts\Activate.ps1
```

Navigate to the User Service:

```powershell
cd user-service
```

Start the service:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Expected output includes:

```text
Database tables ready
NATS Stream 'EVENTS' ready
User Service listening on 'user.register'
```

Keep this terminal running.

---

## Terminal 3 - Notification Service

Open another PowerShell terminal.

Navigate to the project:

```powershell
cd "C:\path\to\microservices-system"
```

Activate the virtual environment:

```powershell
venv\Scripts\Activate.ps1
```

Navigate to the Notification Service:

```powershell
cd notification-service
```

Start the service:

```powershell
python -m app.main
```

Expected output:

```text
🚀 Starting Notification Service...
✅ Notification Service connected to NATS
✅ Listening for events.user.created
```

When a user is registered, the Notification Service should display:

```text
📩 User event received:
{'event_type': 'user.created', ...}

📧 Sending welcome notification to user@example.com

✅ Message acknowledged
```

Keep this terminal running.

---

## Terminal 4 - API Gateway

Open another PowerShell terminal.

Navigate to the project:

```powershell
cd "C:\path\to\microservices-system"
```

Activate the virtual environment:

```powershell
venv\Scripts\Activate.ps1
```

Navigate to the API Gateway:

```powershell
cd api-gateway
```

Start the gateway:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Expected output:

```text
✅ Gateway connected to NATS
Application startup complete.
Uvicorn running on http://127.0.0.1:8000
```

Keep this terminal running.

---

# Frontend

The frontend is located in:

```text
frontend/
```

It contains:

```text
frontend/
├── index.html
├── style.css
└── app.js
```

Open `frontend/index.html` using a local development server such as VS Code Live Server.

The frontend connects to:

```text
http://127.0.0.1:8000
```

---

# Frontend Features

The web interface provides:

- API Gateway health monitoring
- User registration
- User login
- JWT authentication
- Protected profile access
- Logout
- Notification Service status
- Last processed event information
- NATS event subject information
- Event processing status
- Microservices architecture overview

---

# API Documentation

After starting the API Gateway, open:

```text
http://127.0.0.1:8000/docs
```

FastAPI Swagger UI provides interactive API documentation.

---

# API Endpoints

| Endpoint | Method | Description | Authentication |
|---|---|---|---|
| `/api/v1/auth/register` | POST | Register a user | No |
| `/api/v1/auth/login` | POST | Login and receive JWT | No |
| `/api/v1/user/profile` | GET | Access protected profile | Yes |
| `/health` | GET | API Gateway health check | No |

---

# Register a User

Use:

```text
POST /api/v1/auth/register
```

Example:

```text
email = test@example.com
password = secure123
```

Expected response:

```json
{
  "id": "user-uuid",
  "email": "test@example.com"
}
```

---

# Login

Use:

```text
POST /api/v1/auth/login
```

Example:

```text
email = test@example.com
password = secure123
```

Expected response:

```json
{
  "access_token": "JWT_TOKEN",
  "token_type": "bearer"
}
```

---

# Protected Profile

Use:

```text
GET /api/v1/user/profile
```

Add the JWT token:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Expected response:

```json
{
  "user_id": "test@example.com",
  "email": "test@example.com",
  "message": "Protected data retrieved successfully"
}
```

---

# Health Check

Open:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "service": "api-gateway"
}
```

---

# Event Flow

When a user registers:

```text
Client
   |
   | HTTP POST
   v
API Gateway :8000
   |
   | NATS Request
   v
User Service :8001
   |
   | Save User
   v
MySQL
   |
   | Publish user.created
   v
NATS JetStream
   |
   | Subscribe
   v
Notification Service
   |
   | Process Notification
   v
Message ACK
```

---

# NATS Subjects

## User Registration

```text
user.register
```

Used for communication between the API Gateway and User Service.

## User Created Event

```text
events.user.created
```

Used for publishing and consuming user-created events.

---

# Security

The system includes:

- NATS username/password authentication
- JWT-based API authentication
- Protected profile endpoint
- Environment variables for credentials
- `.env` files excluded from Git
- `nats.conf` excluded from Git
- Safe example configuration files
- CORS configuration for frontend communication

---

# Reliability

NATS JetStream provides persistent event storage.

The Notification Service acknowledges messages only after successful processing.

```text
Event Received
      |
      v
Process Event
      |
      v
Successful?
   /       \
 Yes       No
  |         |
 ACK      No ACK
  |         |
  v         v
Complete   Redelivery
```

This prevents successfully processed messages from being acknowledged before processing is complete.

---

# Notification Service

The Notification Service consumes:

```text
events.user.created
```

When a new user is created, it receives the event and processes a welcome notification.

Example terminal output:

```text
📩 User event received:
{
  "event_type": "user.created",
  "user_id": "...",
  "email": "user@example.com",
  "timestamp": "..."
}

📧 Sending welcome notification to user@example.com

✅ Message acknowledged
```

The current implementation uses a mock notification flow through:

```env
SMTP_MOCK=true
```

---

# Database

Database:

```text
users_db
```

The User Service connects to MySQL using:

```text
mysql+asyncmy
```

The required database tables are prepared by the User Service during startup.

---

# Testing

The repository contains:

```text
test_register.py
```

Run:

```powershell
python test_register.py
```

The project can also be tested through the FastAPI Swagger interface:

```text
http://127.0.0.1:8000/docs
```

Recommended test flow:

1. Start NATS.
2. Start User Service.
3. Start Notification Service.
4. Start API Gateway.
5. Open the frontend.
6. Register a new user.
7. Verify the User Service receives the request.
8. Verify the user is stored in MySQL.
9. Verify the `user.created` event is published.
10. Verify the Notification Service receives the event.
11. Verify `Message acknowledged` appears.
12. Login through the frontend.
13. Access the protected profile.
14. Check Gateway Health.

---

# Git / Security

The following files are intentionally excluded from GitHub:

```text
.env
*.env
nats.conf
venv/
.venv/
nats-data/
```

Safe example files are included:

```text
.env.example
nats.conf.example
```

This prevents local credentials and authentication configuration from being committed to the repository.

---

# Stopping the Project

Stop each running service with:

```text
Ctrl + C
```

Stop:

1. API Gateway
2. Notification Service
3. User Service
4. NATS Server

The frontend can simply be closed.

---

# Repository

GitHub:

https://github.com/Manjunath9346/microservices-system

---

# Assignment

This project was developed as part of an Internshala Backend Development assignment.

---

## Built With

Python • FastAPI • NATS • NATS JetStream • MySQL • JWT • HTML • CSS • JavaScript
