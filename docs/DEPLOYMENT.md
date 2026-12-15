# Deployment, Operations & Backup Guide

## 1. Architecture & Services
- **Backend:** Django 5.1 + DRF + Strawberry GraphQL (`growwera_backend` on port `8000`)
- **Worker:** Celery + Redis (`growwera_celery_worker`)
- **Frontend:** React + TypeScript + Vite (`growwera_frontend` on port `5173`)
- **Database:** PostgreSQL 16 (`growwera_postgres` on port `5432`)
- **Cache/Broker:** Redis 7 (`growwera_redis` on port `6379`)
- **Object Storage (Optional Profile):** SeaweedFS S3-compatible gateway (`docker compose --profile storage up -d`)

## 2. Running Locally with Docker
```powershell
docker compose up -d
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

## 3. Running Tests & Verification
```powershell
# Django system checks & migration drift check
docker compose exec -T backend python manage.py check
docker compose exec -T backend python manage.py makemigrations --check --dry-run

# Full backend pytest suite against PostgreSQL
docker compose exec -T backend pytest -v

# Frontend tests & production build
cd frontend
npm test
npm run build
```

## 4. PostgreSQL Backup & Restore
### Backup
```powershell
docker compose exec -T postgres pg_dump -U growwera -Fc growwera_crm > backup_$(Get-Date -Format yyyyMMdd_HHmmss).dump
```

### Restore
```powershell
Get-Content backup_file.dump -Raw | docker compose exec -T postgres pg_restore -U growwera -d growwera_crm --clean --if-exists
```

## 5. Production Hardening Checklist
- Set `DJANGO_SETTINGS_MODULE=config.settings.production`
- Set `DEBUG=False`, strong `SECRET_KEY` (>= 32 bytes), explicit `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and `CSRF_TRUSTED_ORIGINS`
- Terminate TLS (HTTPS) at reverse proxy / load balancer
- Set `USE_S3_STORAGE=true` and configure S3 credentials outside Git
- Restrict PostgreSQL (`5432`) and Redis (`6379`) to private network only
