#!/usr/bin/env bash
# Module 9: Deploy MediAssist AI (MCP Server, FastAPI Backend, Streamlit UI) to Azure Container Apps
set -euo pipefail

RESOURCE_GROUP="${AZURE_RESOURCE_GROUP:-rg-mediassist-capstone}"
LOCATION="${AZURE_LOCATION:-centralindia}"
ACR_NAME="${AZURE_ACR_NAME:-acrmediassist$RANDOM}"
ACA_ENV="${AZURE_ACA_ENV:-env-mediassist}"

echo "1. Creating Resource Group..."
az group create --name "$RESOURCE_GROUP" --location "$LOCATION"

echo "2. Creating Azure Container Registry..."
az acr create --resource-group "$RESOURCE_GROUP" --name "$ACR_NAME" --sku Basic --admin-enabled true
az acr login --name "$ACR_NAME"
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --query loginServer -o tsv)

echo "3. Building & Pushing Docker Images..."
docker build -f Dockerfile.mcp -t "$ACR_LOGIN_SERVER/mediassist-mcp:latest" .
docker build -f Dockerfile.backend -t "$ACR_LOGIN_SERVER/mediassist-backend:latest" .
docker build -f Dockerfile.frontend -t "$ACR_LOGIN_SERVER/mediassist-frontend:latest" .

docker push "$ACR_LOGIN_SERVER/mediassist-mcp:latest"
docker push "$ACR_LOGIN_SERVER/mediassist-backend:latest"
docker push "$ACR_LOGIN_SERVER/mediassist-frontend:latest"

echo "4. Creating Azure Container Apps Environment..."
az containerapp env create --name "$ACA_ENV" --resource-group "$RESOURCE_GROUP" --location "$LOCATION"

echo "5. Deploying MCP Server (Internal Ingress Only)..."
az containerapp create   --name mediassist-mcp   --resource-group "$RESOURCE_GROUP"   --environment "$ACA_ENV"   --image "$ACR_LOGIN_SERVER/mediassist-mcp:latest"   --target-port 8001 --ingress internal   --registry-server "$ACR_LOGIN_SERVER"   --env-vars PG_HOST="$PG_HOST" PG_PORT="$PG_PORT" PG_DATABASE="$PG_DATABASE" PG_USER="$PG_USER" PG_PASSWORD="$PG_PASSWORD"

MCP_FQDN=$(az containerapp show --name mediassist-mcp --resource-group "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv)

echo "6. Deploying FastAPI Backend..."
az containerapp create   --name mediassist-backend   --resource-group "$RESOURCE_GROUP"   --environment "$ACA_ENV"   --image "$ACR_LOGIN_SERVER/mediassist-backend:latest"   --target-port 8000 --ingress external   --registry-server "$ACR_LOGIN_SERVER"   --env-vars OPENAI_API_KEY="$OPENAI_API_KEY" LLM_PROVIDER="${LLM_PROVIDER:-openai}" MCP_SERVER_URL="https://$MCP_FQDN/sse"

BACKEND_FQDN=$(az containerapp show --name mediassist-backend --resource-group "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv)

echo "7. Deploying Streamlit Frontend..."
az containerapp create   --name mediassist-frontend   --resource-group "$RESOURCE_GROUP"   --environment "$ACA_ENV"   --image "$ACR_LOGIN_SERVER/mediassist-frontend:latest"   --target-port 8501 --ingress external   --registry-server "$ACR_LOGIN_SERVER"   --env-vars BACKEND_URL="https://$BACKEND_FQDN"

UI_FQDN=$(az containerapp show --name mediassist-frontend --resource-group "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv)
echo "Deployment complete! Open MediAssist AI at: https://$UI_FQDN"
