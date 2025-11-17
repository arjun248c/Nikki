from kfp.v2 import dsl, compiler
from google.cloud import aiplatform

@dsl.component(
    base_image="gcr.io/deeplearning-platform-release/tf2-cpu.2-8:latest",
    packages_to_install=["google-cloud-aiplatform", "google-cloud-storage", "vertexai"]
)
def prepare_training_data(project_id: str, bucket_name: str) -> str:
    """Prepare and upload training data for LLM fine-tuning"""
    from google.cloud import storage
    import json
    
    # Security-focused training data
    training_examples = [
        {"input_text": "scan network 192.168.1.0/24", "output_text": "network_scan"},
        {"input_text": "crack password admin123", "output_text": "password_crack"},
        {"input_text": "vulnerability scan website", "output_text": "vulnerability_scan"},
        {"input_text": "analyze hash MD5", "output_text": "hash_analysis"},
        {"input_text": "enumerate services", "output_text": "service_enumeration"},
        {"input_text": "security best practices", "output_text": "security_consultation"}
    ]
    
    # Convert to JSONL
    jsonl_data = "\n".join([json.dumps(item) for item in training_examples])
    
    # Upload to Cloud Storage
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob("training/security_training.jsonl")
    blob.upload_from_string(jsonl_data)
    
    return f"gs://{bucket_name}/training/security_training.jsonl"

@dsl.component(
    base_image="gcr.io/deeplearning-platform-release/tf2-cpu.2-8:latest",
    packages_to_install=["google-cloud-aiplatform", "vertexai"]
)
def fine_tune_model(project_id: str, training_data_uri: str, region: str) -> str:
    """Fine-tune LLM for security tasks"""
    import vertexai
    from vertexai.language_models import TextGenerationModel
    
    vertexai.init(project=project_id, location=region)
    
    base_model = TextGenerationModel.from_pretrained("text-bison")
    
    tuning_job = base_model.tune_model(
        training_data=training_data_uri,
        train_steps=200,
        learning_rate=0.001,
        tuned_model_name="security-bot-tuned"
    )
    
    return tuning_job.resource_name

@dsl.component(
    base_image="gcr.io/deeplearning-platform-release/tf2-cpu.2-8:latest",
    packages_to_install=["google-cloud-aiplatform"]
)
def deploy_model(project_id: str, model_name: str, region: str) -> str:
    """Deploy fine-tuned model to endpoint"""
    from google.cloud import aiplatform
    
    aiplatform.init(project=project_id, location=region)
    
    # Find the tuned model
    models = aiplatform.Model.list(filter=f'display_name="{model_name}"')
    if not models:
        raise ValueError(f"Model {model_name} not found")
    
    model = models[0]
    
    # Create endpoint
    endpoint = aiplatform.Endpoint.create(
        display_name=f"{model_name}-endpoint"
    )
    
    # Deploy model
    endpoint.deploy(
        model=model,
        machine_type="n1-standard-4"
    )
    
    return endpoint.resource_name

@dsl.pipeline(name="security-llm-training-pipeline")
def security_llm_pipeline(
    project_id: str,
    region: str = "us-central1",
    bucket_name: str = None
):
    """Complete pipeline for training security LLM"""
    
    if not bucket_name:
        bucket_name = f"{project_id}-security-tools"
    
    # Prepare training data
    data_task = prepare_training_data(
        project_id=project_id,
        bucket_name=bucket_name
    )
    
    # Fine-tune model
    tune_task = fine_tune_model(
        project_id=project_id,
        training_data_uri=data_task.output,
        region=region
    )
    
    # Deploy model
    deploy_task = deploy_model(
        project_id=project_id,
        model_name="security-bot-tuned",
        region=region
    )
    
    deploy_task.after(tune_task)

if __name__ == "__main__":
    compiler.Compiler().compile(security_llm_pipeline, "security_llm_pipeline.yaml")