#!/usr/bin/env python3
"""
Cybersecurity AI Agent CLI.
Command-line interface for the bug bounty hunting agent.
"""

import argparse
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import AgentConfig, get_config
from config.llm import create_llm
from agent.agent import CybersecurityAgent


def print_banner():
    """Print application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║         Cybersecurity AI Agent - Bug Bounty Hunter        ║
║                                                           ║
║  AI-powered exploitation and reporting framework          ║
╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def cmd_exploit(args):
    """Handle exploit command."""
    agent = CybersecurityAgent(
        verbose=not args.quiet,
        config=AgentConfig.from_env(),
    )

    print(f"\n💥 Exploiting vulnerabilities...")

    # Exploit specified vulnerability
    result = agent.exploit_vulnerability(args.vulnerability_id)

    if result.get("successful", 0) > 0:
        print(f"   ✅ SUCCESS: {result.get('evidence', 'Exploit successful')}")
    else:
        print(f"   ❌ Failed or blocked by safe mode")

    return agent


def cmd_report(args):
    """Handle report command."""
    agent = CybersecurityAgent(verbose=not args.quiet)

    print(f"\n📄 Generating {args.format} report...")
    result = agent.generate_report(format=args.format)

    print(f"\n✅ Report generated successfully!")
    print(f"   Format: {args.format}")
    print(f"   Saved to: {result.get('filepath', 'N/A')}")

    return agent


def cmd_full(args):
    """Handle full assessment command."""
    print("\n🚀 Starting full automated assessment...\n")

    agent = CybersecurityAgent(
        verbose=not args.quiet,
    )

    result = agent.run(
        target=args.target,
        full_assessment=True,
    )

    print("\n" + "=" * 50)
    print("📊 ASSESSMENT COMPLETE")
    print("=" * 50)

    if result.get("status") == "completed":
        for phase, phase_result in result.get("phases", {}).items():
            print(f"\n{phase.upper()}:")
            if isinstance(phase_result, dict):
                for key, value in phase_result.items():
                    if key not in ["preview"]:
                        print(f"   {key}: {value}")
    else:
        print(f"Status: {result.get('status', 'unknown')}")
        if "error" in result:
            print(f"Error: {result['error']}")

    return agent


def cmd_chat(args):
    """Handle interactive chat command."""
    agent = CybersecurityAgent(verbose=not args.quiet)

    print("\n💬 Interactive mode. Type 'quit' to exit.\n")

    while True:
        try:
            user_input = input("🤖 You: ").strip()

            if user_input.lower() in ["quit", "exit", "q"]:
                print("👋 Goodbye!")
                break

            if not user_input:
                continue

            response = agent.chat(user_input)
            print(f"\n🤖 Agent: {response}\n")

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def cmd_payloads(args):
    """Handle payload generation command."""
    from exploits.payload_generator import PayloadGenerator

    generator = PayloadGenerator(
        lhost=args.lhost or "10.10.10.10",
        lport=args.lport or 4444,
        verbose=not args.quiet,
    )

    vuln_type = args.type.lower()

    print(f"\n🎯 Generating payloads for: {vuln_type}\n")

    payloads = []

    if "xss" in vuln_type:
        payloads = generator.generate_xss_payloads()
    elif "sql" in vuln_type:
        payloads = generator.generate_sqli_payloads()
    elif "command" in vuln_type or "cmd" in vuln_type:
        payloads = generator.generate_command_injection_payloads()
    elif "lfi" in vuln_type:
        payloads = generator.generate_lfi_payloads()
    elif "rce" in vuln_type:
        payloads = generator.generate_rce_payloads()
    elif "ssrf" in vuln_type:
        payloads = generator.generate_ssrf_payloads()
    elif "xxe" in vuln_type:
        payloads = generator.generate_xxe_payloads()
    elif "reverse" in vuln_type or "shell" in vuln_type:
        payload = generator.generate_reverse_shell_payload()
        payloads = [payload]
    else:
        print("Unknown vulnerability type. Available types:")
        print("  xss, sql, command, lfi, rce, ssrf, xxe, reverse")
        return

    for i, payload in enumerate(payloads[:10], 1):
        print(f"\n{i}. {payload.name}")
        print(f"   Type: {payload.vulnerability_type}")
        print(f"   Payload: {payload.payload[:100]}{'...' if len(payload.payload) > 100 else ''}")
        print(f"   Impact: {payload.impact}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Cybersecurity AI Agent - Bug Bounty Hunter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s exploit VULN_ID
  %(prog)s report --format html
  %(prog)s full http://example.com
  %(prog)s chat
  %(prog)s payloads --type xss --lhost 10.10.10.10
        """,
    )

    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    parser.add_argument("-q", "--quiet", action="store_true", help="Quiet mode")
    parser.add_argument("--safe", action="store_true", help="Safe mode (no exploitation)")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Exploit command
    exploit_parser = subparsers.add_parser("exploit", help="Exploit vulnerabilities")
    exploit_parser.add_argument("vulnerability_id", help="Vulnerability ID to exploit")
    exploit_parser.set_defaults(func=cmd_exploit)

    # Report command
    report_parser = subparsers.add_parser("report", help="Generate report")
    report_parser.add_argument(
        "-f", "--format",
        choices=["markdown", "html", "json"],
        default="markdown",
        help="Report format"
    )
    report_parser.set_defaults(func=cmd_report)

    # Full assessment command
    full_parser = subparsers.add_parser("full", help="Run full assessment")
    full_parser.add_argument("target", help="Target URL, IP, or domain")
    full_parser.set_defaults(func=cmd_full)

    # Chat command
    chat_parser = subparsers.add_parser("chat", help="Interactive chat mode")
    chat_parser.set_defaults(func=cmd_chat)

    # Payloads command
    payload_parser = subparsers.add_parser("payloads", help="Generate payloads")
    payload_parser.add_argument(
        "-t", "--type",
        required=True,
        help="Vulnerability type (xss, sql, command, lfi, rce, ssrf, xxe, reverse)"
    )
    payload_parser.add_argument("--lhost", help="Local host for reverse shells")
    payload_parser.add_argument("--lport", type=int, default=4444, help="Local port")
    payload_parser.set_defaults(func=cmd_payloads)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    print_banner()

    # Set safe mode from args
    if args.safe:
        os.environ["SAFE_MODE"] = "true"

    # Run command
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
