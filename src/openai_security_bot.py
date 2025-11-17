import openai
import requests
import socket
import hashlib
import itertools
import string
import nmap
import json
import time

class OpenAISecurityBot:
    def __init__(self, api_key: str):
        openai.api_key = api_key
        self.nm = nmap.PortScanner()
        
    def chat(self, user_input: str) -> str:
        """Main chat interface using OpenAI"""
        try:
            # Classify intent using GPT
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
                return self._security_consultation(user_input)
                
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _classify_intent(self, text: str) -> str:
        """Use OpenAI to classify security intent"""
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "system",
                "content": "You are a cybersecurity expert. Classify this request into: password, network, scan, vulnerability, hash, consultation"
            }, {
                "role": "user", 
                "content": text
            }],
            max_tokens=50
        )
        return response.choices[0].message.content.lower()
    
    def _password_operations(self, query: str) -> str:
        """Password security operations"""
        if "crack" in query.lower():
            # Extract target
            words = query.split()
            target = words[-1] if len(words) > 1 else "password"
            
            # Dictionary attack
            common_passwords = ["password", "123456", "admin", "root", "test"]
            for i, pwd in enumerate(common_passwords):
                if pwd.lower() == target.lower():
                    return f"Password cracked: {pwd} (attempt {i+1})"
            return f"Password '{target}' not found in dictionary"
            
        elif "generate" in query.lower():
            import secrets
            chars = string.ascii_letters + string.digits + "!@#$%^&*"
            password = ''.join(secrets.choice(chars) for _ in range(16))
            return f"Generated password: {password}"
            
        return "Password operations: crack [password], generate"
    
    def _network_operations(self, query: str) -> str:
        """Network scanning operations"""
        # Extract target
        words = query.split()
        target = "127.0.0.1"
        for word in words:
            if "." in word:
                target = word
                break
        
        try:
            # Port scan
            open_ports = []
            common_ports = [22, 80, 443, 21, 25, 53, 3389]
            
            for port in common_ports:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((target, port))
                if result == 0:
                    open_ports.append(port)
                sock.close()
            
            return f"Scan of {target}: Open ports {open_ports if open_ports else 'None'}"
            
        except Exception as e:
            return f"Scan failed: {str(e)}"
    
    def _vulnerability_operations(self, query: str) -> str:
        """Vulnerability assessment"""
        # Extract target
        words = query.split()
        target = words[-1] if len(words) > 1 else "example.com"
        
        vulnerabilities = []
        
        try:
            if not target.startswith("http"):
                target = f"http://{target}"
            
            response = requests.get(target, timeout=5)
            
            # Check security headers
            security_headers = ['X-Frame-Options', 'X-XSS-Protection', 'Strict-Transport-Security']
            missing = [h for h in security_headers if h not in response.headers]
            
            if missing:
                vulnerabilities.append(f"Missing headers: {missing}")
            
            if target.startswith("http://"):
                vulnerabilities.append("Not using HTTPS")
                
            if vulnerabilities:
                return f"Vulnerabilities in {target}:\n" + "\n".join(vulnerabilities)
            else:
                return f"No obvious vulnerabilities in {target}"
                
        except Exception as e:
            return f"Vulnerability scan failed: {str(e)}"
    
    def _hash_operations(self, query: str) -> str:
        """Hash analysis"""
        words = query.split()
        hash_value = words[-1] if len(words) > 1 else ""
        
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
        
        # Try to crack
        common_words = ["password", "admin", "123456", "root", "test"]
        for word in common_words:
            if hash_type == "MD5":
                test_hash = hashlib.md5(word.encode()).hexdigest()
            elif hash_type == "SHA1":
                test_hash = hashlib.sha1(word.encode()).hexdigest()
            else:
                test_hash = hashlib.sha256(word.encode()).hexdigest()
            
            if test_hash.lower() == hash_value.lower():
                return f"Hash type: {hash_type}\nCracked: {word}"
        
        return f"Hash type: {hash_type}\nNot cracked with common words"
    
    def _security_consultation(self, query: str) -> str:
        """AI-powered security advice"""
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "system",
                "content": "You are an expert white hat hacker and cybersecurity consultant. Provide practical, ethical security advice."
            }, {
                "role": "user",
                "content": query
            }],
            max_tokens=300
        )
        return response.choices[0].message.content

def main():
    api_key = input("Enter OpenAI API key: ")
    bot = OpenAISecurityBot(api_key)
    
    print("OpenAI Security Bot - White Hat Testing")
    print("Type 'quit' to exit")
    
    while True:
        user_input = input("\nSecurityBot> ")
        
        if user_input.lower() == 'quit':
            break
        
        response = bot.chat(user_input)
        print(f"\n{response}")

if __name__ == "__main__":
    main()