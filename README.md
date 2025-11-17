# Advanced White Hat Security Bot

AI-powered cybersecurity testing platform built on Google Cloud Platform.

## Features

### Core Capabilities
- **Password Security**: Advanced cracking, generation, auditing
- **Network Scanning**: Comprehensive port scanning with nmap
- **Vulnerability Assessment**: Web, SSL, DNS, network vulnerabilities
- **Hash Analysis**: Multi-algorithm hash identification and cracking
- **AI Consultation**: Expert security advice powered by Vertex AI

### GCP Technologies Used
- **Vertex AI**: LLM-powered intent classification and security consultation
- **BigQuery**: Security scan results analytics and storage
- **Cloud Storage**: Wordlists and security tools storage
- **GKE**: Scalable container deployment
- **Cloud Logging**: Comprehensive audit trails
- **Cloud Monitoring**: Performance and security metrics
- **Secret Manager**: Secure API key storage
- **Cloud KMS**: Data encryption and key management
- **IAM**: Fine-grained access control

## Quick Start

### Prerequisites
- Google Cloud account with billing enabled
- gcloud CLI installed
- Docker installed
- Terraform installed
- kubectl installed

### Deployment

1. **Clone and setup**:
   ```bash
   git clone <repository>
   cd nikki
   ```

2. **Configure GCP**:
   ```bash
   gcloud auth login
   gcloud config set project YOUR_PROJECT_ID
   ```

3. **Deploy infrastructure**:
   ```bash
   chmod +x scripts/deploy.sh
   ./scripts/deploy.sh YOUR_PROJECT_ID
   ```

4. **Access the bot**:
   - Web interface: `http://EXTERNAL_IP`
   - Direct Python: `python src/advanced_security_bot.py`

## Usage Examples

### Password Operations
```
crack password123
generate secure password
audit company passwords
```

### Network Security
```
scan 192.168.1.1
enumerate http example.com
discover network 192.168.1.0/24
```

### Vulnerability Assessment
```
vuln example.com
check ssl google.com
analyze dns security
```

### AI Security Consultation
```
How do I secure my web application?
What are the latest ransomware trends?
Best practices for cloud security?
```

## Architecture

```
User Input → Vertex AI (Intent Classification) → Security Tools → BigQuery (Results) → Cloud Logging (Audit)
```

### Data Flow
1. User submits security request
2. Vertex AI classifies intent and extracts targets
3. Appropriate security tools execute scans/tests
4. Results stored in BigQuery for analytics
5. All actions logged to Cloud Logging
6. Metrics sent to Cloud Monitoring

## Security Features

- **Ethical Use Only**: Built-in warnings and audit trails
- **Encrypted Storage**: All sensitive data encrypted with Cloud KMS
- **Access Control**: IAM-based permissions and service accounts
- **Audit Logging**: Complete activity tracking
- **Rate Limiting**: Prevents abuse and resource exhaustion

## Monitoring & Analytics

### BigQuery Tables
- `security_analytics.scan_results`: All scan results and metadata
- Custom queries for trend analysis and reporting

### Cloud Logging
- Structured logs for all security operations
- Real-time monitoring and alerting

### Cloud Monitoring
- Custom metrics for scan performance
- Automated alerting for anomalies

## Legal & Ethical Use

⚠️ **WARNING**: This tool is for authorized security testing only.

- Only use on systems you own or have explicit permission to test
- Comply with all applicable laws and regulations
- Follow responsible disclosure practices
- Maintain audit trails for all activities

## Support

For issues or questions:
1. Check Cloud Logging for error details
2. Review BigQuery results for scan data
3. Monitor Cloud Monitoring for performance metrics

## License

This project is for educational and authorized security testing purposes only.