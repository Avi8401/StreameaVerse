# Multimedia Platform

Cloud-native multimedia sharing platform scaffold for Azure. Repo includes:

- `frontend/` static web app for upload and browse flows
- `backend/` Flask REST API for asset CRUD and media upload
- `infra/` Bicep templates for Azure resources
- `logicapps/` Logic App workflow definition for CRUD proxy flow
- `.github/workflows/` CI/CD pipelines
- `tests/` backend API tests

## Target Azure Architecture

- Azure Static Web Apps for frontend
- Azure App Service for backend API
- Azure Blob Storage for binary media
- Azure Cosmos DB for metadata
- Azure Logic Apps for asset workflow orchestration
- Azure Key Vault + Managed Identity for secrets
- Azure Application Insights + Azure Monitor for telemetry

## Local Run

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
python app.py
```

API base URL: `http://127.0.0.1:8000`

### Frontend

Open `frontend/index.html` in browser for quick smoke test, or serve with any static file server.

## Required Environment Variables

See `.env.example`.

## Deploy

1. Create Azure resources with `infra/main.bicep`
2. Configure GitHub secrets used by workflows
3. Push to `main` to trigger CI/CD

## Minimum User Flows

1. Create asset metadata
2. Upload file for asset
3. Browse assets
4. View asset details
5. Update metadata
6. Delete asset and blob
