from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch
import requests
import socket
import hashlib
import nmap
import json

class HuggingFaceSecurityBot:
    def __init__(self):
        # Load pre-trained model for text generation
        self.model_name = "microsoft/DialoGPT-medium"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(self.model_name)
        
        # Add padding token
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        self.nm = nmap.PortScanner()
        
    def chat(self, user_input: str) -> str:
        """Main chat interface"""
        try:
            # Simple keyword-based intent classification
            intent = self._classify_intent(user_input)
            
            if "password" in intent:
                return self._password_operations(user_input)
            elif "network" in intent or "scan" in intent:
                return self._network_operations(user_input)
            elif "vulnerability" in intent:
                return self._vulnerability_operations(user_input)
            elif "hash" in intent:
                return self._hash_operations(user_input)
            else:
                return self._generate_response(user_input)
                
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _classify_intent(self, text: str) -> str:
        """Simple keyword-based classification"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["crack", "password", "brute"]):
            return "password"
        elif any(word in text_lower for word in ["scan", "port", "network", "nmap"]):
            return "network"
        elif any(word in text_lower for word in ["vuln", "vulnerability", "security", "ssl"]):
            return "vulnerability"
        elif any(word in text_lower for word in ["hash", "md5", "sha", "decrypt"]):
            return "hash"
        else:
            return "consultation"
    
    def _password_operations(self, query: str) -> str:
        """Password operations"""
        if "crack" in query.lower():
            words = query.split()
            target = words[-1] if len(words) > 1 else "password"
            
            common_passwords = ["password", "123456", "admin", "root", "test", "guest"]
            for i, pwd in enumerate(common_passwords):
                if pwd.lower() == target.lower():
                    return f"Password found: {pwd} (attempt {i+1})"
            return f"Password '{target}' not in common dictionary"
            
        elif "generate" in query.lower():
            import secrets
            import string
            chars = string.ascii_letters + string.digits + "!@#$%^&*"
            password = ''.join(secrets.choice(chars) for _ in range(16))
            return f"Generated secure password: {password}"
            
        return "Password tools: crack [password], generate"
    
    def _network_operations(self, query: str) -> str:
        """Network scanning"""
        words = query.split()
        target = "127.0.0.1"
        
        for word in words:
            if "." in word and len(word.split(".")) == 4:
                target = word
                break
        
        try:
            open_ports = []
            common_ports = [22, 80, 443, 21, 25, 53, 3389, 135, 139, 445]
            
            for port in common_ports:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((target, port))
                if result == 0:
                    open_ports.append(port)
                sock.close()
            
            return f"Port scan of {target}:\nOpen ports: {open_ports if open_ports else 'None detected'}"
            
        except Exception as e:
            return f"Network scan error: {str(e)}"
    
    def _vulnerability_operations(self, query: str) -> str:
        """Vulnerability assessment"""
        words = query.split()
        target = words[-1] if len(words) > 1 else "example.com"
        
        vulnerabilities = []
        
        try:
            if not target.startswith("http"):
                target = f"http://{target}"
            
            response = requests.get(target, timeout=5)
            
            # Security headers check
            security_headers = {
                'X-Frame-Options': 'Clickjacking protection',
                'X-XSS-Protection': 'XSS protection',
                'Strict-Transport-Security': 'HTTPS enforcement'
            }
            
            for header, desc in security_headers.items():
                if header not in response.headers:
                    vulnerabilities.append(f"Missing {header} - {desc}")
            
            if target.startswith("http://"):
                vulnerabilities.append("Site not using HTTPS")
            
            if vulnerabilities:
                return f"Vulnerabilities in {target}:\n" + "\n".join(f"• {v}" for v in vulnerabilities)
            else:
                return f"No obvious vulnerabilities detected in {target}"
                
        except Exception as e:
            return f"Vulnerability scan failed: {str(e)}"
    
    def _hash_operations(self, query: str) -> str:
        """Hash analysis"""
        words = query.split()
        hash_value = ""
        
        for word in words:
            if len(word) in [32, 40, 64]:
                hash_value = word
                break
        
        if not hash_value:
            return "No hash value found in input"
        
        # Identify hash type
        hash_len = len(hash_value)
        if hash_len == 32:
            hash_type = "MD5"
        elif hash_len == 40:
            hash_type = "SHA1"
        elif hash_len == 64:
            hash_type = "SHA256"
        else:
            return "Unknown hash format"
        
        # Try common words
        common_words = ["password", "admin", "123456", "root", "test", "user", "guest"]
        
        for word in common_words:
            if hash_type == "MD5":
                test_hash = hashlib.md5(word.encode()).hexdigest()
            elif hash_type == "SHA1":
                test_hash = hashlib.sha1(word.encode()).hexdigest()
            else:
                test_hash = hashlib.sha256(word.encode()).hexdigest()
            
            if test_hash.lower() == hash_value.lower():
                return f"Hash type: {hash_type}\nPlaintext: {word}"
        
        return f"Hash type: {hash_type}\nNot cracked with common words"
    
    def _generate_response(self, user_input: str) -> str:
        """Generate AI response using HuggingFace model"""
        try:
            # Encode input
            inputs = self.tokenizer.encode(user_input + self.tokenizer.eos_token, return_tensors='pt')
            
            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs, 
                    max_length=inputs.shape[1] + 50,
                    num_return_sequences=1,
                    temperature=0.7,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the generated part
            generated = response[len(user_input):].strip()
            
            if not generated:
                return "I can help with security tasks: scan, crack passwords, check vulnerabilities, analyze hashes"
            
            return generated
            
        except Exception as e:
            return f"AI response error: {str(e)}"

def main():
    print("Loading HuggingFace Security Bot...")
    bot = HuggingFaceSecurityBot()
    print("Bot loaded! Type 'quit' to exit")
    
    while True:
        user_input = input("\nSecurityBot> ")
        
        if user_input.lower() == 'quit':
            break
        
        response = bot.chat(user_input)
        print(f"\n{response}")

if __name__ == "__main__":
    main()