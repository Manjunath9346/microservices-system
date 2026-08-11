# Microservices System

A small event-driven microservices system built with Python, FastAPI, NATS, and NATS JetStream.

The system consists of:

- API Gateway
- User Service
- Notification Service

The User Service and Notification Service communicate through NATS without using REST APIs or WebSockets for inter-service communication.

---

## Architecture

```mermaid
graph TD
    Client[Client / Browser] -->|HTTP| Gateway[API Gateway :8000]
    Gateway -->|NATS Request/Reply| UserSvc[User Service :8001]
    UserSvc -->|Publish user.created| NATS[NATS + JetStream]
    NATS -->|events.user.created| Notification[Notification Service]
```

### Communication Flow

1. Client sends an HTTP request to the API Gateway.
2. API Gateway sends the request to the User Service using NATS Request/Reply.
3. User Service processes the request.
4. User Service stores the user data.
5. User Service publishes a `user.created` event.
6. NATS JetStream stores the event.
7. Notification Service consumes the event.
8. Notification Service processes the notification.
9. The message is acknowledged after successful processing.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| ASGI Server | Uvicorn |
| Message Broker | NATS |
| Event Streaming | NATS JetStream |
| Authentication | JWT |
| Inter-Service Communication | NATS |
| API Documentation | FastAPI Swagger UI |

---

## Project Structure

```text
microservices-system/
│
├── api-gateway/
│   └── app/
│       ├── main.py
│       ├── routes.py
│       ├── middleware.py
│       └── nats_client.py
│
├── user-service/
│   └── app/
│       ├── main.py
│       ├── models.py
│       ├── repository.py
│       ├── service.py
│       ├── handlers.py
│       └── publisher.py
│
├── notification-service/
│   └── app/
│       ├── main.py
│       └── consumer.py
│
├── nats.conf
├── test_register.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Prerequisites

Before running the project, install:

- Python 3.x
- NATS Server
- Git
- PowerShell on Windows

---

## Installation

Create a virtual environment:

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

## NATS Configuration

The project uses NATS authentication and JetStream.

The `nats.conf` file contains the NATS configuration.

Example:

```conf
port: 4222

authorization {
    users = [
        {
            user: "microservice"
            password: "MicroService@2026"
        }
    ]
}

jetstream {
    store_dir: "./nats-data"
}
```

The NATS server runs on:

```text
localhost:4222
```

Do not commit real credentials or secrets to a public repository.

---

## Running the Project

The project requires four terminals:

```text
Terminal 1 → NATS Server
Terminal 2 → User Service
Terminal 3 → Notification Service
Terminal 4 → API Gateway
```

---

## Terminal 1 - NATS Server

Navigate to the directory containing `nats-server.exe`.

Example:

```powershell
cd "C:\Users\sanka\Downloads\nats-server-v2.14.4-windows-amd64\nats-server-v2.14.4-windows-amd64"
```

Start NATS using the project's configuration:

```powershell
.\nats-server.exe -c "C:\Users\sanka\Desktop\Internshala Assignments\microservices-system\nats.conf"
```

Expected output:

```text
Listening for client connections on 0.0.0.0:4222
Server is ready
```

Keep this terminal running.

---

## Terminal 2 - User Service

Open a new PowerShell terminal:

```powershell
cd "C:\Users\sanka\Desktop\Internshala Assignments\microservices-system"
venv\Scripts\Activate.ps1
cd user-service
```

Start the User Service:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Expected output:

```text
Database tables ready
NATS Stream 'EVENTS' ready
User Service listening on 'user.register'
Application startup complete.
Uvicorn running on http://127.0.0.1:8001
```

Keep this terminal running.

---

## Terminal 3 - Notification Service

Open another PowerShell terminal:

```powershell
cd "C:\Users\sanka\Desktop\Internshala Assignments\microservices-system"
venv\Scripts\Activate.ps1
cd notification-service
```

Set the NATS connection URL:

```powershell
$env:NATS_URL="nats://microservice:MicroService@2026@localhost:4222"
```

Start the Notification Service:

```powershell
python -m app.main
```

Expected output:

```text
🚀 Starting Notification Service...
✅ Notification Service connected to NATS
✅ Listening for events.user.created
```

When a user is registered, the service should display:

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

Keep this terminal running.

---

## Terminal 4 - API Gateway

Open another PowerShell terminal:

```powershell
cd "C:\Users\sanka\Desktop\Internshala Assignments\microservices-system"
venv\Scripts\Activate.ps1
cd api-gateway
```

Set the NATS connection URL:

```powershell
$env:NATS_URL="nats://microservice:MicroService@2026@localhost:4222"
```

Start the API Gateway:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Expected output:

```text
Gateway connected to NATS
Application startup complete.
Uvicorn running on http://127.0.0.1:8000
```

---

## API Documentation

Interactive Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

---

## API Endpoints

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| GET | `/health` | No | API Gateway health check |
| POST | `/api/v1/auth/register` | No | Register a new user |
| POST | `/api/v1/auth/login` | No | Login and receive JWT |
| GET | `/api/v1/user/profile` | Bearer JWT | Access protected profile |

---

## Health Check

Request:

```text
GET /health
```

Example response:

```json
{
    "status": "ok",
    "service": "api-gateway"
}
```

---

## Register User

Example:

```text
POST /api/v1/auth/register?email=test@example.com&password=TestPassword123
```

Successful response:

```json
{
    "id": "user-id",
    "email": "test@example.com"
}
```

After successful registration, the User Service publishes a `user.created` event.

Expected User Service output:

```text
📤 Published event for test@example.com
```

---

## Login

Example:

```text
POST /api/v1/auth/login?email=test@example.com&password=TestPassword123
```

Successful response:

```json
{
    "access_token": "JWT_TOKEN",
    "token_type": "bearer"
}
```

---

## Protected Profile

Request:

```text
GET /api/v1/user/profile
```

Authorization:

```text
Authorization: Bearer JWT_TOKEN
```

Example response:

```json
{
    "user_id": "test@example.com",
    "email": "test@example.com",
    "message": "Protected data retrieved successfully"
}
```

---

## NATS Communication

The backend services communicate through NATS.

There is no REST or WebSocket communication between the backend services.

### Request-Reply

The API Gateway communicates with the User Service through NATS Request/Reply:

```text
Client
   |
   | HTTP
   v
API Gateway
   |
   | NATS Request/Reply
   v
User Service
```

### Event-Driven Communication

After a successful registration:

```text
User Service
     |
     | Publish user.created
     v
NATS JetStream
     |
     | events.user.created
     v
Notification Service
```

---

## NATS Subjects

User registration request:

```text
user.register
```

User creation event:

```text
events.user.created
```

---

## JetStream

The User Service creates/uses the `EVENTS` stream.

The Notification Service uses a durable JetStream consumer:

```text
notification-service
```

The consumer processes events and acknowledges messages after successful processing.

Example:

```python
await msg.ack()
```

If processing fails, the message is not acknowledged, allowing JetStream to redeliver it.

---

## Notification Service

The Notification Service consumes:

```text
events.user.created
```

When a user is created, it processes the event and simulates sending a welcome notification.

Example:

```text
📩 User event received:
{'event_type': 'user.created', 'user_id': '...', 'email': 'user@example.com'}

📧 Sending welcome notification to user@example.com

✅ Message acknowledged
```

The notification is currently simulated/logged rather than sent through an external email provider.

---

## Security

### NATS Authentication

NATS requires authenticated clients using the credentials configured in `nats.conf`.

Services connect using the NATS URL:

```text
nats://microservice:<password>@localhost:4222
```

### JWT Authentication

The login endpoint generates a JWT access token.

Protected endpoints require:

```text
Authorization: Bearer <JWT_TOKEN>
```

### Password Protection

User passwords are protected before being stored and are not returned in API responses.

### Environment Variables

Sensitive configuration should be provided through environment variables.

Example:

```powershell
$env:NATS_URL="nats://microservice:MicroService@2026@localhost:4222"
```

Do not commit `.env` files or other secrets to GitHub.

---

## Reliability

The system uses NATS JetStream for reliable event delivery.

Reliability features include:

- Persistent event storage
- Durable consumer
- Explicit message acknowledgement
- Failure handling
- Event redelivery when messages are not acknowledged

The Notification Service acknowledges a message only after successful processing.

---

## Error Handling

The system handles common errors including:

- Duplicate user registration
- Invalid login credentials
- Invalid JWT tokens
- NATS connection failures
- Invalid event data
- Notification processing failures
- Request validation errors

Example duplicate user response:

```json
{
    "error": "User already exists"
}
```

---

## Testing

A test script is included in the project root:

```text
test_register.py
```

Run:

```powershell
python test_register.py
```

Successful response:

```json
{
    "id": "user-id",
    "email": "test@example.com"
}
```

If the user already exists:

```json
{
    "error": "User already exists"
}
```

---

## End-to-End Testing

1. Start the NATS Server.
2. Start the User Service.
3. Start the Notification Service.
4. Start the API Gateway.
5. Open `http://127.0.0.1:8000/docs`.
6. Register a new user.
7. Check the User Service terminal.
8. Verify `user.created` is published.
9. Check the Notification Service terminal.
10. Verify the event is received.
11. Verify the message is acknowledged.
12. Login using the registered credentials.
13. Copy the JWT access token.
14. Use the token to access `/api/v1/user/profile`.
15. Verify the protected endpoint returns the user information.

---

## Verified Functionality

- User Service
- Notification Service
- API Gateway
- NATS Server
- NATS authentication
- NATS JetStream
- NATS Request/Reply
- NATS Publish/Subscribe
- Durable JetStream consumer
- User registration
- Duplicate user handling
- User creation events
- Notification event consumption
- Message acknowledgement
- JWT authentication
- Protected profile endpoint
- Health check endpoint
- Swagger API documentation
- Error handling

---

## GitHub Submission

Before pushing the project to GitHub, make sure sensitive files are excluded.

Recommended `.gitignore`:

```text
venv/
__pycache__/
*.pyc
.env
nats-data/
```

The repository should contain:

```text
Source Code
README.md
nats.conf.example
test_register.py
requirements.txt
.gitignore
.env.example
```

---

## Assignment Requirements

| Requirement | Status |
|---|---|
| User Service | Implemented |
| Notification Service | Implemented |
| API Gateway | Implemented |
| NATS Message Broker | Implemented |
| NATS Request/Reply | Implemented |
| NATS Publish/Subscribe | Implemented |
| No REST between backend services | Implemented |
| No WebSockets between backend services | Implemented |
| Asynchronous communication | Implemented |
| NATS JetStream | Implemented |
| NATS authentication | Implemented |
| Durable consumer | Implemented |
| Message acknowledgement | Implemented |
| Failure handling | Implemented |
| JWT authentication | Implemented |
| Error handling | Implemented |
| API documentation | Implemented |
| Architecture diagram | Included |

---

## Conclusion

This project demonstrates an event-driven microservices architecture using Python, FastAPI, NATS, and NATS JetStream.

The API Gateway handles client-facing HTTP requests, the User Service handles user operations, and the Notification Service consumes user creation events asynchronously through NATS JetStream.

The architecture provides separation of responsibilities, authenticated inter-service communication, reliable event delivery, and JWT-protected API access.

---

Developed as part of an Internshala Backend Development internship assignment.