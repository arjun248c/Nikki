import hashlib
import itertools
import string
import socket
import subprocess
import requests
import json
import time
from concurrent.futures import ThreadPoolExecutor

class WhiteHatBot:
    def __init__(self):
        self.tools = {
            "crack": self.password_crack,
            "scan": self.port_scan,
            "enum": self.enumerate,
            "vuln": self.vuln_scan,
            "hash": self.hash_crack,
            "help": self.show_help
        }
    
    def chat(self, command: str) -> str:
        """Main chat interface"""
        cmd = command.lower().split()[0]
        return self.tools.get(cmd, self.show_help)(command)
    
    def password_crack(self, cmd: str) -> str:
        """Password cracking tools"""
        parts = cmd.split()
        if len(parts) < 3:
            return "Usage: crack [method] [target]\nMethods: brute, dict, hash"
        
        method, target = parts[1], parts[2]
        
        if method == "brute":
            return self._brute_force(target)
        elif method == "dict":
            return self._dictionary_attack(target)
        elif method == "hash":
            return self._hash_crack(target)
        
        return "Invalid method. Use: brute, dict, hash"
    
    def _brute_force(self, target: str, max_len: int = 4) -> str:
        """Simple brute force demo (educational only)"""
        chars = string.ascii_lowercase + string.digits
        attempts = 0
        
        for length in range(1, max_len + 1):
            for combo in itertools.product(chars, repeat=length):
                password = ''.join(combo)
                attempts += 1
                
                # Demo: check against target
                if password == target:
                    return f"Password found: {password} (attempts: {attempts})"
                
                if attempts > 1000:  # Limit for demo
                    return f"Stopped after {attempts} attempts. Password not found."
        
        return f"Password not found in {attempts} attempts"
    
    def _dictionary_attack(self, target: str) -> str:
        """Dictionary attack simulation"""
        common_passwords = [
            "password", "123456", "admin", "root", "user",
            "guest", "test", "demo", "qwerty", "abc123"
        ]
        
        for i, pwd in enumerate(common_passwords):
            if pwd == target:
                return f"Password cracked: {pwd} (attempt {i+1})"
        
        return "Password not in common dictionary"
    
    def _hash_crack(self, hash_value: str) -> str:
        """Hash cracking (MD5/SHA1)"""
        common_words = ["password", "admin", "123456", "root", "test"]
        
        for word in common_words:
            md5_hash = hashlib.md5(word.encode()).hexdigest()
            sha1_hash = hashlib.sha1(word.encode()).hexdigest()
            
            if hash_value.lower() in [md5_hash, sha1_hash]:
                return f"Hash cracked: {word}"
        
        return "Hash not cracked with common words"
    
    def port_scan(self, cmd: str) -> str:
        """Network port scanning"""
        parts = cmd.split()
        target = parts[1] if len(parts) > 1 else "127.0.0.1"
        
        open_ports = []
        common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3389]
        
        def scan_port(port):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((target, port))
                sock.close()
                return port if result == 0 else None
            except:
                return None
        
        with ThreadPoolExecutor(max_workers=50) as executor:
            results = executor.map(scan_port, common_ports)
            open_ports = [port for port in results if port]
        
        return f"Target: {target}\nOpen ports: {open_ports if open_ports else 'None detected'}"
    
    def enumerate(self, cmd: str) -> str:
        """Service enumeration"""
        parts = cmd.split()
        if len(parts) < 3:
            return "Usage: enum [service] [target]\nServices: http, ssh, ftp"
        
        service, target = parts[1], parts[2]
        
        if service == "http":
            return self._http_enum(target)
        elif service == "ssh":
            return self._ssh_enum(target)
        elif service == "ftp":
            return self._ftp_enum(target)
        
        return "Service not supported"
    
    def _http_enum(self, target: str) -> str:
        """HTTP service enumeration"""
        try:
            url = f"http://{target}" if not target.startswith("http") else target
            response = requests.get(url, timeout=5)
            
            info = []
            info.append(f"Status: {response.status_code}")
            info.append(f"Server: {response.headers.get('Server', 'Unknown')}")
            
            # Check for common directories
            dirs = ["/admin", "/login", "/api", "/backup"]
            found_dirs = []
            
            for dir_path in dirs:
                try:
                    r = requests.get(url + dir_path, timeout=2)
                    if r.status_code == 200:
                        found_dirs.append(dir_path)
                except:
                    pass
            
            if found_dirs:
                info.append(f"Found directories: {found_dirs}")
            
            return "\n".join(info)
            
        except Exception as e:
            return f"HTTP enumeration failed: {str(e)}"
    
    def _ssh_enum(self, target: str) -> str:
        """SSH enumeration"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((target, 22))
            
            if result == 0:
                sock.send(b"SSH-2.0-Test\r\n")
                banner = sock.recv(1024).decode().strip()
                sock.close()
                return f"SSH Banner: {banner}"
            else:
                return "SSH port closed"
                
        except Exception as e:
            return f"SSH enumeration failed: {str(e)}"
    
    def _ftp_enum(self, target: str) -> str:
        """FTP enumeration"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((target, 21))
            
            if result == 0:
                banner = sock.recv(1024).decode().strip()
                sock.close()
                return f"FTP Banner: {banner}"
            else:
                return "FTP port closed"
                
        except Exception as e:
            return f"FTP enumeration failed: {str(e)}"
    
    def vuln_scan(self, cmd: str) -> str:
        """Vulnerability scanning"""
        parts = cmd.split()
        target = parts[1] if len(parts) > 1 else "127.0.0.1"
        
        vulns = []
        
        # Check for common vulnerabilities
        try:
            # HTTP security headers
            response = requests.get(f"http://{target}", timeout=5)
            security_headers = [
                'X-Frame-Options', 'X-XSS-Protection', 
                'X-Content-Type-Options', 'Strict-Transport-Security'
            ]
            
            missing_headers = [h for h in security_headers if h not in response.headers]
            if missing_headers:
                vulns.append(f"Missing security headers: {missing_headers}")
            
        except:
            pass
        
        # Check for default credentials
        common_creds = [
            ("admin", "admin"), ("root", "root"), 
            ("admin", "password"), ("user", "user")
        ]
        
        vulns.append("Check default credentials manually")
        
        return f"Vulnerability scan for {target}:\n" + "\n".join(vulns) if vulns else "No vulnerabilities detected"
    
    def hash_crack(self, cmd: str) -> str:
        """Hash identification and cracking"""
        parts = cmd.split()
        if len(parts) < 2:
            return "Usage: hash [hash_value]"
        
        hash_value = parts[1]
        hash_len = len(hash_value)
        
        # Identify hash type
        if hash_len == 32:
            hash_type = "MD5"
        elif hash_len == 40:
            hash_type = "SHA1"
        elif hash_len == 64:
            hash_type = "SHA256"
        else:
            hash_type = "Unknown"
        
        result = f"Hash type: {hash_type}\n"
        result += self._hash_crack(hash_value)
        
        return result
    
    def show_help(self, cmd: str = "") -> str:
        """Show available commands"""
        return """
White Hat Hacker Bot - Ethical Security Testing

Commands:
• crack [method] [target] - Password cracking
  Methods: brute, dict, hash
  
• scan [target] - Port scanning
  Example: scan 192.168.1.1
  
• enum [service] [target] - Service enumeration
  Services: http, ssh, ftp
  
• vuln [target] - Vulnerability scanning
  
• hash [hash_value] - Hash cracking
  
• help - Show this help

Examples:
- crack brute test
- scan localhost  
- enum http example.com
- vuln 192.168.1.1
- hash 5d41402abc4b2a76b9719d911017c592

WARNING: For educational and authorized testing only!
        """

def main():
    print("White Hat Hacker Bot - Ethical Security Testing")
    print("Type 'help' for commands or 'quit' to exit")
    print("WARNING: Only use on systems you own or have permission to test!")
    
    bot = WhiteHatBot()
    
    while True:
        try:
            user_input = input("\nWhiteHat> ")
            
            if user_input.lower() in ['quit', 'exit']:
                print("Stay ethical! Goodbye!")
                break
                
            if not user_input.strip():
                continue
                
            response = bot.chat(user_input)
            print(f"\n{response}")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()