# 📘 24hr Chat Business Assistant

**24hr Chat Business Assistant** is a robust, full-stack customer support platform designed to provide **24/7 chatbot assistance with human agent support**. It combines modern web technologies, secure authentication, real-time messaging, and ticket management to streamline customer service operations.

---

## 🚀 Features

- **Real-Time Chat**: Seamless communication between clients and agents using WebSockets.
- **AI-Powered Assistance**: Optional AI chatbot integration for automated replies.
- **Ticket Management**: Create, assign, and resolve tickets efficiently.
- **Secure Authentication**: JWT access and refresh tokens with session management.
- **Responsive Frontend**: HTML/CSS/JS templates optimized for desktop and mobile.
- **Role-Based Access Control**: Permissions and roles to manage user access.
- **Session & Cookie Management**: Single active session per user with token rotation.
- **RESTful APIs**: Standard endpoints for integration and automation.
- **WebSocket APIs**: Real-time endpoints for both client and agent communications.
- **Error Handling & Logging**: Structured exception handling with detailed logs.

---

## 🛠️ Technologies Used

| Layer | Stack |
|-------|-------|
| Backend | Python, FastAPI, SQLAlchemy Async, Pydantic |
| Realtime | WebSockets (Starlette/FastAPI) |
| Authentication | JWT access & refresh tokens, secure cookie handling |
| Frontend | Jinja2 templates, JavaScript, CSS Grid, Responsive Layouts |
| State Management | LocalStorage for sessions, cookie management |
| Database | PostgreSQL (or any supported SQL database) |
| Testing | Pytest, HTTPX |

---

## 📁 Project Structure

```text
.
├── app/
│   ├── domains/            # Core business logic (tickets, users, roles, permissions)
│   ├── core/               # Configuration, authentication, JWT utils
│   ├── websocket/          # WebSocket managers for client/agent connections
│   ├── templates/          # Jinja2 HTML templates for frontend
│   └── static/             # CSS, JS, images
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── alembic/                # Database migration scripts
├── tests/                  # Unit and integration tests
└── README.md               # Project documentation
```

---

## 🏁 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/kpbarasa/24hr-chat-business-assistant.git
cd 24hr-chat-business-assistant
```

### 2. Create & Activate Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# Windows
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Update `.env` with your configuration:
- `DATABASE_URL` (Postgres or other SQL database)
- `JWT_SECRET`
- `ACCESS_TOKEN_TTL`
- `REFRESH_TOKEN_TTL`

### 5. Run Database Migrations

```bash
alembic upgrade head
```

### 6. Start the Server

```bash
uvicorn main:app --reload
```

Visit `http://127.0.0.1:8000` to access the frontend templates.

---

## 🔐 Authentication & Authorization Flow

1. **Login Endpoint**: `/auth/login`
2. **JWT Tokens**: Access & refresh tokens returned on login
3. **Session Management**: Stores active sessions and prevents multiple active cookies per user
4. **Bearer Token Usage**: Attach token in `Authorization` header for all protected routes

Example:
```javascript
fetch('/api/protected-route', {
  headers: { 'Authorization': `Bearer ${access_token}` }
})
```

---

## 📡 WebSocket Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/ws/ticket/client/{ticket_id}/{client_id}` | Client real-time chat connection |
| `/ws/ticket/agent/{ticket_id}/{agent_id}` | Agent real-time chat connection |

WebSockets support:
- Sending messages from client to agent
- Resolving tickets
- Real-time status updates

---

## 📌 REST API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tickets/list` | GET | Fetch filtered ticket list
| `/tickets/assign-agent` | POST | Assign agent to ticket
| `/auth/login` | POST | Login user and create session
| `/auth/refresh` | POST | Rotate tokens
| `/auth/logout` | POST | Logout and revoke token

Example query with optional params:
```javascript
apiFetch('/tickets/list', {
  params: { priority: 'high', language: 'en' }
});
```

---

## 🧩 Frontend Utilities

- **apiFetch**: Helper function to attach JWT and handle optional query parameters
- **getAuthHeader**: Returns `Authorization: Bearer ...` from localStorage or cookie
- **Dynamic Templates**: Jinja2 templates render ticket panels, chat windows, and agent controls

---

## ✅ Production Tips

- Use HTTPS with proper certificate management
- Deploy using Gunicorn/Uvicorn with multiple workers
- Use CDN for static assets
- Configure database connection pooling
- Rotate JWT secrets regularly
- Limit token expiration and refresh cycles

---

## 🧑‍🤝‍🧑 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement features or fixes
4. Add tests and documentation
5. Submit a Pull Request

---

## 📄 License

MIT License. See LICENSE file for details.

---

## 🙏 Acknowledgements

Inspired by modern AI chatbots, customer support platforms, and real-time communication standards.

This project is maintained by the 24hr Chat Assistant community and contributors.