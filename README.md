# UIDAI Sandbox Tech Lead Assignment - Django Edition

This is a fresh end-to-end implementation of the assignment using:
- **Backend:** Django + Django REST Framework
- **Frontend:** React + Vite
- **Crypto:** RSA-OAEP (frontend encrypts, backend decrypts)
- **Reliability Guard:** custom distributed-style token bucket limiter backed by a mock Redis-like cache
- **Eventing:** mock Kafka publisher abstraction

## Features
- `GET /api/v1/keys/public` returns the RSA public key
- `POST /api/v1/sandbox/secure-payload` decrypts, validates, enriches, and publishes an event
- Rate limit: **10 requests/second per `partner_id`**
- Frontend encrypts in a **Web Worker** so the UI remains responsive

## Folder structure

```text
uidai-django-techlead-assignment/
├── backend/
│   ├── sandbox_backend/
│   └── secure_payload/
└── frontend/
```

## Run backend

```bash
cd backend
python -m venv venv
```

### Windows
```bash
venv\Scripts\activate
```

### Linux / macOS
```bash
source venv/bin/activate
```

```bash
pip install -r requirements.txt
python manage.py runserver
```

Backend base URL: `http://localhost:8000`

## Run frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:3000`

## Run tests

```bash
cd backend
python -m pytest
```

## API examples

### Get public key
```bash
curl http://localhost:8000/api/v1/keys/public
```

### Secure payload flow
The intended flow is through the frontend, which fetches the key, encrypts in the browser, and sends the encrypted payload.

## Design notes
- The crypto layer is isolated in `secure_payload/services/crypto_service.py`
- The rate limiter is implemented from scratch in `secure_payload/services/rate_limiter.py`
- The mock distributed cache contract is in `secure_payload/services/cache.py`
- The middleware enforces rate limiting before request processing reaches decryption
- Kafka is represented through the `MockKafkaPublisher` abstraction for clean portability
