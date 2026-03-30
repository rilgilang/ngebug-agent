"""
Report generation module.
Creates professional security assessment reports in multiple formats.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.language_models.chat_models import BaseChatModel
from config.llm import create_llm
from exploits.exploiter import ExploitResult


class Severity:
    """Vulnerability severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Vulnerability:
    """Represents a vulnerability."""
    def __init__(
        self,
        id: str,
        name: str,
        severity: str,
        description: str = "",
        location: str = "",
        evidence: str = "",
        remediation: str = "",
        cvss_score: float = None,
        cve_id: str = None,
        references: list = None,
    ):
        self.id = id
        self.name = name
        self.severity = severity
        self.description = description
        self.location = location
        self.evidence = evidence
        self.remediation = remediation
        self.cvss_score = cvss_score
        self.cve_id = cve_id
        self.references = references or []

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "severity": self.severity,
            "description": self.description,
            "location": self.location,
            "evidence": self.evidence,
            "remediation": self.remediation,
            "cvss_score": self.cvss_score,
            "cve_id": self.cve_id,
            "references": self.references,
        }


@dataclass
class Report:
    """Security assessment report."""
    title: str
    target: str
    assessment_date: datetime
    risk_score: float
    executive_summary: str
    findings: List[Vulnerability] = field(default_factory=list)
    exploit_results: List[ExploitResult] = field(default_factory=list)
    attack_paths: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    methodology: str = ""
    tools_used: List[str] = field(default_factory=list)
    raw_data: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "target": self.target,
            "assessment_date": self.assessment_date.isoformat(),
            "risk_score": self.risk_score,
            "executive_summary": self.executive_summary,
            "findings": [v.to_dict() for v in self.findings],
            "exploit_results": [e.to_dict() for e in self.exploit_results],
            "attack_paths": self.attack_paths,
            "recommendations": self.recommendations,
            "methodology": self.methodology,
            "tools_used": self.tools_used,
        }


class ReportGenerator:
    """Generates professional security assessment reports."""
    
    EXECUTIVE_SUMMARY_PROMPT = """You are a cybersecurity consultant writing an executive summary.

Based on the following assessment data, write a concise executive summary:

RISK SCORE: {risk_score}/10
TOTAL FINDINGS: {total_findings}
CRITICAL: {critical_count}
HIGH: {high_count}
MEDIUM: {medium_count}
LOW: {low_count}

KEY FINDINGS:
{findings_summary}

EXPLOIT RESULTS:
{exploit_summary}

Write a 2-3 paragraph executive summary that:
1. States the overall security posture
2. Highlights the most critical risks
3. Provides high-level recommendations

Keep it professional and suitable for C-level executives."""
    
    RECOMMENDATIONS_PROMPT = """You are a cybersecurity consultant providing remediation recommendations.

Based on these findings, provide prioritized remediation recommendations:

FINDINGS:
{findings}

For each finding, provide:
1. Specific remediation steps
2. Estimated effort (low/medium/high)
3. Priority level

Format as a numbered list with clear, actionable items."""
    
    def __init__(
        self,
        llm: Optional[BaseChatModel] = None,
        output_dir: str = "./reports",
        verbose: bool = True,
    ):
        self.llm = llm or create_llm()
        self.output_dir = output_dir
        self.verbose = verbose
        self._ensure_output_dir()
    
    def _ensure_output_dir(self) -> None:
        """Ensure output directory exists."""
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _log(self, message: str) -> None:
        """Log a message if verbose mode is enabled."""
        if self.verbose:
            print(f"[ReportGenerator] {message}")
    
    def _count_by_severity(self, vulnerabilities: List[Vulnerability]) -> Dict[str, int]:
        """Count vulnerabilities by severity."""
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}

        for vuln in vulnerabilities:
            severity = vuln.severity if isinstance(vuln.severity, str) else vuln.severity.value
            if severity in counts:
                counts[severity] += 1

        return counts
    
    def _generate_findings_summary(self, vulnerabilities: List[Vulnerability]) -> str:
        """Generate a summary of findings."""
        if not vulnerabilities:
            return "No vulnerabilities found."

        summary_lines = []

        # Group by severity
        by_severity = {}
        for vuln in vulnerabilities:
            sev = vuln.severity if isinstance(vuln.severity, str) else vuln.severity.value
            if sev not in by_severity:
                by_severity[sev] = []
            by_severity[sev].append(vuln)

        # Summarize each severity
        for severity in ["critical", "high", "medium", "low", "info"]:
            if severity in by_severity:
                vulns = by_severity[severity][:3]  # Top 3 per severity
                names = [v.name for v in vulns]
                summary_lines.append(f"{severity.upper()}: {', '.join(names)}")

        return "\n".join(summary_lines)
    
    def _generate_exploit_summary(self, exploit_results: List[ExploitResult]) -> str:
        """Generate a summary of exploit results."""
        if not exploit_results:
            return "No exploits attempted."
        
        successful = sum(1 for e in exploit_results if e.successful)
        total = len(exploit_results)
        
        summary = f"{successful}/{total} exploits successful.\n"
        
        for result in exploit_results:
            if result.successful:
                summary += f"✓ {result.vulnerability_name}: {result.evidence}\n"
        
        return summary
    
    def generate_executive_summary(
        self,
        risk_score: float,
        vulnerabilities: List[Vulnerability],
        exploit_results: List[ExploitResult],
    ) -> str:
        """Generate executive summary using AI."""
        try:
            counts = self._count_by_severity(vulnerabilities)
            
            prompt = ChatPromptTemplate.from_template(self.EXECUTIVE_SUMMARY_PROMPT)
            chain = prompt | self.llm
            
            response = chain.invoke({
                "risk_score": risk_score,
                "total_findings": len(vulnerabilities),
                "critical_count": counts["critical"],
                "high_count": counts["high"],
                "medium_count": counts["medium"],
                "low_count": counts["low"],
                "findings_summary": self._generate_findings_summary(vulnerabilities),
                "exploit_summary": self._generate_exploit_summary(exploit_results),
            })
            
            return response.content if hasattr(response, 'content') else str(response)
            
        except Exception as e:
            self._log(f"Executive summary generation failed: {e}")
            return f"Security assessment identified {len(vulnerabilities)} vulnerabilities with a risk score of {risk_score}/10."
    
    def generate_recommendations(
        self,
        vulnerabilities: List[Vulnerability],
    ) -> List[str]:
        """Generate remediation recommendations using AI."""
        try:
            findings_text = "\n".join([
                f"- {v.name} ({v.severity.value}): {v.description}"
                for v in vulnerabilities[:10]  # Limit to top 10
            ])
            
            prompt = ChatPromptTemplate.from_template(self.RECOMMENDATIONS_PROMPT)
            chain = prompt | self.llm
            
            response = chain.invoke({"findings": findings_text})
            
            response_text = response.content if hasattr(response, 'content') else str(response)
            
            # Parse numbered list
            recommendations = []
            for line in response_text.split("\n"):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith("-") or line.startswith("*")):
                    # Remove numbering
                    line = line.lstrip("0123456789.-* ")
                    if line:
                        recommendations.append(line)
            
            return recommendations if recommendations else [
                "Implement a Web Application Firewall (WAF)",
                "Regular security assessments and penetration testing",
                "Keep all software and dependencies updated",
                "Implement proper input validation and output encoding",
                "Use parameterized queries to prevent SQL injection",
            ]
            
        except Exception as e:
            self._log(f"Recommendations generation failed: {e}")
            return [
                "Implement a Web Application Firewall (WAF)",
                "Regular security assessments and penetration testing",
                "Keep all software and dependencies updated",
            ]
    
    def generate_markdown_report(self, report: Report) -> str:
        """Generate report in Markdown format."""
        severity_emoji = {
            "critical": "🔴",
            "high": "🟠",
            "medium": "🟡",
            "low": "🟢",
            "info": "🔵",
        }
        
        md = f"""# Security Assessment Report

## {report.title}

**Target:** {report.target}  
**Assessment Date:** {report.assessment_date.strftime("%Y-%m-%d %H:%M")}  
**Risk Score:** {report.risk_score}/10

---

## Executive Summary

{report.executive_summary}

---

## Methodology

{report.methodology or "This assessment used automated scanning tools combined with AI-powered analysis to identify and validate security vulnerabilities."}

### Tools Used
{', '.join(report.tools_used) if report.tools_used else 'Automated Security Scanner'}

---

## Findings Summary

| Severity | Count |
|----------|-------|
| 🔴 Critical | {sum(1 for v in report.findings if (v.severity if isinstance(v.severity, str) else v.severity.value) == "critical")} |
| 🟠 High | {sum(1 for v in report.findings if (v.severity if isinstance(v.severity, str) else v.severity.value) == "high")} |
| 🟡 Medium | {sum(1 for v in report.findings if (v.severity if isinstance(v.severity, str) else v.severity.value) == "medium")} |
| 🟢 Low | {sum(1 for v in report.findings if (v.severity if isinstance(v.severity, str) else v.severity.value) == "low")} |
| 🔵 Info | {sum(1 for v in report.findings if (v.severity if isinstance(v.severity, str) else v.severity.value) == "info")} |

---

## Detailed Findings

"""

        # Group findings by severity
        for severity in ["critical", "high", "medium", "low", "info"]:
            severity_vulns = [
                v for v in report.findings
                if (v.severity if isinstance(v.severity, str) else v.severity.value) == severity
            ]

            if not severity_vulns:
                continue

            md += f"\n### {severity_emoji.get(severity, '')} {severity.upper()} Severity Findings\n\n"

            for i, vuln in enumerate(severity_vulns, 1):
                sev_value = vuln.severity if isinstance(vuln.severity, str) else vuln.severity.value
                md += f"""
#### {i}. {vuln.name}

| Field | Value |
|-------|-------|
| **ID** | {vuln.id} |
| **Severity** | {sev_value} |
| **CVSS** | {vuln.cvss_score or 'N/A'} |
| **CVE** | {vuln.cve_id or 'N/A'} |
| **Location** | {vuln.location} |

**Description:** {vuln.description}

**Evidence:**
```
{vuln.evidence[:500] if vuln.evidence else 'N/A'}
```

**Remediation:** {vuln.remediation or 'Not specified'}

"""
                if vuln.references:
                    md += "**References:**\n"
                    for ref in vuln.references:
                        md += f"- {ref}\n"
                    md += "\n"
        
        # Exploit results
        if report.exploit_results:
            md += """
---

## Exploitation Results

"""
            successful = [e for e in report.exploit_results if e.successful]
            failed = [e for e in report.exploit_results if not e.successful]
            
            md += f"**Successful Exploits:** {len(successful)}\n"
            md += f"**Failed Exploits:** {len(failed)}\n\n"
            
            if successful:
                md += "### Successful Exploits\n\n"
                for result in successful:
                    md += f"""
#### {result.vulnerability_name}

- **Target:** {result.target}
- **Payload:** `{result.payload_used[:100]}...`
- **Evidence:** {result.evidence}
- **Duration:** {result.duration:.2f}s

"""
        
        # Attack paths
        if report.attack_paths:
            md += """
---

## Attack Paths

"""
            for i, path in enumerate(report.attack_paths, 1):
                md += f"""
### {i}. {path.get('name', 'Attack Path')}

**Difficulty:** {path.get('difficulty', 'Unknown')}  
**Likelihood:** {path.get('likelihood', 'Unknown')}

**Steps:**
"""
                for step in path.get('steps', []):
                    md += f"1. {step}\n"
                md += f"\n**Impact:** {path.get('impact', 'N/A')}\n"
        
        # Recommendations
        if report.recommendations:
            md += """
---

## Recommendations

"""
            for i, rec in enumerate(report.recommendations, 1):
                md += f"{i}. {rec}\n"
        
        # Footer
        md += f"""
---

## Report Information

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Report Generator:** Cybersecurity AI Agent

---

*This report was generated using automated tools and AI analysis. All findings should be verified manually before taking action.*
"""
        
        return md
    
    def generate_html_report(self, report: Report) -> str:
        """Generate report in HTML format."""
        md_content = self.generate_markdown_report(report)
        
        # Simple markdown to HTML conversion
        html = md_content
        
        # Headers
        import re
        html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^#### (.*?)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
        
        # Bold and italic
        html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
        
        # Code blocks
        html = re.sub(r'```(\w*)\n(.*?)```', r'<pre><code>\2</code></pre>', html, flags=re.DOTALL)
        html = re.sub(r'`(.*?)`', r'<code>\1</code>', html)
        
        # Links
        html = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', html)
        
        # Tables (simplified)
        html = re.sub(r'\|(.+?)\|', r'<table><tr><td>\1</td></tr></table>', html)
        
        # Line breaks
        html = html.replace('\n\n', '</p><p>')
        html = html.replace('\n', '<br>')
        
        # Wrap in HTML template
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{report.title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #333; border-bottom: 2px solid #333; }}
        h2 {{ color: #555; border-bottom: 1px solid #ddd; }}
        table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
        td {{ border: 1px solid #ddd; padding: 8px; }}
        pre {{ background: #f4f4f4; padding: 10px; overflow-x: auto; }}
        code {{ background: #f4f4f4; padding: 2px 5px; }}
        .critical {{ color: #dc3545; }}
        .high {{ color: #fd7e14; }}
        .medium {{ color: #ffc107; }}
        .low {{ color: #28a745; }}
    </style>
</head>
<body>
{html}
</body>
</html>"""
    
    def generate_json_report(self, report: Report) -> str:
        """Generate report in JSON format."""
        return json.dumps(report.to_dict(), indent=2, default=str)
    
    def generate(
        self,
        target: str,
        exploit_results: List[ExploitResult],
        format: str = "markdown",
        title: Optional[str] = None,
        risk_score: float = 5.0,
        findings: List[Vulnerability] = None,
        recommendations: List[str] = None,
    ) -> str:
        """
        Generate a complete security assessment report.

        Args:
            target: Target of the assessment
            exploit_results: Results of exploitation attempts
            format: Output format (markdown, html, json)
            title: Report title
            risk_score: Risk score (0-10)
            findings: List of vulnerabilities found
            recommendations: List of recommendations

        Returns:
            Generated report content
        """
        self._log(f"Generating {format} report...")

        findings = findings or []
        recommendations = recommendations or []

        # Create report
        report = Report(
            title=title or f"Security Assessment - {target}",
            target=target,
            assessment_date=datetime.now(),
            risk_score=risk_score,
            executive_summary="",  # Will be generated
            findings=findings,
            exploit_results=exploit_results,
            attack_paths=[],
            recommendations=recommendations,
            methodology="Automated security assessment with exploit testing.",
            tools_used=["Cybersecurity AI Agent"],
            raw_data={
                "exploit_results": [e.to_dict() for e in exploit_results],
            },
        )

        # Generate executive summary
        report.executive_summary = self.generate_executive_summary(
            risk_score,
            findings,
            exploit_results,
        )

        # Generate recommendations if not present
        if not report.recommendations:
            report.recommendations = self.generate_recommendations(findings)

        # Generate in requested format
        if format.lower() == "html":
            content = self.generate_html_report(report)
        elif format.lower() == "json":
            content = self.generate_json_report(report)
        else:
            content = self.generate_markdown_report(report)

        self._log(f"Report generated ({len(content)} bytes)")
        
        return content
    
    def save_report(
        self,
        content: str,
        target: str,
        format: str = "markdown",
    ) -> str:
        """
        Save report to file.
        
        Args:
            content: Report content
            target: Target name (used in filename)
            format: Report format
            
        Returns:
            Path to saved report
        """
        # Sanitize target for filename
        safe_target = "".join(c if c.isalnum() else "_" for c in target)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        ext_map = {"markdown": "md", "html": "html", "json": "json"}
        ext = ext_map.get(format.lower(), "md")
        
        filename = f"report_{safe_target}_{timestamp}.{ext}"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w') as f:
            f.write(content)
        
        self._log(f"Report saved to {filepath}")
        
        return filepath
