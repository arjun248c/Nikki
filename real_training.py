import os
import json
from google.cloud import aiplatform
from google.cloud import storage
import vertexai
from vertexai.language_models import TextGenerationModel

def train_security_llm():
    """Real LLM training for security bot"""
    
    # Get project ID
    project_id = input("Enter your GCP Project ID: ")
    region = "us-central1"
    
    print(f"Initializing training for project: {project_id}")
    
    # Initialize Vertex AI
    vertexai.init(project=project_id, location=region)
    
    # Upload training data to Cloud Storage
    storage_client = storage.Client()
    bucket_name = f"{project_id}-security-tools"
    
    try:
        bucket = storage_client.bucket(bucket_name)
        if not bucket.exists():
            bucket = storage_client.create_bucket(bucket_name)
            print(f"Created bucket: {bucket_name}")
    except Exception as e:
        print(f"Bucket error: {e}")
        return
    
    # Upload training data
    blob = bucket.blob("training/security_dataset.jsonl")
    blob.upload_from_filename("training_data/security_dataset.jsonl")
    training_data_uri = f"gs://{bucket_name}/training/security_dataset.jsonl"
    print(f"Training data uploaded to: {training_data_uri}")
    
    # Start fine-tuning
    print("Starting model fine-tuning...")
    base_model = TextGenerationModel.from_pretrained("text-bison")
    
    tuning_job = base_model.tune_model(
        training_data=training_data_uri,
        train_steps=100,
        learning_rate=0.001,
        tuned_model_name="security-bot-tuned"
    )
    
    print(f"Tuning job started: {tuning_job.resource_name}")
    print("Training will take 1-2 hours. Check Vertex AI console for progress.")
    
    return tuning_job

if __name__ == "__main__":
    # Check authentication
    if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        print("Please set up GCP authentication:")
        print("1. gcloud auth application-default login")
        print("2. gcloud config set project YOUR_PROJECT_ID")
        print("3. Enable Vertex AI API")
        exit(1)
    
    train_security_llm()