from google.cloud import aiplatform
from google.cloud import logging
from google.cloud import secretmanager
import vertexai
from vertexai.language_models import ChatModel
import hashlib
import socket
import requests
import json

class GCPSecurityBot:
    def __init__(self, project_id: str):
        self.project_id = project_id
        vertexai.init(project=project_id, location="us-central1")
        self.chat_model = ChatModel.from_pretrained("chat-bison")
        self.logger = logging.Client().logger("security-bot")
        self.secret_client = secretmanager.SecretManagerServiceClient()
        
    def chat(self, user_input: str) -> str:
        """AI-powered security assistant"""
        # Use Vertex AI to understand intent
        intent_prompt = f"""
        Analyze this security request and classify it:
        "{user_input}"
        
        Categories: password_attack, network_scan, vulnerability_test, hash_analysis, general_help
        Return only the category.
        """
        
        try:
            intent = self.chat_model.start_chat().send_message(intent_prompt).text.strip().lower()
            
            if "password" in intent:
                return self._password_tools(user_input)
            elif "network" in intent or "scan" in intent:
                return self._network_tools(user_input)
            elif "vulnerability" in intent or "vuln" in intent:
                return self._vulnerability_tools(user_input)
            elif "hash" in intent:
                return self._hash_tools(user_input)
            else:
                return self._ai_security_advice(user_input)
                
        except Exception as e:
            self.logger.log_struct({"error": str(e), "input": user_input})
            return "Error processing request. Check logs."
    
    def _password_tools(self, query: str) -> str:
        """Password security tools"""
        # Extract target using AI
        extract_prompt = f"Extract the target/password from this request: '{query}'. Return only the target."
        
        try:
            target = self.chat_model.start_chat().send_message(extract_prompt).text.strip()
            
            if "generate" in query.lower():
                import secrets
                import string
                chars = string.ascii_letters + string.digits + "!@#$%^&*"
                password = ''.join(secrets.choice(chars) for _ in range(16))
                return f"Generated secure password: {password}"
            
            elif "crack" in query.lower():
                return self._simulate_crack(target)
            
            elif "strength" in query.lower():
                return self._check_password_strength(target)
            
            return "Password tools: generate, crack, strength"
            
        except Exception as e:
            return f"Password tool error: {str(e)}"
    
    def _simulate_crack(self, target: str) -> str:
        """Simulate password cracking (educational)"""
        common_passwords = [
            "password", "123456", "admin", "root", "user",
            "guest", "test", "demo", "qwerty", "abc123"
        ]
        
        for i, pwd in enumerate(common_passwords):
            if pwd.lower() == target.lower():
                self.logger.log_struct({
                    "action": "password_crack_simulation",
                    "target": target,
                    "attempts": i + 1,
                    "success": True
                })
                return f"WARNING: Weak password detected! '{pwd}' found in {i+1} attempts"
        
        self.logger.log_struct({
            "action": "password_crack_simulation", 
            "target": target,
            "success": False
        })
        return f"Password '{target}' not in common dictionary (good!)"
    
    def _check_password_strength(self, password: str) -> str:
        """Analyze password strength"""
        score = 0
        feedback = []
        
        if len(password) >= 8:
            score += 1
        else:
            feedback.append("Use 8+ characters")
            
        if any(c.islower() for c in password):
            score += 1
        else:
            feedback.append("Add lowercase letters")
            
        if any(c.isupper() for c in password):
            score += 1
        else:
            feedback.append("Add uppercase letters")
            
        if any(c.isdigit() for c in password):
            score += 1
        else:
            feedback.append("Add numbers")
            
        if any(c in "!@#$%^&*" for c in password):
            score += 1
        else:
            feedback.append("Add special characters")
        
        strength = ["Very Weak", "Weak", "Fair", "Good", "Strong"][score]
        
        result = f"Password strength: {strength} ({score}/5)"
        if feedback:
            result += f"\nSuggestions: {', '.join(feedback)}"
            
        return result
    
    def _network_tools(self, query: str) -> str:
        """Network security tools"""
        # Extract target using AI
        extract_prompt = f"Extract IP address or domain from: '{query}'. Return only the target."
        
        try:
            target = self.chat_model.start_chat().send_message(extract_prompt).text.strip()
            
            # Basic port scan
            open_ports = []
            common_ports = [22, 80, 443, 3389, 21, 25]
            
            for port in common_ports:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    result = sock.connect_ex((target, port))
                    if result == 0:
                        open_ports.append(port)
                    sock.close()
                except:
                    pass
            
            self.logger.log_struct({
                "action": "port_scan",
                "target": target,
                "open_ports": open_ports
            })
            
            return f"Port scan of {target}:\nOpen ports: {open_ports if open_ports else 'None detected'}"
            
        except Exception as e:
            return f"Network scan error: {str(e)}"
    
    def _vulnerability_tools(self, query: str) -> str:
        """Vulnerability assessment tools"""
        extract_prompt = f"Extract target URL or IP from: '{query}'. Return only the target."
        
        try:
            target = self.chat_model.start_chat().send_message(extract_prompt).text.strip()
            
            vulnerabilities = []
            
            # Check HTTP security headers
            try:
                if not target.startswith("http"):
                    target = f"http://{target}"
                    
                response = requests.get(target, timeout=5)
                
                security_headers = [
                    'X-Frame-Options', 'X-XSS-Protection',
                    'X-Content-Type-Options', 'Strict-Transport-Security'
                ]
                
                missing = [h for h in security_headers if h not in response.headers]
                if missing:
                    vulnerabilities.append(f"Missing security headers: {missing}")
                
                # Check for HTTPS
                if target.startswith("http://"):
                    vulnerabilities.append("Site not using HTTPS")
                    
            except Exception as e:
                vulnerabilities.append(f"HTTP check failed: {str(e)}")
            
            self.logger.log_struct({
                "action": "vulnerability_scan",
                "target": target,
                "vulnerabilities": vulnerabilities
            })
            
            if vulnerabilities:
                return f"Vulnerabilities found in {target}:\n" + "\n".join(f"• {v}" for v in vulnerabilities)
            else:
                return f"No obvious vulnerabilities detected in {target}"
                
        except Exception as e:
            return f"Vulnerability scan error: {str(e)}"
    
    def _hash_tools(self, query: str) -> str:
        """Hash analysis tools"""
        extract_prompt = f"Extract hash value from: '{query}'. Return only the hash."
        
        try:
            hash_value = self.chat_model.start_chat().send_message(extract_prompt).text.strip()
            
            # Identify hash type
            hash_len = len(hash_value)
            if hash_len == 32:
                hash_type = "MD5"
            elif hash_len == 40:
                hash_type = "SHA1"
            elif hash_len == 64:
                hash_type = "SHA256"
            else:
                hash_type = "Unknown"
            
            # Try to crack with common words
            common_words = ["password", "admin", "123456", "root", "test", "user"]
            
            for word in common_words:
                if hash_type == "MD5":
                    test_hash = hashlib.md5(word.encode()).hexdigest()
                elif hash_type == "SHA1":
                    test_hash = hashlib.sha1(word.encode()).hexdigest()
                elif hash_type == "SHA256":
                    test_hash = hashlib.sha256(word.encode()).hexdigest()
                else:
                    continue
                    
                if test_hash.lower() == hash_value.lower():
                    self.logger.log_struct({
                        "action": "hash_crack",
                        "hash_type": hash_type,
                        "cracked": True,
                        "plaintext": word
                    })
                    return f"Hash type: {hash_type}\nWARNING: Hash cracked: '{word}'"
            
            return f"Hash type: {hash_type}\nHash not cracked with common words"
            
        except Exception as e:
            return f"Hash analysis error: {str(e)}"
    
    def _ai_security_advice(self, query: str) -> str:
        """AI-powered security advice"""
        advice_prompt = f"""
        You are a cybersecurity expert. Provide practical security advice for this question:
        "{query}"
        
        Focus on:
        - Actionable steps
        - Best practices
        - Risk mitigation
        - Keep it under 150 words
        """
        
        try:
            response = self.chat_model.start_chat().send_message(advice_prompt)
            
            self.logger.log_struct({
                "action": "security_advice",
                "query": query,
                "response_length": len(response.text)
            })
            
            return response.text
            
        except Exception as e:
            return f"AI advice error: {str(e)}"

def main():
    print("GCP AI Security Bot - White Hat Testing")
    print("WARNING: For authorized testing only!")
    
    project_id = input("Enter GCP Project ID (or 'demo' for local mode): ")
    
    if project_id.lower() == 'demo':
        # Local demo mode
        from main import WhiteHatBot
        bot = WhiteHatBot()
        
        while True:
            user_input = input("\nDemo> ")
            if user_input.lower() == 'quit':
                break
            print(bot.chat(user_input))
    else:
        # GCP mode
        bot = GCPSecurityBot(project_id)
        
        while True:
            user_input = input("\nGCP-Security> ")
            if user_input.lower() == 'quit':
                break
            print(bot.chat(user_input))

if __name__ == "__main__":
    main()