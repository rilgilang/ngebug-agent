# 🛡️ Ngebug AI Agent

An AI-powered cybersecurity agent for bug bounty hunting, inspired by [CAI (Cybersecurity AI)](https://github.com/aliasrobotics/CAI). This agent automates vulnerability scanning, analysis, exploitation, and report generation using LangChain and customizable LLMs.

## ⚠️ Disclaimer

**This tool is for educational and authorized security testing only.** Always obtain proper authorization before scanning or testing any systems you do not own. The authors are not responsible for any misuse of this software.

## 🚀 Features

- **Automated Scanning**: Network ports, web vulnerabilities, subdomains, directories
- **AI-Powered Analysis**: LLM-driven vulnerability prioritization and attack path identification
- **Exploit Generation**: Automatic payload creation for common vulnerability types
- **Professional Reports**: Generate markdown, HTML, or JSON reports
- **Flexible LLM Support**: Works with Ollama, OpenAI, Anthropic, or custom endpoints
- **Safe Mode**: Disable actual exploitation for reconnaissance-only assessments

## 📦 Installation

### Prerequisites

- Python 3.10+
- External tools (optional but recommended):
  - [Nmap](https://nmap.org/) - Network scanning
  - [Gobuster](https://github.com/OJ/gobuster) - Directory brute-forcing
  - [Subfinder](https://github.com/projectdiscovery/subfinder) - Subdomain enumeration

### Setup

```bash
# Clone or navigate to the project directory
cd ngebug-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install external tools (on Kali/Parrot)
sudo apt install nmap gobuster subfinder

# Or install via go (for Gobuster and Subfinder)
go install github.com/OJ/gobuster/v3@latest
go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file or set environment variables:

```bash
# LLM Configuration
LLM_PROVIDER=ollama          # openai, ollama, anthropic, custom
LLM_MODEL=llama3             # Model name
LLM_BASE_URL=http://localhost:11434  # LLM API endpoint
LLM_API_KEY=your-api-key     # Optional for local models
LLM_TEMPERATURE=0.7          # Generation temperature
LLM_MAX_TOKENS=4096          # Max tokens to generate

# Exploitation Settings
LHOST=10.10.10.10            # Your IP for reverse shells
LPORT=4444                   # Your port for reverse shells
SAFE_MODE=false              # Disable exploitation

# Tool Paths (optional)
NMAP_PATH=/usr/bin/nmap
GOBUSTER_PATH=/usr/bin/gobuster
SUBFINDER_PATH=/usr/bin/subfinder

# Report Settings
REPORT_DIR=./reports
VERBOSE=true
```

### LLM Provider Examples

**Ollama (Local):**

```bash
export LLM_PROVIDER=ollama
export LLM_MODEL=llama3
export LLM_BASE_URL=http://localhost:11434
```

**OpenAI:**

```bash
export LLM_PROVIDER=openai
export LLM_MODEL=gpt-4
export LLM_BASE_URL=https://api.openai.com/v1
export LLM_API_KEY=sk-your-key
```

**Custom Endpoint:**

```bash
export LLM_PROVIDER=custom
export LLM_MODEL=your-model
export LLM_BASE_URL=http://your-server:8000/v1
export LLM_API_KEY=your-key
```

## 📖 Usage

### CLI Commands

```bash
# Run full automated assessment
python main.py full http://target.com

# Scan only
python main.py scan http://target.com --type all
python main.py scan http://target.com --type web
python main.py scan http://target.com --type network

# Analyze vulnerabilities
python main.py analyze http://target.com --scan-first

# Exploit vulnerabilities
python main.py exploit http://target.com

# Generate report
python main.py report http://target.com --format html
python main.py report http://target.com --format markdown
python main.py report http://target.com --format json

# Interactive chat mode
python main.py chat http://target.com --scan-first

# Generate payloads
python main.py payloads --type xss
python main.py payloads --type sql
python main.py payloads --type command --lhost 10.10.10.10
python main.py payloads --type reverse --lhost 10.10.10.10 --lport 4444

# Safe mode (no exploitation)
python main.py full http://target.com --safe
```

### Python API

```python
from agent import CybersecurityAgent
from config.settings import AgentConfig

# Create agent with custom config
config = AgentConfig.from_env()
agent = CybersecurityAgent(config=config, verbose=True)

# Run full assessment
result = agent.run(target="http://target.com", full_assessment=True)

# Or run phases individually
# Phase 1: Scanning
scan_result = agent.scan_target("http://target.com", scan_type="all")

# Phase 2: Analysis
analysis = agent.analyze_vulnerabilities()

# Phase 3: Exploitation
for vuln_id in agent.analysis.priority_order[:3]:
    exploit_result = agent.exploit_vulnerability(vuln_id)

# Phase 4: Reporting
report = agent.generate_report(format="markdown")

# Chat with the agent
response = agent.chat("What are the most critical vulnerabilities found?")
print(response)
```

## 🏗️ Architecture

```
ngebug-agent/
├── agent/              # Main agent orchestration
│   └── agent.py        # CybersecurityAgent class
├── scanners/           # Scanning modules
│   ├── base.py         # Base scanner interface
│   ├── network.py      # Nmap scanner
│   ├── web.py          # Web vulnerability scanner
│   ├── subdomain.py    # Subdomain enumeration
│   └── directory.py    # Directory brute-forcing
├── analyzers/          # AI analysis
│   └── vulnerability.py # VulnerabilityAnalyzer
├── exploits/           # Exploitation
│   ├── payload_generator.py  # Payload creation
│   └── exploiter.py          # Exploit execution
├── reporters/          # Report generation
│   └── report_generator.py   # Multi-format reports
├── config/             # Configuration
│   ├── settings.py     # Settings management
│   └── llm.py          # LLM connections
├── main.py             # CLI entry point
└── requirements.txt    # Dependencies
```

## 🎯 Supported Vulnerabilities

| Type                     | Scanner      | Payloads | Auto-Exploit |
| ------------------------ | ------------ | -------- | ------------ |
| Open Ports/Services      | ✅ Nmap      | -        | -            |
| Missing Security Headers | ✅ Web       | -        | -            |
| XSS                      | ✅ Web       | ✅       | ✅           |
| SQL Injection            | ✅ Web       | ✅       | ✅           |
| Command Injection        | ✅ Web       | ✅       | ✅           |
| Local File Inclusion     | ✅ Directory | ✅       | ✅           |
| SSRF                     | ✅ Web       | ✅       | ✅           |
| XXE                      | -            | ✅       | ✅           |
| Sensitive Files          | ✅ Directory | -        | -            |
| Subdomain Takeover       | ✅ Subdomain | -        | -            |

## 📊 Example Output

```
╔═══════════════════════════════════════════════════════════╗
║         Cybersecurity AI Agent - Bug Bounty Hunter        ║
╚═══════════════════════════════════════════════════════════╝

🚀 Starting full automated assessment...

==================================================
PHASE 1: SCANNING
==================================================
[Agent] Starting assessment on http://example.com
[NmapScanner] Starting Nmap scan on example.com
[WebScanner] Starting web scan on https://example.com
[SubdomainScanner] Starting subdomain enumeration on example.com

📈 Scan Results:
   Total findings: 47
   Critical: 2
   High: 5

==================================================
PHASE 2: ANALYSIS
==================================================
[Analyzer] Starting AI-powered vulnerability analysis...
[Analyzer] Analysis complete. Risk score: 7.5/10
[Analyzer] Identified 3 potential attack paths

==================================================
PHASE 3: EXPLOITATION
==================================================
[Exploiter] Trying payload: XSS Payload 1
[Exploiter] Exploit successful: Payload reflected in response

==================================================
PHASE 4: REPORTING
==================================================
[ReportGenerator] Generating markdown report...
[ReportGenerator] Report saved to ./reports/report_example_com_20240101_120000.md

✅ Assessment Complete!
```

## 🔐 Safety Features

- **Safe Mode**: Set `SAFE_MODE=true` to disable actual exploitation
- **Timeout Controls**: All scanners have configurable timeouts
- **Rate Limiting**: Built-in delays between requests
- **Authorization Check**: Always verify you have permission before scanning

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

MIT License - See LICENSE file for details.

## 🙏 Acknowledgments

- Inspired by [CAI - Cybersecurity AI](https://github.com/aliasrobotics/CAI)
- Built with [LangChain](https://python.langchain.com/)
- Uses [Nmap](https://nmap.org/), [Gobuster](https://github.com/OJ/gobuster), [Subfinder](https://github.com/projectdiscovery/subfinder)

## 📞 Support

For issues and questions, please open a GitHub issue.

---

**Remember: With great power comes great responsibility. Use this tool ethically and legally.**
