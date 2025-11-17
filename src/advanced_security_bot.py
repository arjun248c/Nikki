from google.cloud import aiplatform
from google.cloud import bigquery
from google.cloud import storage
from google.cloud import logging
from google.cloud import monitoring_v3
from google.cloud import secretmanager
from google.cloud import kms
import vertexai
from vertexai.language_models import ChatModel
import nmap
import requests
import socket
import ssl
import hashlib
import itertools
import string
import secrets
import subprocess
import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor
import dns.resolver

class AdvancedSecurityBot:
    def __init__(self, project_id: str, region: str = "us-central1"):
        self.project_id = project_id
        self.region = region
        
        # Initialize GCP services
        vertexai.init(project=project_id, location=region)
        
        # Try to use custom trained model, fallback to base model
        try:
            from vertexai.language_models import TextGenerationModel
            self.chat_model = TextGenerationModel.from_pretrained("security-bot-tuned")
            print("Using custom-trained security model")
        except:
            self.chat_model = ChatModel.from_pretrained("chat-bison")
            print("Using base chat-bison model")
        self.bq_client = bigquery.Client(project=project_id)
        self.storage_client = storage.Client(project=project_id)
        self.logger = logging.Client(project=project_id).logger("security-bot")
        self.monitoring_client = monitoring_v3.MetricServiceClient()
        self.secret_client = secretmanager.SecretManagerServiceClient()
        self.kms_client = kms.KeyManagementServiceClient()
        
        # Security tools
        self.nm = nmap.PortScanner()
        
    def chat(self, user_input: str) -> str:
        """Main AI-powered chat interface"""
        try:
            # Log user interaction
            self.logger.log_struct({
                "action": "user_input",
                "input": user_input,
                "timestamp": time.time()
            })
            
            # Use AI to classify intent
            intent = self._classify_intent(user_input)
            
            # Route to appropriate tool
            if "password" in intent:
                return self._password_operations(user_input)
            elif "network" in intent or "scan" in intent:
                return self._network_operations(user_input)
            elif "vulnerability" in intent:
                return self._vulnerability_operations(user_input)
            elif "hash" in intent:
                return self._hash_operations(user_input)
            elif "exploit" in intent:
                return self._exploit_operations(user_input)
            elif "reconnaissance" in intent:
                return self._reconnaissance_operations(user_input)
            else:
                return self._ai_security_consultation(user_input)
                
        except Exception as e:
            self.logger.log_struct({"error": str(e), "input": user_input})
            return f"Error: {str(e)}"
    
    def _classify_intent(self, text: str) -> str:
        """AI-powered intent classification"""
        prompt = f"""
        Classify this cybersecurity request into categories:
        "{text}"
        
        Categories: password, network, scan, vulnerability, hash, exploit, reconnaissance, consultation
        Return the most relevant category.
        """
        
        response = self.chat_model.start_chat().send_message(prompt)
        return response.text.lower().strip()
    
    def _password_operations(self, query: str) -> str:
        """Advanced password security operations"""
        if "crack" in query.lower():
            return self._advanced_password_crack(query)
        elif "generate" in query.lower():
            return self._generate_secure_password(query)
        elif "audit" in query.lower():
            return self._password_audit(query)
        elif "policy" in query.lower():
            return self._password_policy_check(query)
        
        return "Password operations: crack, generate, audit, policy"
    
    def _advanced_password_crack(self, query: str) -> str:
        """Advanced password cracking with multiple methods"""
        # Extract target using AI
        extract_prompt = f"Extract the password or hash to crack from: '{query}'. Return only the target."
        target = self.chat_model.start_chat().send_message(extract_prompt).text.strip()
        
        results = []
        start_time = time.time()
        
        # Dictionary attack
        dict_result = self._dictionary_attack(target)
        if "found" in dict_result.lower():
            results.append(f"Dictionary: {dict_result}")
        
        # Brute force (limited)
        brute_result = self._smart_brute_force(target)
        if "found" in brute_result.lower():
            results.append(f"Brute Force: {brute_result}")
        
        # Rule-based attack
        rule_result = self._rule_based_attack(target)
        if "found" in rule_result.lower():
            results.append(f"Rule-based: {rule_result}")
        
        # Log results to BigQuery
        self._log_to_bigquery("password_crack", target, {
            "methods_used": ["dictionary", "brute_force", "rule_based"],
            "success": len(results) > 0,
            "time_taken": time.time() - start_time,
            "results": results
        })
        
        if results:
            return f"Password cracking results:\n" + "\n".join(results)
        else:
            return f"Password '{target}' not cracked with available methods"
    
    def _dictionary_attack(self, target: str) -> str:
        """Dictionary-based password attack"""
        # Load common passwords from Cloud Storage
        try:
            bucket = self.storage_client.bucket(f"{self.project_id}-security-tools")
            blob = bucket.blob("wordlists/common_passwords.txt")
            
            if blob.exists():
                passwords = blob.download_as_text().split('\n')
            else:
                # Fallback to built-in list
                passwords = [
                    "password", "123456", "password123", "admin", "root",
                    "user", "guest", "test", "demo", "qwerty", "abc123",
                    "letmein", "welcome", "monkey", "dragon", "master"
                ]
        except:
            passwords = ["password", "123456", "admin", "root", "test"]
        
        for i, pwd in enumerate(passwords):
            if pwd.lower() == target.lower():
                return f"Password found: {pwd} (attempt {i+1})"
        
        return "Not found in dictionary"
    
    def _smart_brute_force(self, target: str, max_length: int = 6) -> str:
        """Intelligent brute force with patterns"""
        # Common patterns
        patterns = [
            string.ascii_lowercase,
            string.digits,
            string.ascii_lowercase + string.digits,
            string.ascii_letters + string.digits
        ]
        
        attempts = 0
        for pattern in patterns:
            for length in range(1, min(len(target) + 1, max_length + 1)):
                for combo in itertools.product(pattern, repeat=length):
                    password = ''.join(combo)
                    attempts += 1
                    
                    if password == target:
                        return f"Password found: {password} (attempts: {attempts})"
                    
                    if attempts > 10000:  # Limit for performance
                        return f"Stopped after {attempts} attempts"
        
        return f"Not found in {attempts} attempts"
    
    def _rule_based_attack(self, target: str) -> str:
        """Rule-based password variations"""
        base_words = ["password", "admin", "user", "test", "company"]
        variations = []
        
        for word in base_words:
            # Common variations
            variations.extend([
                word,
                word.capitalize(),
                word.upper(),
                word + "123",
                word + "1",
                word + "!",
                "123" + word,
                word + "2023",
                word + "2024"
            ])
        
        for i, pwd in enumerate(variations):
            if pwd == target:
                return f"Password found: {pwd} (rule-based, attempt {i+1})"
        
        return "Not found with rule-based attack"
    
    def _network_operations(self, query: str) -> str:
        """Advanced network security operations"""
        if "scan" in query.lower():
            return self._advanced_port_scan(query)
        elif "enumerate" in query.lower():
            return self._service_enumeration(query)
        elif "discover" in query.lower():
            return self._network_discovery(query)
        elif "map" in query.lower():
            return self._network_mapping(query)
        
        return "Network operations: scan, enumerate, discover, map"
    
    def _advanced_port_scan(self, query: str) -> str:
        """Advanced port scanning with nmap"""
        # Extract target
        extract_prompt = f"Extract IP address or domain from: '{query}'. Return only the target."
        target = self.chat_model.start_chat().send_message(extract_prompt).text.strip()
        
        try:
            # Comprehensive scan
            self.nm.scan(target, '1-1000', '-sS -sV -O -A')
            
            results = {
                "target": target,
                "hosts": {},
                "services": []
            }
            
            for host in self.nm.all_hosts():
                host_info = {
                    "state": self.nm[host].state(),
                    "protocols": {}
                }
                
                for proto in self.nm[host].all_protocols():
                    ports = self.nm[host][proto].keys()
                    host_info["protocols"][proto] = {}
                    
                    for port in ports:
                        port_info = self.nm[host][proto][port]
                        host_info["protocols"][proto][port] = {
                            "state": port_info["state"],
                            "name": port_info.get("name", ""),
                            "product": port_info.get("product", ""),
                            "version": port_info.get("version", "")
                        }
                        
                        if port_info["state"] == "open":
                            results["services"].append({
                                "host": host,
                                "port": port,
                                "protocol": proto,
                                "service": port_info.get("name", "unknown"),
                                "version": port_info.get("version", "")
                            })
                
                results["hosts"][host] = host_info
            
            # Log to BigQuery
            self._log_to_bigquery("port_scan", target, results)
            
            # Format response
            response = f"Advanced scan of {target}:\n"
            response += f"Hosts discovered: {len(results['hosts'])}\n"
            response += f"Open services: {len(results['services'])}\n\n"
            
            for service in results["services"]:
                response += f"• {service['host']}:{service['port']}/{service['protocol']} - {service['service']} {service['version']}\n"
            
            return response
            
        except Exception as e:
            return f"Scan failed: {str(e)}"
    
    def _vulnerability_operations(self, query: str) -> str:
        """Advanced vulnerability assessment"""
        extract_prompt = f"Extract target from: '{query}'. Return only the target."
        target = self.chat_model.start_chat().send_message(extract_prompt).text.strip()
        
        vulnerabilities = []
        
        # Web application vulnerabilities
        web_vulns = self._check_web_vulnerabilities(target)
        vulnerabilities.extend(web_vulns)
        
        # SSL/TLS vulnerabilities
        ssl_vulns = self._check_ssl_vulnerabilities(target)
        vulnerabilities.extend(ssl_vulns)
        
        # DNS vulnerabilities
        dns_vulns = self._check_dns_vulnerabilities(target)
        vulnerabilities.extend(dns_vulns)
        
        # Network vulnerabilities
        network_vulns = self._check_network_vulnerabilities(target)
        vulnerabilities.extend(network_vulns)
        
        # Log results
        self._log_to_bigquery("vulnerability_scan", target, {
            "vulnerabilities": vulnerabilities,
            "total_found": len(vulnerabilities)
        })
        
        if vulnerabilities:
            response = f"Vulnerability assessment for {target}:\n\n"
            for i, vuln in enumerate(vulnerabilities, 1):
                response += f"{i}. {vuln['type']}: {vuln['description']}\n"
                response += f"   Severity: {vuln['severity']}\n"
                response += f"   Recommendation: {vuln['recommendation']}\n\n"
            return response
        else:
            return f"No vulnerabilities detected for {target}"
    
    def _check_web_vulnerabilities(self, target: str) -> list:
        """Check for web application vulnerabilities"""
        vulns = []
        
        try:
            if not target.startswith("http"):
                target = f"http://{target}"
            
            response = requests.get(target, timeout=10)
            
            # Security headers check
            security_headers = {
                'X-Frame-Options': 'Clickjacking protection',
                'X-XSS-Protection': 'XSS protection',
                'X-Content-Type-Options': 'MIME type sniffing protection',
                'Strict-Transport-Security': 'HTTPS enforcement',
                'Content-Security-Policy': 'Content injection protection'
            }
            
            for header, description in security_headers.items():
                if header not in response.headers:
                    vulns.append({
                        "type": "Missing Security Header",
                        "description": f"Missing {header} header - {description}",
                        "severity": "Medium",
                        "recommendation": f"Add {header} header to responses"
                    })
            
            # Check for information disclosure
            if 'Server' in response.headers:
                vulns.append({
                    "type": "Information Disclosure",
                    "description": f"Server header reveals: {response.headers['Server']}",
                    "severity": "Low",
                    "recommendation": "Remove or obfuscate server header"
                })
            
            # Check for HTTP instead of HTTPS
            if target.startswith("http://"):
                vulns.append({
                    "type": "Insecure Protocol",
                    "description": "Site accessible over HTTP instead of HTTPS",
                    "severity": "High",
                    "recommendation": "Implement HTTPS and redirect HTTP traffic"
                })
                
        except Exception as e:
            vulns.append({
                "type": "Connection Error",
                "description": f"Could not connect to target: {str(e)}",
                "severity": "Info",
                "recommendation": "Verify target is accessible"
            })
        
        return vulns
    
    def _check_ssl_vulnerabilities(self, target: str) -> list:
        """Check SSL/TLS configuration"""
        vulns = []
        
        try:
            # Remove protocol if present
            if "://" in target:
                target = target.split("://")[1]
            
            context = ssl.create_default_context()
            with socket.create_connection((target, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=target) as ssock:
                    cert = ssock.getpeercert()
                    cipher = ssock.cipher()
                    
                    # Check certificate expiry
                    import datetime
                    expiry = datetime.datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                    days_until_expiry = (expiry - datetime.datetime.now()).days
                    
                    if days_until_expiry < 30:
                        vulns.append({
                            "type": "SSL Certificate",
                            "description": f"Certificate expires in {days_until_expiry} days",
                            "severity": "High" if days_until_expiry < 7 else "Medium",
                            "recommendation": "Renew SSL certificate"
                        })
                    
                    # Check cipher strength
                    if cipher and cipher[1] < 256:
                        vulns.append({
                            "type": "Weak Cipher",
                            "description": f"Using {cipher[1]}-bit encryption",
                            "severity": "Medium",
                            "recommendation": "Use stronger encryption (256-bit or higher)"
                        })
                        
        except Exception as e:
            if "timed out" not in str(e).lower():
                vulns.append({
                    "type": "SSL Check Failed",
                    "description": f"Could not verify SSL: {str(e)}",
                    "severity": "Info",
                    "recommendation": "Verify SSL configuration manually"
                })
        
        return vulns
    
    def _check_dns_vulnerabilities(self, target: str) -> list:
        """Check DNS configuration"""
        vulns = []
        
        try:
            # DNS resolution check
            result = dns.resolver.resolve(target, 'A')
            
            # Check for DNS over HTTPS/TLS support
            try:
                dns.resolver.resolve(target, 'HTTPS')
            except:
                vulns.append({
                    "type": "DNS Security",
                    "description": "No DNS over HTTPS (DoH) support detected",
                    "severity": "Low",
                    "recommendation": "Consider implementing DNS over HTTPS"
                })
            
            # Check for SPF record (email security)
            try:
                spf_result = dns.resolver.resolve(target, 'TXT')
                has_spf = any('spf' in str(record).lower() for record in spf_result)
                if not has_spf:
                    vulns.append({
                        "type": "Email Security",
                        "description": "No SPF record found",
                        "severity": "Medium",
                        "recommendation": "Add SPF record to prevent email spoofing"
                    })
            except:
                pass
                
        except Exception as e:
            vulns.append({
                "type": "DNS Resolution",
                "description": f"DNS resolution failed: {str(e)}",
                "severity": "High",
                "recommendation": "Check DNS configuration"
            })
        
        return vulns
    
    def _check_network_vulnerabilities(self, target: str) -> list:
        """Check network-level vulnerabilities"""
        vulns = []
        
        # Check for common vulnerable ports
        vulnerable_ports = {
            21: "FTP - Often misconfigured",
            23: "Telnet - Unencrypted protocol",
            135: "RPC - Windows vulnerability",
            139: "NetBIOS - Information disclosure",
            445: "SMB - Ransomware vector",
            1433: "SQL Server - Database exposure",
            3389: "RDP - Brute force target"
        }
        
        for port, description in vulnerable_ports.items():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((target, port))
                sock.close()
                
                if result == 0:
                    vulns.append({
                        "type": "Exposed Service",
                        "description": f"Port {port} open - {description}",
                        "severity": "High" if port in [21, 23, 135, 445] else "Medium",
                        "recommendation": f"Secure or close port {port}"
                    })
            except:
                pass
        
        return vulns
    
    def _log_to_bigquery(self, scan_type: str, target: str, results: dict):
        """Log scan results to BigQuery"""
        try:
            table_id = f"{self.project_id}.security_analytics.scan_results"
            
            rows_to_insert = [{
                "timestamp": time.time(),
                "target": target,
                "scan_type": scan_type,
                "results": json.dumps(results)
            }]
            
            errors = self.bq_client.insert_rows_json(table_id, rows_to_insert)
            if not errors:
                self.logger.log_struct({
                    "action": "bigquery_insert",
                    "scan_type": scan_type,
                    "target": target,
                    "success": True
                })
        except Exception as e:
            self.logger.log_struct({
                "action": "bigquery_insert_failed",
                "error": str(e)
            })
    
    def _ai_security_consultation(self, query: str) -> str:
        """AI-powered security consultation"""
        consultation_prompt = f"""
        You are an expert cybersecurity consultant. Provide detailed, actionable advice for:
        "{query}"
        
        Include:
        - Risk assessment
        - Specific recommendations
        - Implementation steps
        - Best practices
        
        Keep response under 300 words but be comprehensive.
        """
        
        response = self.chat_model.start_chat().send_message(consultation_prompt)
        
        # Log consultation
        self.logger.log_struct({
            "action": "ai_consultation",
            "query": query,
            "response_length": len(response.text)
        })
        
        return response.text

def main():
    print("Advanced White Hat Security Bot")
    print("Powered by Google Cloud AI/ML")
    print("=" * 50)
    
    project_id = input("Enter GCP Project ID: ")
    
    try:
        bot = AdvancedSecurityBot(project_id)
        print(f"Connected to GCP project: {project_id}")
        print("AI models loaded")
        print("Security tools initialized")
        print("\nType 'help' for commands or 'quit' to exit")
        print("WARNING: Only use on authorized systems!")
        
        while True:
            user_input = input("\nSecurityBot> ")
            
            if user_input.lower() in ['quit', 'exit']:
                print("Stay ethical! Goodbye!")
                break
            
            if user_input.lower() == 'help':
                print("""
Available Operations:
• Password: crack [target], generate, audit, policy
• Network: scan [target], enumerate [service] [target], discover [network]
• Vulnerability: vuln [target] - comprehensive assessment
• Hash: hash [value] - identify and crack hashes
• Reconnaissance: recon [target] - information gathering
• Consultation: Ask any security question

Examples:
- crack password123
- scan 192.168.1.1
- vuln example.com
- hash 5d41402abc4b2a76b9719d911017c592
- How do I secure my web application?
                """)
                continue
            
            if not user_input.strip():
                continue
            
            print("\nProcessing... (This may take a moment)")
            response = bot.chat(user_input)
            print(f"\n{response}")
            
    except Exception as e:
        print(f"Error initializing bot: {str(e)}")
        print("Make sure you have:")
        print("1. Valid GCP project with APIs enabled")
        print("2. Authentication configured (gcloud auth login)")
        print("3. Required permissions")

if __name__ == "__main__":
    main()