@echo off
echo Setting up GCP for LLM Training...

set /p PROJECT_ID="Enter your GCP Project ID: "

echo Authenticating with GCP...
gcloud auth login

echo Setting project...
gcloud config set project %PROJECT_ID%

echo Enabling required APIs...
gcloud services enable aiplatform.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable bigquery.googleapis.com

echo Setting up application default credentials...
gcloud auth application-default login

echo Creating storage bucket...
gsutil mb gs://%PROJECT_ID%-security-tools

echo Setup complete! Now run: python real_training.py
pause