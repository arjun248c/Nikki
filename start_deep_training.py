import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer, Trainer, TrainingArguments
from torch.utils.data import Dataset
import json
import time
import os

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

def create_training_data():
    """Create security training dataset"""
    base_texts = [
        "Network scanning with nmap reveals open ports and services on target systems",
        "Password cracking uses dictionary attacks to test credential strength",
        "Vulnerability scanning identifies security flaws in web applications", 
        "Hash analysis involves cracking MD5, SHA1, and SHA256 hashes",
        "Service enumeration discovers running services through banner grabbing",
        "SQL injection exploits database vulnerabilities with malicious queries",
        "Cross-site scripting allows injection of malicious scripts",
        "Buffer overflow exploits target memory corruption vulnerabilities",
        "Privilege escalation gains higher system permissions",
        "Social engineering manipulates people for information disclosure"
    ]
    
    # Expand dataset
    expanded_texts = []
    for text in base_texts:
        expanded_texts.extend([text] * 100)  # Repeat for more training data
    
    return expanded_texts

def start_training():
    """Start the 1-2 hour training process"""
    print("STARTING DEEP LEARNING TRAINING")
    print("=" * 60)
    print("Estimated time: 1-2 hours")
    print("Hardware: CPU training (GPU would be faster)")
    print("Progress updates every 50 steps")
    print("Model will be saved to ./security-gpt2-deep/")
    print("=" * 60)
    
    start_time = time.time()
    
    # Load model
    print("Loading GPT-2 model...")
    model_name = "gpt2"
    tokenizer = GPT2Tokenizer.from_pretrained(model_name)
    model = GPT2LMHeadModel.from_pretrained(model_name)
    tokenizer.pad_token = tokenizer.eos_token
    
    # Prepare data
    print("Preparing training data...")
    training_texts = create_training_data()
    print(f"Training samples: {len(training_texts)}")
    
    dataset = SecurityDataset(training_texts, tokenizer)
    
    # Training configuration
    training_args = TrainingArguments(
        output_dir="./security-gpt2-deep",
        overwrite_output_dir=True,
        num_train_epochs=5,
        per_device_train_batch_size=2,
        gradient_accumulation_steps=2,
        warmup_steps=50,
        max_steps=1000,  # Reduced for demo
        save_steps=250,
        logging_steps=50,
        learning_rate=5e-5,
        weight_decay=0.01,
        logging_dir='./logs',
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        tokenizer=tokenizer,
    )
    
    print("TRAINING STARTED!")
    print("You can monitor progress in:")
    print("   - This console (updates every 50 steps)")
    print("   - ./logs/ directory (TensorBoard logs)")
    print("   - Task Manager (CPU/Memory usage)")
    print("   - ./security-gpt2-deep/ (model checkpoints)")
    print()
    
    # Start training
    trainer.train()
    
    # Save final model
    print("Saving final model...")
    trainer.save_model()
    tokenizer.save_pretrained("./security-gpt2-deep")
    
    end_time = time.time()
    training_time = (end_time - start_time) / 60  # Convert to minutes
    
    print("=" * 60)
    print("TRAINING COMPLETE!")
    print(f"Total time: {training_time:.1f} minutes")
    print("Model saved to: ./security-gpt2-deep/")
    print("Your security LLM is ready!")
    print("=" * 60)

if __name__ == "__main__":
    start_training()