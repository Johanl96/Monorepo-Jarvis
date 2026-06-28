# Jarvis Backend

Microservicio FastAPI — Motor de orquestación e inteligencia del sistema Jarvis.

## Stack

| Componente | Tecnología |
|---|---|
| Framework | FastAPI 0.115 |
| Servidor ASGI | Uvicorn |
| Configuración | Pydantic Settings (`.env`) |
| Seguridad Webhooks | HMAC-SHA256 |

## Estructura

```
jarvis_backend/
├── app/
│   ├── main.py                        # Entrypoint FastAPI + lifespan
│   ├── api/
│   │   └── v1/
│   │       ├── router.py              # Agregador de routers
│   │       └── endpoints/
│   │           ├── health.py          # GET /health, GET /health/ready
│   │           └── webhooks.py        # POST /webhooks/n8n
│   ├── core/
│   │   ├── config.py                  # Settings desde .env
│   │   ├── logger.py                  # Logger centralizado
│   │   └── security.py                # Validación de firma HMAC
│   ├── schemas/
│   │   ├── health.py                  # Schemas de respuesta de salud
│   │   └── webhook.py                 # Schemas de payload webhook
│   └── services/
│       └── webhook_service.py         # Dispatch table de eventos
├── tests/
│   └── test_phase1.py                 # Tests de integración
├── .env.example                       # Plantilla de variables de entorno
├── requirements.txt
└── run.py                             # Entrypoint de producción
```

## Setup rápido

```bash
# 1. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar entorno
cp .env.example .env
# Editar .env con tus valores reales

# 4. Levantar servidor de desarrollo
python run.py
# o con recarga automática:
uvicorn app.main:app --reload --port 8000
```

## Endpoints base

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/v1/health` | Liveness probe |
| `GET` | `/api/v1/health/ready` | Readiness probe con chequeo de dependencias |
| `POST` | `/api/v1/webhooks/n8n` | Receptor de eventos desde n8n |
| `GET` | `/docs` | Swagger UI interactivo |

## Autenticación de Webhooks

El endpoint `/webhooks/n8n` requiere el header `X-Jarvis-Signature` con la firma
HMAC-SHA256 del cuerpo de la solicitud usando `WEBHOOK_SECRET`.

```python
import hashlib, hmac, json

secret = "tu_webhook_secret"
payload = {"event": "task.created", "source": "n8n", "data": {}}
body = json.dumps(payload, separators=(",", ":")).encode()
signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
```

## Tests

```bash
pytest tests/ -v
```
