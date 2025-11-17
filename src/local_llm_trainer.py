import json
import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer, Trainer, TrainingArguments
from torch.utils.data import Dataset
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

class LocalLLMTrainer:
    def __init__(self):
        self.model_name = "gpt2"
        self.tokenizer = GPT2Tokenizer.from_pretrained(self.model_name)
        self.model = GPT2LMHeadModel.from_pretrained(self.model_name)
        
        # Add padding token
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
    def prepare_training_data(self):
        """Prepare security-focused training data"""
        training_texts = [
            "scan network 192.168.1.0/24 -> This is a network scanning request to discover hosts and services",
            "crack password admin123 -> This is a password cracking attempt using dictionary attack",
            "vulnerability scan website -> This requests a security assessment of web applications",
            "analyze hash 5d41402abc4b2a76b9719d911017c592 -> This is hash analysis for MD5 hash cracking",
            "enumerate services on target -> This requests service discovery and banner grabbing",
            "how to secure web application -> This asks for security consultation and best practices",
            "port scan 192.168.1.1 -> This requests network port scanning for open services",
            "brute force login -> This describes password attack methodology",
            "check SSL certificate -> This requests SSL/TLS security assessment",
            "DNS security analysis -> This requests DNS configuration security review",
            "generate secure password -> This requests creation of strong password",
            "audit password policy -> This requests password security policy review",
            "network discovery scan -> This requests network reconnaissance activities",
            "web application firewall bypass -> This describes advanced penetration testing",
            "SQL injection testing -> This requests database security assessment",
            "cross-site scripting check -> This requests XSS vulnerability testing",
            "buffer overflow exploit -> This describes memory corruption attack",
            "privilege escalation techniques -> This requests post-exploitation methods",
            "social engineering awareness -> This requests security awareness training",
            "incident response planning -> This requests security incident procedures"
        ]
        
        return training_texts
    
    def train_model(self, output_dir="./security-gpt2"):
        """Train the model on security data"""
        print("Preparing training data...")
        training_texts = self.prepare_training_data()
        
        # Create dataset
        dataset = SecurityDataset(training_texts, self.tokenizer)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=output_dir,
            overwrite_output_dir=True,
            num_train_epochs=3,
            per_device_train_batch_size=2,
            save_steps=10,
            save_total_limit=2,
            prediction_loss_only=True,
            logging_steps=10,
        )
        
        # Create trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=dataset,
            tokenizer=self.tokenizer,
        )
        
        print("Starting training...")
        trainer.train()
        
        print("Saving model...")
        trainer.save_model()
        self.tokenizer.save_pretrained(output_dir)
        
        print(f"Model saved to {output_dir}")
        return output_dir
    
    def load_trained_model(self, model_path="./security-gpt2"):
        """Load the trained model"""
        if os.path.exists(model_path):
            self.model = GPT2LMHeadModel.from_pretrained(model_path)
            self.tokenizer = GPT2Tokenizer.from_pretrained(model_path)
            print(f"Loaded trained model from {model_path}")
            return True
        else:
            print(f"No trained model found at {model_path}")
            return False
    
    def generate_response(self, prompt, max_length=100):
        """Generate response using trained model"""
        inputs = self.tokenizer.encode(prompt, return_tensors='pt')
        
        with torch.no_grad():
            outputs = self.model.generate(
                inputs,
                max_length=max_length,
                num_return_sequences=1,
                temperature=0.7,
                pad_token_id=self.tokenizer.eos_token_id,
                do_sample=True
            )
        
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return response[len(prompt):].strip()

class TrainedSecurityBot:
    def __init__(self):
        self.trainer = LocalLLMTrainer()
        
        # Try to load trained model, fallback to base model
        if not self.trainer.load_trained_model():
            print("Using base GPT-2 model. Run training first for better results.")
    
    def chat(self, user_input: str) -> str:
        """Chat interface using trained model"""
        try:
            # Generate AI response
            ai_response = self.trainer.generate_response(user_input + " ->", max_length=150)
            
            # If AI response is too short or generic, provide rule-based response
            if len(ai_response) < 10 or "I don't know" in ai_response:
                return self._fallback_response(user_input)
            
            return ai_response
            
        except Exception as e:
            return self._fallback_response(user_input)
    
    def _fallback_response(self, user_input: str) -> str:
        """Fallback rule-based responses"""
        user_lower = user_input.lower()
        
        if "scan" in user_lower or "port" in user_lower:
            return "Network scanning involves discovering open ports and services on target systems using tools like nmap"
        elif "crack" in user_lower or "password" in user_lower:
            return "Password cracking uses dictionary attacks, brute force, or rule-based methods to test password strength"
        elif "vulnerability" in user_lower or "vuln" in user_lower:
            return "Vulnerability assessment identifies security weaknesses in systems, applications, and configurations"
        elif "hash" in user_lower:
            return "Hash analysis involves identifying hash types and attempting to crack them using wordlists or rainbow tables"
        else:
            return "I can help with security tasks like scanning, password testing, vulnerability assessment, and hash analysis"

def main():
    print("Local LLM Security Bot Trainer")
    print("1. Train new model")
    print("2. Use existing model")
    print("3. Chat with bot")
    
    choice = input("Choose option (1-3): ")
    
    if choice == "1":
        trainer = LocalLLMTrainer()
        print("Training model... This may take 10-30 minutes depending on your hardware.")
        model_path = trainer.train_model()
        print(f"Training complete! Model saved to {model_path}")
        
    elif choice == "2" or choice == "3":
        bot = TrainedSecurityBot()
        
        print("Security Bot ready! Type 'quit' to exit")
        while True:
            user_input = input("\nSecurityBot> ")
            
            if user_input.lower() == 'quit':
                break
            
            response = bot.chat(user_input)
            print(f"\n{response}")

if __name__ == "__main__":
    main()