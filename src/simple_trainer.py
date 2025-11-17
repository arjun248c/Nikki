import json
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np

class SimpleSecurityTrainer:
    def __init__(self):
        self.model = None
        self.responses = {}
        
    def create_training_data(self):
        """Create training data for security classification"""
        training_data = [
            # Network scanning
            ("scan network", "network_scan"),
            ("port scan target", "network_scan"),
            ("nmap scan", "network_scan"),
            ("discover hosts", "network_scan"),
            ("network discovery", "network_scan"),
            
            # Password operations
            ("crack password", "password_crack"),
            ("brute force", "password_crack"),
            ("dictionary attack", "password_crack"),
            ("password strength", "password_crack"),
            ("generate password", "password_crack"),
            
            # Vulnerability assessment
            ("vulnerability scan", "vulnerability_scan"),
            ("security assessment", "vulnerability_scan"),
            ("check vulnerabilities", "vulnerability_scan"),
            ("SSL certificate", "vulnerability_scan"),
            ("web security", "vulnerability_scan"),
            
            # Hash analysis
            ("crack hash", "hash_analysis"),
            ("analyze hash", "hash_analysis"),
            ("MD5 hash", "hash_analysis"),
            ("SHA hash", "hash_analysis"),
            ("decrypt hash", "hash_analysis"),
            
            # Service enumeration
            ("enumerate services", "service_enumeration"),
            ("banner grabbing", "service_enumeration"),
            ("service discovery", "service_enumeration"),
            ("fingerprint server", "service_enumeration"),
            
            # Security consultation
            ("security advice", "security_consultation"),
            ("best practices", "security_consultation"),
            ("how to secure", "security_consultation"),
            ("security recommendations", "security_consultation")
        ]
        
        # Response templates
        self.responses = {
            "network_scan": [
                "Network scanning identifies active hosts and open ports on target systems",
                "Use tools like nmap for comprehensive network discovery and port scanning",
                "Network reconnaissance helps map target infrastructure and services"
            ],
            "password_crack": [
                "Password attacks test credential strength using dictionary and brute force methods",
                "Strong passwords should be 12+ characters with mixed case, numbers, and symbols",
                "Use secure password generators and avoid common patterns"
            ],
            "vulnerability_scan": [
                "Vulnerability assessment identifies security weaknesses in systems and applications",
                "Check for missing security patches, misconfigurations, and exposed services",
                "Regular security scans help maintain strong security posture"
            ],
            "hash_analysis": [
                "Hash analysis involves identifying hash types and attempting to crack them",
                "Common hash types include MD5, SHA1, SHA256, and bcrypt",
                "Use rainbow tables or wordlists for hash cracking attempts"
            ],
            "service_enumeration": [
                "Service enumeration discovers running services and their versions",
                "Banner grabbing reveals service information for vulnerability assessment",
                "Identify services to understand attack surface and potential vulnerabilities"
            ],
            "security_consultation": [
                "Security best practices include regular updates, strong authentication, and monitoring",
                "Implement defense in depth with multiple security layers",
                "Regular security training and awareness programs are essential"
            ]
        }
        
        return training_data
    
    def train_classifier(self):
        """Train the intent classification model"""
        print("Creating training data...")
        training_data = self.create_training_data()
        
        # Separate features and labels
        texts = [item[0] for item in training_data]
        labels = [item[1] for item in training_data]
        
        print("Training classifier...")
        # Create pipeline with TF-IDF and Naive Bayes
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(ngram_range=(1, 2), max_features=1000)),
            ('classifier', MultinomialNB())
        ])
        
        # Train the model
        self.model.fit(texts, labels)
        
        print("Training complete!")
        return self.model
    
    def save_model(self, filename="security_model.pkl"):
        """Save trained model"""
        if self.model:
            with open(filename, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'responses': self.responses
                }, f)
            print(f"Model saved to {filename}")
    
    def load_model(self, filename="security_model.pkl"):
        """Load trained model"""
        try:
            with open(filename, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.responses = data['responses']
            print(f"Model loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"No model found at {filename}")
            return False
    
    def predict_intent(self, text):
        """Predict intent for given text"""
        if self.model:
            intent = self.model.predict([text])[0]
            confidence = max(self.model.predict_proba([text])[0])
            return intent, confidence
        return None, 0
    
    def generate_response(self, intent):
        """Generate response based on intent"""
        if intent in self.responses:
            import random
            return random.choice(self.responses[intent])
        return "I can help with security tasks like scanning, password testing, and vulnerability assessment"

class TrainedBot:
    def __init__(self):
        self.trainer = SimpleSecurityTrainer()
        
        # Try to load existing model
        if not self.trainer.load_model():
            print("No trained model found. Training new model...")
            self.trainer.train_classifier()
            self.trainer.save_model()
    
    def chat(self, user_input: str) -> str:
        """Chat with the trained bot"""
        intent, confidence = self.trainer.predict_intent(user_input)
        
        if confidence > 0.3:  # Confidence threshold
            response = self.trainer.generate_response(intent)
            return f"{response}\n\nIntent: {intent} (confidence: {confidence:.2f})"
        else:
            return "I'm not sure about that. Try asking about scanning, passwords, vulnerabilities, or hashes."

def main():
    print("Simple Security Bot Trainer")
    print("1. Train new model")
    print("2. Chat with bot")
    
    choice = input("Choose option (1-2): ")
    
    if choice == "1":
        trainer = SimpleSecurityTrainer()
        trainer.train_classifier()
        trainer.save_model()
        print("Training complete! You can now chat with the bot.")
    
    # Chat interface
    bot = TrainedBot()
    print("\nSecurity Bot ready! Type 'quit' to exit")
    
    while True:
        user_input = input("\nSecurityBot> ")
        
        if user_input.lower() == 'quit':
            break
        
        response = bot.chat(user_input)
        print(f"\n{response}")

if __name__ == "__main__":
    main()