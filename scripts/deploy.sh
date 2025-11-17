#!/bin/bash

PROJECT_ID=$1
REGION="us-central1"

if [ -z "$PROJECT_ID" ]; then
    echo "Usage: ./deploy.sh PROJECT_ID"
    exit 1
fi

echo "Deploying Advanced Security Bot to GCP..."

# Set project
gcloud config set project $PROJECT_ID

# Enable APIs
echo "Enabling required APIs..."
gcloud services enable \
    aiplatform.googleapis.com \
    bigquery.googleapis.com \
    storage.googleapis.com \
    container.googleapis.com \
    logging.googleapis.com \
    monitoring.googleapis.com \
    secretmanager.googleapis.com \
    cloudkms.googleapis.com

# Deploy Terraform infrastructure
echo "Deploying infrastructure..."
cd terraform
terraform init
terraform plan -var="project_id=$PROJECT_ID"
terraform apply -var="project_id=$PROJECT_ID" -auto-approve
cd ..

# Build and push Docker image
echo "Building Docker image..."
docker build -t gcr.io/$PROJECT_ID/security-bot:latest .
docker push gcr.io/$PROJECT_ID/security-bot:latest

# Get GKE credentials
echo "Configuring kubectl..."
gcloud container clusters get-credentials security-bot-cluster --region=$REGION

# Create service account key
echo "Creating service account key..."
gcloud iam service-accounts keys create key.json \
    --iam-account=security-bot@$PROJECT_ID.iam.gserviceaccount.com

# Create Kubernetes secret
kubectl create secret generic security-bot-key --from-file=key.json=key.json

# Deploy to Kubernetes
echo "Deploying to GKE..."
sed "s/PROJECT_ID/$PROJECT_ID/g" k8s/security-bot-deployment.yaml | kubectl apply -f -

# Create sample wordlist in Cloud Storage
echo "Setting up security tools..."
gsutil mb gs://$PROJECT_ID-security-tools
echo -e "password\n123456\nadmin\nroot\nuser\nguest\ntest\ndemo\nqwerty\nabc123\nletmein\nwelcome\nmonkey\ndragon\nmaster" | gsutil cp - gs://$PROJECT_ID-security-tools/wordlists/common_passwords.txt

# Wait for deployment
echo "Waiting for deployment to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/security-bot

# Get external IP
EXTERNAL_IP=$(kubectl get service security-bot-service -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

echo "Deployment complete!"
echo "Security Bot is available at: http://$EXTERNAL_IP"
echo "BigQuery dataset: https://console.cloud.google.com/bigquery?project=$PROJECT_ID&ws=!1m4!1m3!3m2!1s$PROJECT_ID!2ssecurity_analytics"
echo "Cloud Logging: https://console.cloud.google.com/logs/query?project=$PROJECT_ID"
echo "Cloud Monitoring: https://console.cloud.google.com/monitoring?project=$PROJECT_ID"

# Clean up
rm key.json