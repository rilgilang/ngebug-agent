"""
Main Cybersecurity AI Agent.
Orchestrates exploitation and reporting using LangChain.
"""

import os
from datetime import datetime
from enum import Enum
from typing import List, Dict, Any, Optional

from langchain_core.language_models.chat_models import BaseChatModel

from config.settings import AgentConfig, get_config
from config.llm import create_llm
from exploits.exploiter import Exploiter, ExploitResult
from reporters.report_generator import ReportGenerator


class AgentState(Enum):
    """Agent execution state."""
    IDLE = "idle"
    EXPLOITING = "exploiting"
    REPORTING = "reporting"
    COMPLETED = "completed"
    ERROR = "error"


class CybersecurityAgent:
    """
    Main cybersecurity AI agent for bug bounty hunting.

    This agent orchestrates:
    1. Exploit payload generation
    2. Professional report generation
    """

    SYSTEM_PROMPT = """You are a cybersecurity AI agent specialized in bug bounty hunting and penetration testing.

Your capabilities include:
1. Exploit payload generation
2. Security report generation

You should:
- Always work within legal and ethical boundaries
- Only scan targets with proper authorization
- Provide clear, actionable recommendations
- Document all findings with evidence

Current target: {target}
Safe mode: {safe_mode}

Respond helpfully and professionally to all security-related queries."""

    def __init__(
        self,
        config: Optional[AgentConfig] = None,
        llm: Optional[BaseChatModel] = None,
        verbose: bool = True,
    ):
        self.config = config or get_config()
        self.verbose = verbose
        self.state = AgentState.IDLE

        # Initialize LLM
        self.llm = llm or create_llm()

        # Initialize components
        self._init_exploiter()
        self._init_reporter()

        # Session data
        self.target: Optional[str] = None
        self.exploit_results: List[ExploitResult] = []
        self.last_report: Optional[str] = None

        self._log("Cybersecurity Agent initialized")

    def _log(self, message: str) -> None:
        """Log a message if verbose mode is enabled."""
        if self.verbose:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] [Agent] {message}")

    def _init_exploiter(self) -> None:
        """Initialize exploiter."""
        exploit_config = self.config.exploit

        self.exploiter = Exploiter(
            llm=self.llm,
            lhost=exploit_config.lhost,
            lport=exploit_config.lport,
            safe_mode=self.config.safe_mode,
            verbose=self.verbose,
        )

    def _init_reporter(self) -> None:
        """Initialize report generator."""
        report_config = self.config.report

        self.reporter = ReportGenerator(
            llm=self.llm,
            output_dir=report_config.output_directory,
            verbose=self.verbose,
        )

    def run(
        self,
        target: str,
        query: Optional[str] = None,
        full_assessment: bool = True,
    ) -> Dict[str, Any]:
        """
        Run the agent on a target.

        Args:
            target: Target to assess
            query: Optional natural language query
            full_assessment: If True, run full exploit-report pipeline

        Returns:
            Assessment results
        """
        self.target = target
        self._log(f"Starting assessment on {target}")

        if full_assessment:
            return self._run_full_assessment()

        if query:
            return self._handle_query(query)

        return {"status": "idle", "message": "Agent ready"}

    def _run_full_assessment(self) -> Dict[str, Any]:
        """Run full assessment pipeline."""
        results = {
            "target": self.target,
            "start_time": datetime.now().isoformat(),
            "phases": {},
        }

        try:
            # Phase 1: Exploitation (if not in safe mode)
            if not self.config.safe_mode:
                self._log("=" * 50)
                self._log("PHASE 1: EXPLOITATION")
                self._log("=" * 50)

                results["phases"]["exploitation"] = {
                    "status": "ready",
                    "message": "Exploitation module ready",
                }

            # Phase 2: Reporting
            self._log("=" * 50)
            self._log("PHASE 2: REPORTING")
            self._log("=" * 50)

            report_result = self.generate_report()
            results["phases"]["reporting"] = report_result

            results["status"] = "completed"
            results["end_time"] = datetime.now().isoformat()

        except Exception as e:
            self._log(f"Assessment failed: {e}")
            results["status"] = "error"
            results["error"] = str(e)

        self.state = AgentState.COMPLETED
        return results

    def _handle_query(self, query: str) -> Dict[str, Any]:
        """Handle a natural language query about the assessment."""
        context = self._build_context()

        response = self.llm.invoke(f"Context: {context}\n\nUser Question: {query}\n\nProvide a helpful response.")

        return {
            "query": query,
            "response": response.content if hasattr(response, 'content') else str(response),
        }

    def _build_context(self) -> str:
        """Build context string for LLM queries."""
        context = f"Target: {self.target}\n"
        context += f"Exploit Attempts: {len(self.exploit_results)}\n"
        return context

    def exploit_vulnerability(self, vulnerability_id: str) -> Dict[str, Any]:
        """
        Run exploitation phase for a specific vulnerability.

        Args:
            vulnerability_id: ID of vulnerability to exploit

        Returns:
            Exploit results
        """
        self.state = AgentState.EXPLOITING

        if not self.target:
            return {"error": "No target set"}

        results = self.exploiter.exploit_by_id(
            target=self.target,
            vulnerability_id=vulnerability_id,
        )

        self.exploit_results.extend(results)

        successful = sum(1 for r in results if r.successful)

        return {
            "status": "completed",
            "attempts": len(results),
            "successful": successful,
            "evidence": results[0].evidence if results else "No results",
        }

    def generate_report(self, format: str = "markdown") -> Dict[str, Any]:
        """
        Run reporting phase.

        Args:
            format: Report format (markdown, html, json)

        Returns:
            Report information
        """
        self.state = AgentState.REPORTING

        report_content = self.reporter.generate(
            target=self.target or "unknown",
            exploit_results=self.exploit_results,
            format=format,
        )

        filepath = self.reporter.save_report(
            content=report_content,
            target=self.target or "unknown",
            format=format,
        )

        return {
            "status": "completed",
            "format": format,
            "filepath": filepath,
        }

    def chat(self, message: str) -> str:
        """
        Chat with the agent about the current assessment.

        Args:
            message: User message

        Returns:
            Agent response
        """
        context = self._build_context()
        context += f"\n\nUser Question: {message}\n\n"
        context += "Provide a helpful response based on the assessment data available."

        response = self.llm.invoke(context)
        return response.content if hasattr(response, 'content') else str(response)
