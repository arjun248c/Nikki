#!/bin/bash

PROJECT_ID=$1
REGION="us-central1"

if [ -z "$PROJECT_ID" ]; then
    echo "Usage: ./train_llm.sh PROJECT_ID"
    exit 1
fi

echo "Training Custom Security LLM..."

# Set project
gcloud config set project $PROJECT_ID

# Upload training data to Cloud Storage
echo "Uploading training data..."
gsutil cp training_data/security_dataset.jsonl gs://$PROJECT_ID-security-tools/training/

# Start LLM training
echo "Starting model fine-tuning..."
python src/llm_training.py

echo "Training initiated. Check Vertex AI console for progress."
echo "Training typically takes 1-2 hours."
echo "Once complete, the bot will automatically use the custom model."