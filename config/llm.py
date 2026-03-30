"""
LLM Connection Module - Supports multiple providers (OpenAI, Ollama, Custom, Anthropic).
Uses LangChain for unified interface.
"""

from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models.chat_models import BaseChatModel

from config.settings import LLMConfig, get_config


class LLMConnection:
    """Manages connections to various LLM providers."""
    
    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or get_config().llm
        self._model: Optional[BaseChatModel] = None
        print(self.config.model)
    
    def _create_openai_model(self) -> BaseChatModel:
        """Create OpenAI-compatible model (works with OpenAI, local servers, etc.)."""
        return ChatOpenAI(
            model=self.config.model,
            base_url=self.config.base_url,
            api_key=self.config.api_key or "not-needed",
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
    
    def _create_ollama_model(self) -> BaseChatModel:
        """Create Ollama model using OpenAI-compatible API."""
        # Ollama provides OpenAI-compatible API
        return ChatOpenAI(
            model=self.config.model,
            base_url=f"{self.config.base_url}/v1",
            api_key="ollama",
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
    
    def _create_anthropic_model(self) -> BaseChatModel:
        """Create Anthropic model."""
        if not self.config.api_key:
            raise ValueError("API key required for Anthropic")
        return ChatAnthropic(
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            anthropic_api_key=self.config.api_key,
        )
    
    def _create_custom_model(self) -> BaseChatModel:
        """Create custom OpenAI-compatible endpoint model."""
        return ChatOpenAI(
            model=self.config.model,
            base_url=self.config.base_url,
            api_key=self.config.api_key or "custom-key",
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
    
    def get_model(self) -> BaseChatModel:
        """Get the configured LLM model."""
        if self._model is None:
            provider_map = {
                "openai": self._create_openai_model,
                "ollama": self._create_ollama_model,
                "anthropic": self._create_anthropic_model,
                "custom": self._create_custom_model,
            }
            
            creator = provider_map.get(self.config.provider)
            if not creator:
                raise ValueError(f"Unknown provider: {self.config.provider}")
            
            self._model = creator()
        
        return self._model
    
    def reload(self) -> BaseChatModel:
        """Force reload the model with current config."""
        self._model = None
        return self.get_model()


def create_llm(config: Optional[LLMConfig] = None) -> BaseChatModel:
    """Convenience function to create an LLM instance."""
    return LLMConnection(config).get_model()


def create_llm_from_env() -> BaseChatModel:
    """Create LLM from environment configuration."""
    return LLMConnection().get_model()
