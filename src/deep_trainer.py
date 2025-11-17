import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer, Trainer, TrainingArguments
from torch.utils.data import Dataset
import json
import time

class SecurityDataset(Dataset):
    def __init__(self, texts, tokenizer, max_length=128):
        self.tokenizer = tokenizer
        self.texts = texts
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = self.texts[idx]
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': encoding['input_ids'].flatten()
        }

def create_extensive_training_data():
    """Create comprehensive security training dataset"""
    return [
        "Network scanning with nmap reveals open ports and services on target systems for security assessment",
        "Password cracking uses dictionary attacks and brute force methods to test credential strength",
        "Vulnerability scanning identifies security flaws in web applications and network infrastructure", 
        "Hash analysis involves identifying hash types like MD5, SHA1, SHA256 and attempting to crack them",
        "Service enumeration discovers running services and their versions through banner grabbing",
        "SQL injection attacks exploit database vulnerabilities by injecting malicious SQL code",
        "Cross-site scripting (XSS) allows attackers to inject malicious scripts into web pages",
        "Buffer overflow exploits target memory corruption vulnerabilities in applications",
        "Privilege escalation techniques allow attackers to gain higher system permissions",
        "Social engineering manipulates people to divulge confidential information",
        "Penetration testing follows a methodology of reconnaissance, scanning, exploitation, and reporting",
        "Network segmentation isolates critical systems to limit attack surface and lateral movement",
        "Intrusion detection systems monitor network traffic for suspicious activities and attacks",
        "Encryption protects data confidentiality using algorithms like AES, RSA, and elliptic curves",
        "Digital forensics involves collecting and analyzing evidence from compromised systems",
        "Incident response procedures help organizations respond to and recover from security breaches",
        "Risk assessment evaluates potential threats and vulnerabilities to determine security priorities",
        "Security awareness training educates users about phishing, malware, and social engineering",
        "Access control mechanisms ensure only authorized users can access sensitive resources",
        "Security monitoring involves continuous surveillance of systems for threats and anomalies"
    ] * 50  # Repeat for more training data

def train_deep_model():
    """Train deep learning model - takes 1-2 hours"""
    print("Starting Deep Learning Training...")
    print("This will take 1-2 hours depending on your hardware")
    print("=" * 60)
    
    start_time = time.time()
    
    # Load model and tokenizer
    print("Loading GPT-2 model...")
    model_name = "gpt2"
    tokenizer = GPT2Tokenizer.from_pretrained(model_name)
    model = GPT2LMHeadModel.from_pretrained(model_name)
    
    # Add padding token
    tokenizer.pad_token = tokenizer.eos_token
    
    # Prepare training data
    print("Preparing training data...")
    training_texts = create_extensive_training_data()
    print(f"Training samples: {len(training_texts)}")
    
    # Create dataset
    dataset = SecurityDataset(training_texts, tokenizer)
    
    # Training arguments for long training
    training_args = TrainingArguments(
        output_dir="./security-gpt2-deep",
        overwrite_output_dir=True,
        num_train_epochs=10,  # More epochs = longer training
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        warmup_steps=100,
        max_steps=2000,  # This will take ~1-2 hours
        save_steps=500,
        save_total_limit=2,
        logging_steps=50,
        learning_rate=5e-5,
        weight_decay=0.01,
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        tokenizer=tokenizer,
    )
    
    print("Starting training... Estimated time: 1-2 hours")
    print("Progress will be shown every 50 steps")
    
    # Train the model
    trainer.train()
    
    # Save model
    print("Saving trained model...")
    trainer.save_model()
    tokenizer.save_pretrained("./security-gpt2-deep")
    
    end_time = time.time()
    training_time = (end_time - start_time) / 3600  # Convert to hours
    
    print(f"Training complete! Time taken: {training_time:.2f} hours")
    print("Model saved to ./security-gpt2-deep")

def quick_demo():
    """Quick demo showing the difference"""
    print("Training Time Comparison:")
    print("=" * 40)
    print("1. Simple ML (what we did):     2-3 seconds")
    print("2. Deep Learning (full LLM):    1-2 hours")
    print("3. GCP Vertex AI fine-tuning:   1-2 hours")
    print()
    print("Would you like to start the 1-2 hour deep training? (y/n)")
    
    choice = input().lower()
    if choice == 'y':
        train_deep_model()
    else:
        print("Sticking with the quick 3-second model we already trained!")

if __name__ == "__main__":
    quick_demo()