### Clean Folder Structure 

app/
├── main.py                # FastAPI entry
├── config.py              # env loading
│
├── core/                  # cross-cutting concerns
│   ├── settings.py
│   ├── security.py
│   ├── logging.py
│
├── db/
│   ├── base.py
│   ├── session.py
│   └── migrations/
│
├── domains/               # pure business logic
│   ├── users/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── repository.py
│   │   └── service.py
│   ├── auth/
│   └── chat/
│
├── ai/
│   ├── intents/
│   ├── memory/
│   ├── llm/
│   └── router.py
│
├── api/                   # transport layer
│   ├── v1/
│   │   ├── users.py
│   │   ├── auth.py
│   │   └── chat.py
│
├── utils/
│   └── time.py
│
└── tests/



### ✅ 2️⃣ Verify port 8000 is free
netstat -ano | findstr :8000


If you still see a PID, kill it:

taskkill /PID <PID> /F


Example:

taskkill /PID 29232 /F

### ✅ 3️⃣ Restart cleanly (recommended command)

Activate venv first:

.\venv\Scripts\Activate.ps1


Then start Uvicorn the safe way:

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload


🚫 Do NOT use:

uvicorn main:app ...


unless main.py is in the root.
Your module path must match your folder structure.

### ✅ 4️⃣ Prevent zombie processes (important)
#### 🔹 Always stop Uvicorn cleanly

Press:

CTRL + C


Wait until you see:

Application shutdown complete.

### 🔹 Avoid PowerShell tab closes while reload is running

Windows doesn’t always clean child watcher processes.

### 🔹 Optional: Disable reload watcher if unstable
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

### 🧠 Pro tip (production-safe)

For local dev on Windows, I recommend:

python -m uvicorn app.main:app --reload --reload-dir app


This limits file watching and prevents zombie reload loops.



🧠 Resulting Auth Lifecycle
LOGIN
 ├─ create refresh token
 ├─ create session
 ├─ create access token

REFRESH
 ├─ validate refresh token
 ├─ rotate refresh token
 ├─ issue new access token

LOGOUT
 ├─ revoke refresh token
 ├─ deactivate session