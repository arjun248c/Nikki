from google.cloud import aiplatform
from google.cloud import storage
import vertexai
from vertexai.language_models import TextGenerationModel
import json
import pandas as pd

class SecurityLLMTrainer:
    def __init__(self, project_id: str, region: str = "us-central1"):
        self.project_id = project_id
        self.region = region
        vertexai.init(project=project_id, location=region)
        self.storage_client = storage.Client()
        
    def create_training_data(self):
        """Create security-focused training dataset"""
        training_data = [
            {
                "input_text": "scan 192.168.1.1",
                "output_text": "network_scan"
            },
            {
                "input_text": "crack password admin123",
                "output_text": "password_crack"
            },
            {
                "input_text": "check vulnerabilities in example.com",
                "output_text": "vulnerability_scan"
            },
            {
                "input_text": "analyze hash 5d41402abc4b2a76b9719d911017c592",
                "output_text": "hash_analysis"
            },
            {
                "input_text": "enumerate services on target",
                "output_text": "service_enumeration"
            },
            {
                "input_text": "how to secure web application",
                "output_text": "security_consultation"
            },
            {
                "input_text": "port scan network range",
                "output_text": "network_scan"
            },
            {
                "input_text": "brute force attack on login",
                "output_text": "password_crack"
            },
            {
                "input_text": "SSL certificate check",
                "output_text": "vulnerability_scan"
            },
            {
                "input_text": "DNS security analysis",
                "output_text": "vulnerability_scan"
            }
        ]
        
        # Convert to JSONL format
        jsonl_data = []
        for item in training_data:
            jsonl_data.append(json.dumps(item))
        
        return "\n".join(jsonl_data)
    
    def upload_training_data(self, training_data: str):
        """Upload training data to Cloud Storage"""
        bucket_name = f"{self.project_id}-security-tools"
        blob_name = "training/security_training_data.jsonl"
        
        bucket = self.storage_client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        blob.upload_from_string(training_data)
        
        return f"gs://{bucket_name}/{blob_name}"
    
    def fine_tune_model(self, training_data_uri: str):
        """Fine-tune text-bison model for security tasks"""
        base_model = TextGenerationModel.from_pretrained("text-bison")
        
        tuning_job = base_model.tune_model(
            training_data=training_data_uri,
            train_steps=100,
            learning_rate=0.001,
            tuned_model_name="security-bot-tuned"
        )
        
        return tuning_job
    
    def deploy_tuned_model(self, tuned_model_name: str):
        """Deploy fine-tuned model to endpoint"""
        model = aiplatform.Model.list(
            filter=f'display_name="{tuned_model_name}"'
        )[0]
        
        endpoint = aiplatform.Endpoint.create(
            display_name=f"{tuned_model_name}-endpoint"
        )
        
        endpoint.deploy(
            model=model,
            machine_type="n1-standard-4"
        )
        
        return endpoint

def main():
    project_id = input("Enter GCP Project ID: ")
    
    trainer = SecurityLLMTrainer(project_id)
    
    print("Creating security training dataset...")
    training_data = trainer.create_training_data()
    
    print("Uploading training data...")
    data_uri = trainer.upload_training_data(training_data)
    print(f"Training data uploaded to: {data_uri}")
    
    print("Starting model fine-tuning...")
    tuning_job = trainer.fine_tune_model(data_uri)
    print(f"Tuning job started: {tuning_job.resource_name}")
    
    print("Fine-tuning in progress. This may take 1-2 hours.")
    print("Check status in Vertex AI console.")

if __name__ == "__main__":
    main()