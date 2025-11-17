from google.cloud import aiplatform
import vertexai
from vertexai.language_models import TextGenerationModel
import json

class CustomSecurityBot:
    def __init__(self, project_id: str, region: str = "us-central1"):
        self.project_id = project_id
        self.region = region
        vertexai.init(project=project_id, location=region)
        
        # Try to load custom tuned model, fallback to base model
        try:
            self.model = TextGenerationModel.from_pretrained("security-bot-tuned")
            print("Using custom-trained security model")
        except:
            self.model = TextGenerationModel.from_pretrained("text-bison")
            print("Using base text-bison model")
    
    def classify_security_intent(self, user_input: str) -> str:
        """Use custom model to classify security intent"""
        prompt = f"""
        You are a cybersecurity expert AI. Classify this security request:
        
        Input: "{user_input}"
        
        Categories:
        - network_scan: Port scanning, network discovery
        - password_crack: Password attacks, brute force
        - vulnerability_scan: Security assessment, vuln checks
        - hash_analysis: Hash cracking, identification
        - service_enumeration: Service discovery, banner grabbing
        - security_consultation: General security advice
        
        Return only the category name.
        """
        
        response = self.model.predict(prompt, max_output_tokens=50)
        return response.text.strip().lower()
    
    def generate_security_advice(self, query: str) -> str:
        """Generate security-specific advice"""
        prompt = f"""
        You are an expert white hat hacker and cybersecurity consultant. 
        Provide detailed, actionable security advice for:
        
        Query: "{query}"
        
        Include:
        1. Risk assessment
        2. Specific recommendations
        3. Implementation steps
        4. Tools to use
        5. Best practices
        
        Focus on ethical hacking and authorized testing only.
        """
        
        response = self.model.predict(
            prompt, 
            max_output_tokens=500,
            temperature=0.2
        )
        return response.text
    
    def generate_attack_methodology(self, target_type: str) -> str:
        """Generate ethical attack methodology"""
        prompt = f"""
        As a white hat security expert, outline an ethical penetration testing methodology for:
        
        Target Type: {target_type}
        
        Provide step-by-step approach including:
        1. Reconnaissance phase
        2. Scanning and enumeration
        3. Vulnerability assessment
        4. Exploitation (ethical)
        5. Post-exploitation
        6. Reporting
        
        Emphasize authorized testing only.
        """
        
        response = self.model.predict(
            prompt,
            max_output_tokens=800,
            temperature=0.3
        )
        return response.text
    
    def explain_vulnerability(self, vuln_name: str) -> str:
        """Explain vulnerability in detail"""
        prompt = f"""
        Explain the {vuln_name} vulnerability:
        
        1. Technical description
        2. How it works
        3. Impact and risks
        4. Detection methods
        5. Mitigation strategies
        6. Real-world examples
        
        Keep it technical but understandable.
        """
        
        response = self.model.predict(
            prompt,
            max_output_tokens=600,
            temperature=0.1
        )
        return response.text

def main():
    project_id = input("Enter GCP Project ID: ")
    bot = CustomSecurityBot(project_id)
    
    print("Custom Security Bot with Trained LLM")
    print("Type 'quit' to exit")
    
    while True:
        user_input = input("\nSecurityBot> ")
        
        if user_input.lower() == 'quit':
            break
        
        # Classify intent
        intent = bot.classify_security_intent(user_input)
        print(f"Intent: {intent}")
        
        # Generate appropriate response
        if "consultation" in intent:
            response = bot.generate_security_advice(user_input)
        elif "vulnerability" in intent:
            response = bot.explain_vulnerability(user_input)
        else:
            response = bot.generate_attack_methodology(user_input)
        
        print(f"\nResponse:\n{response}")

if __name__ == "__main__":
    main()