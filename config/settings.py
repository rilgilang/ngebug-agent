"""
Configuration settings for the cybersecurity AI agent.
Supports multiple LLM providers (OpenAI, Ollama, Custom endpoints).
"""

import os
from typing import Optional
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM configuration for connecting to various providers."""
    provider: str = Field(default="ollama", description="LLM provider: openai, ollama, custom, anthropic")
    model: str = Field(default="llama3", description="Model name")
    base_url: str = Field(default="http://localhost:11434", description="Base URL for LLM API")
    api_key: Optional[str] = Field(default=None, description="API key if required")
    temperature: float = Field(default=0.7, ge=0, le=2, description="Temperature for generation")
    max_tokens: int = Field(default=4096, description="Maximum tokens to generate")
    timeout: int = Field(default=120, description="Request timeout in seconds")


class ScannerConfig(BaseModel):
    """Configuration for scanning tools."""
    nmap_path: str = Field(default="/usr/bin/nmap", description="Path to nmap binary")
    nikto_path: str = Field(default="/usr/bin/nikto", description="Path to nikto binary")
    gobuster_path: str = Field(default="/usr/bin/gobuster", description="Path to gobuster binary")
    subfinder_path: str = Field(default="/usr/bin/subfinder", description="Path to subfinder binary")
    httpx_path: str = Field(default="/usr/bin/httpx", description="Path to httpx binary")
    max_threads: int = Field(default=10, description="Maximum concurrent threads")
    timeout: int = Field(default=30, description="Request timeout in seconds")
    user_agent: str = Field(
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        description="User agent for requests"
    )


class ExploitConfig(BaseModel):
    """Configuration for exploit generation."""
    payload_directory: str = Field(default="./payloads", description="Directory for stored payloads")
    lhost: str = Field(default="", description="Local host for reverse shells")
    lport: int = Field(default=4444, description="Local port for reverse shells")
    encode_payloads: bool = Field(default=True, description="Whether to encode payloads")


class ReportConfig(BaseModel):
    """Configuration for report generation."""
    output_directory: str = Field(default="./reports", description="Directory for generated reports")
    include_recommendations: bool = Field(default=True, description="Include remediation recommendations")
    include_evidence: bool = Field(default=True, description="Include proof of concept")
    format: str = Field(default="markdown", description="Report format: markdown, html, json")
    severity_threshold: str = Field(default="low", description="Minimum severity to include")


class AgentConfig(BaseModel):
    """Main agent configuration."""
    llm: LLMConfig = Field(default_factory=LLMConfig)
    scanner: ScannerConfig = Field(default_factory=ScannerConfig)
    exploit: ExploitConfig = Field(default_factory=ExploitConfig)
    report: ReportConfig = Field(default_factory=ReportConfig)
    verbose: bool = Field(default=True, description="Enable verbose output")
    safe_mode: bool = Field(default=False, description="Disable actual exploitation (recon only)")
    
    @classmethod
    def from_env(cls) -> "AgentConfig":
        """Load configuration from environment variables."""
        return cls(
            llm=LLMConfig(
                # provider=os.getenv("LLM_PROVIDER", "ollama"),
                # model=os.getenv("LLM_MODEL", "llama3"),
                # base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434"),
                # api_key=os.getenv("LLM_API_KEY"),
                # temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                # max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4096")),
                
                provider="custom",
                model="Torcons",
                base_url="https://chat.torcons.ai/api/v1",
                api_key="sk-b5e1d752a34f41fea4d2715bcb6d7ef6",
                temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4096")),
            ),
            scanner=ScannerConfig(
                nmap_path=os.getenv("NMAP_PATH", "/usr/bin/nmap"),
                nikto_path=os.getenv("NIKTO_PATH", "/usr/bin/nikto"),
                gobuster_path=os.getenv("GOBUSTER_PATH", "/usr/bin/gobuster"),
            ),
            exploit=ExploitConfig(
                lhost=os.getenv("LHOST", ""),
                lport=int(os.getenv("LPORT", "4444")),
            ),
            report=ReportConfig(
                output_directory=os.getenv("REPORT_DIR", "./reports"),
            ),
            verbose=os.getenv("VERBOSE", "true").lower() == "true",
            safe_mode=os.getenv("SAFE_MODE", "false").lower() == "true",
        )


_config: Optional[AgentConfig] = None


def get_config() -> AgentConfig:
    """Get the global configuration."""
    global _config
    if _config is None:
        _config = AgentConfig.from_env()
    return _config


def set_config(config: AgentConfig) -> None:
    """Set the global configuration."""
    global _config
    _config = config
