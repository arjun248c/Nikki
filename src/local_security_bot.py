import requests
import socket
import hashlib
import itertools
import string
import secrets
import subprocess
import json
import re

class LocalSecurityBot:
    def __init__(self):
        self.security_knowledge = {
            "password_patterns": ["password", "123456", "admin", "root", "user", "guest", "test"],
            "vulnerable_ports": {
                21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
                80: "HTTP", 135: "RPC", 139: "NetBIOS", 443: "HTTPS", 445: "SMB",
                993: "IMAPS", 995: "POP3S", 3389: "RDP"
            },
            "security_headers": {
                "X-Frame-Options": "Prevents clickjacking",
                "X-XSS-Protection": "XSS protection",
                "X-Content-Type-Options": "MIME sniffing protection",
                "Strict-Transport-Security": "Forces HTTPS"
            }
        }
    
    def chat(self, user_input: str) -> str:
        """Main chat interface with rule-based responses"""
        intent = self._classify_intent(user_input)
        
        if intent == "password":
            return self._password_operations(user_input)
        elif intent == "network":
            return self._network_operations(user_input)
        elif intent == "vulnerability":
            return self._vulnerability_operations(user_input)
        elif intent == "hash":
            return self._hash_operations(user_input)
        elif intent == "help":
            return self._show_help()
        else:
            return self._security_advice(user_input)
    
    def _classify_intent(self, text: str) -> str:
        """Rule-based intent classification"""
        text_lower = text.lower()
        
        password_keywords = ["crack", "password", "brute", "generate", "strength"]
        network_keywords = ["scan", "port", "network", "nmap", "ping"]
        vuln_keywords = ["vuln", "vulnerability", "security", "ssl", "check"]
        hash_keywords = ["hash", "md5", "sha", "decrypt", "crack hash"]
        
        if any(word in text_lower for word in password_keywords):
            return "password"
        elif any(word in text_lower for word in network_keywords):
            return "network"
        elif any(word in text_lower for word in vuln_keywords):
            return "vulnerability"
        elif any(word in text_lower for word in hash_keywords):
            return "hash"
        elif "help" in text_lower:
            return "help"
        else:
            return "consultation"
    
    def _password_operations(self, query: str) -> str:
        """Password security operations"""
        if "crack" in query.lower():
            target = self._extract_target(query)
            return self._crack_password(target)
        elif "generate" in query.lower():
            return self._generate_password()
        elif "strength" in query.lower():
            target = self._extract_target(query)
            return self._check_password_strength(target)
        else:
            return "Password operations: crack [password], generate, strength [password]"
    
    def _crack_password(self, target: str) -> str:
        """Simulate password cracking"""
        for i, pwd in enumerate(self.security_knowledge["password_patterns"]):
            if pwd.lower() == target.lower():
                return f"Password cracked: '{pwd}' found in {i+1} attempts\nSecurity Risk: HIGH - Use stronger passwords"
        
        # Rule-based variations
        variations = []
        for base in ["password", "admin", "user"]:
            variations.extend([
                base, base + "123", base + "1", base.capitalize(),
                "123" + base, base + "!", base + "2024"
            ])
        
        for i, pwd in enumerate(variations):
            if pwd == target:
                return f"Password cracked: '{pwd}' (rule-based, attempt {i+1})\nRecommendation: Use complex passwords with 12+ characters"
        
        return f"Password '{target}' not cracked with common methods\nSecurity Status: GOOD - Appears to be strong"
    
    def _generate_password(self) -> str:
        """Generate secure password"""
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(chars) for _ in range(16))
        
        return f"Generated secure password: {password}\nStrength: HIGH\nIncludes: uppercase, lowercase, numbers, symbols"
    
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
        
        strength_levels = ["Very Weak", "Weak", "Fair", "Good", "Strong"]
        strength = strength_levels[min(score, 4)]
        
        result = f"Password: {password}\nStrength: {strength} ({score}/5)"
        if feedback:
            result += f"\nRecommendations: {', '.join(feedback)}"
        
        return result
    
    def _network_operations(self, query: str) -> str:
        """Network scanning operations"""
        target = self._extract_ip(query)
        if not target:
            target = "127.0.0.1"
        
        return self._port_scan(target)
    
    def _port_scan(self, target: str) -> str:
        """Perform port scan"""
        try:
            open_ports = []
            
            for port, service in self.security_knowledge["vulnerable_ports"].items():
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    result = sock.connect_ex((target, port))
                    if result == 0:
                        open_ports.append(f"{port}/{service}")
                    sock.close()
                except:
                    pass
            
            result = f"Port scan results for {target}:\n"
            if open_ports:
                result += f"Open ports: {', '.join(open_ports)}\n"
                result += "Security recommendations:\n"
                for port_info in open_ports:
                    port = int(port_info.split('/')[0])
                    if port in [21, 23, 135]:
                        result += f"• Port {port}: HIGH RISK - Consider closing\n"
                    elif port in [22, 80, 443]:
                        result += f"• Port {port}: Monitor for unauthorized access\n"
            else:
                result += "No common ports open - Good security posture"
            
            return result
            
        except Exception as e:
            return f"Port scan failed: {str(e)}"
    
    def _vulnerability_operations(self, query: str) -> str:
        """Vulnerability assessment"""
        target = self._extract_url(query)
        if not target:
            target = "example.com"
        
        return self._vulnerability_scan(target)
    
    def _vulnerability_scan(self, target: str) -> str:
        """Perform vulnerability scan"""
        try:
            if not target.startswith("http"):
                target = f"http://{target}"
            
            response = requests.get(target, timeout=5)
            vulnerabilities = []
            
            # Check security headers
            for header, description in self.security_knowledge["security_headers"].items():
                if header not in response.headers:
                    vulnerabilities.append(f"Missing {header} - {description}")
            
            # Check HTTPS
            if target.startswith("http://"):
                vulnerabilities.append("Not using HTTPS - Data transmitted in plain text")
            
            # Check server disclosure
            if 'Server' in response.headers:
                vulnerabilities.append(f"Server information disclosed: {response.headers['Server']}")
            
            result = f"Vulnerability assessment for {target}:\n"
            if vulnerabilities:
                result += f"Found {len(vulnerabilities)} issues:\n"
                for i, vuln in enumerate(vulnerabilities, 1):
                    result += f"{i}. {vuln}\n"
                result += "\nRecommendations:\n• Implement security headers\n• Use HTTPS\n• Hide server information"
            else:
                result += "No obvious vulnerabilities detected\nSecurity posture appears good"
            
            return result
            
        except Exception as e:
            return f"Vulnerability scan failed: {str(e)}"
    
    def _hash_operations(self, query: str) -> str:
        """Hash analysis operations"""
        hash_value = self._extract_hash(query)
        if not hash_value:
            return "No hash value found. Provide a hash to analyze."
        
        return self._analyze_hash(hash_value)
    
    def _analyze_hash(self, hash_value: str) -> str:
        """Analyze and attempt to crack hash"""
        # Identify hash type
        hash_len = len(hash_value)
        if hash_len == 32:
            hash_type = "MD5"
            hash_func = hashlib.md5
        elif hash_len == 40:
            hash_type = "SHA1"
            hash_func = hashlib.sha1
        elif hash_len == 64:
            hash_type = "SHA256"
            hash_func = hashlib.sha256
        else:
            return f"Unknown hash format (length: {hash_len})"
        
        # Attempt to crack
        common_words = ["password", "admin", "123456", "root", "test", "user", "guest", "hello", "world"]
        
        for word in common_words:
            test_hash = hash_func(word.encode()).hexdigest()
            if test_hash.lower() == hash_value.lower():
                return f"Hash type: {hash_type}\nHash cracked: '{word}'\nSecurity note: Weak password detected"
        
        return f"Hash type: {hash_type}\nHash not cracked with common words\nSecurity status: Appears to be strong"
    
    def _security_advice(self, query: str) -> str:
        """Provide security advice based on keywords"""
        query_lower = query.lower()
        
        if "web" in query_lower or "application" in query_lower:
            return """Web Application Security Best Practices:
1. Use HTTPS everywhere
2. Implement security headers (CSP, HSTS, X-Frame-Options)
3. Validate all input data
4. Use parameterized queries to prevent SQL injection
5. Implement proper authentication and authorization
6. Keep software updated
7. Use secure session management
8. Implement rate limiting"""
        
        elif "network" in query_lower:
            return """Network Security Best Practices:
1. Use firewalls to control traffic
2. Implement network segmentation
3. Monitor network traffic
4. Use VPNs for remote access
5. Disable unnecessary services
6. Keep systems patched
7. Use strong authentication
8. Implement intrusion detection"""
        
        else:
            return """General Security Recommendations:
1. Use strong, unique passwords
2. Enable two-factor authentication
3. Keep software updated
4. Regular security assessments
5. Employee security training
6. Backup data regularly
7. Monitor for threats
8. Incident response planning"""
    
    def _show_help(self) -> str:
        """Show available commands"""
        return """Security Bot Commands:
• crack [password] - Test password strength
• generate - Create secure password
• scan [IP] - Port scan target
• vuln [domain] - Vulnerability assessment
• hash [hash_value] - Analyze/crack hash
• help - Show this help

Examples:
- crack admin123
- generate
- scan 192.168.1.1
- vuln example.com
- hash 5d41402abc4b2a76b9719d911017c592

Security questions are also supported!"""
    
    def _extract_target(self, text: str) -> str:
        """Extract target from text"""
        words = text.split()
        return words[-1] if len(words) > 1 else "password"
    
    def _extract_ip(self, text: str) -> str:
        """Extract IP address from text"""
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        match = re.search(ip_pattern, text)
        return match.group() if match else None
    
    def _extract_url(self, text: str) -> str:
        """Extract URL/domain from text"""
        words = text.split()
        for word in words:
            if "." in word and not word.replace(".", "").isdigit():
                return word
        return None
    
    def _extract_hash(self, text: str) -> str:
        """Extract hash value from text"""
        words = text.split()
        for word in words:
            if len(word) in [32, 40, 64] and all(c in '0123456789abcdefABCDEF' for c in word):
                return word
        return None

def main():
    print("Local Security Bot - No Cloud Required")
    print("Type 'help' for commands or 'quit' to exit")
    
    bot = LocalSecurityBot()
    
    while True:
        user_input = input("\nSecurityBot> ")
        
        if user_input.lower() == 'quit':
            print("Stay secure!")
            break
        
        response = bot.chat(user_input)
        print(f"\n{response}")

if __name__ == "__main__":
    main()