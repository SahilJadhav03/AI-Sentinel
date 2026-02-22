#!/usr/bin/env python3
# ==================================
# AI Sentinel CLI Tool
# ==================================

"""
AI Sentinel Command Line Interface

Usage:
    sentinel init           Initialize a new AI Sentinel project
    sentinel run            Start the API server
    sentinel logs           View recent audit logs
    sentinel stats          Show statistics
    sentinel providers      List available LLM providers
    sentinel test <prompt>  Test prompt security analysis
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_banner():
    """Print ASCII art banner"""
    print(f"""{Colors.CYAN}
    ╔═══════════════════════════════════════════════════╗
    ║     █████╗ ██╗    ███████╗███████╗███╗   ██╗     ║
    ║    ██╔══██╗██║    ██╔════╝██╔════╝████╗  ██║     ║
    ║    ███████║██║    ███████╗█████╗  ██╔██╗ ██║     ║
    ║    ██╔══██║██║    ╚════██║██╔══╝  ██║╚██╗██║     ║
    ║    ██║  ██║██║    ███████║███████╗██║ ╚████║     ║
    ║    ╚═╝  ╚═╝╚═╝    ╚══════╝╚══════╝╚═╝  ╚═══╝     ║
    ║           AI Sentinel v2.0 - Enterprise          ║
    ╚═══════════════════════════════════════════════════╝
    {Colors.ENDC}""")


def cmd_init(args):
    """Initialize a new AI Sentinel project"""
    print_banner()
    print(f"{Colors.GREEN}Initializing AI Sentinel...{Colors.ENDC}\n")
    
    project_dir = Path(args.directory or '.')
    
    # Create directories
    dirs = ['logs', 'data', 'config']
    for d in dirs:
        (project_dir / d).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created {d}/")
    
    # Create .env file if not exists
    env_file = project_dir / '.env'
    if not env_file.exists():
        env_content = """# AI Sentinel Configuration
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_DEFAULT_MODEL=llama3

# Authentication
API_SECRET_KEY=change-this-in-production
API_KEY=your-api-key

# Database
DATABASE_URL=sqlite:///./data/audit_logs.db

# Optional: Together.ai (free tier)
# TOGETHER_API_KEY=your-key

# Optional: OpenAI (paid)
# OPENAI_API_KEY=sk-...
"""
        env_file.write_text(env_content)
        print(f"  ✓ Created .env")
    
    print(f"\n{Colors.GREEN}✓ AI Sentinel initialized!{Colors.ENDC}")
    print(f"\n{Colors.BOLD}Next steps:{Colors.ENDC}")
    print("  1. Edit .env to configure your LLM provider")
    print("  2. Install Ollama: https://ollama.ai/")
    print("  3. Run: ollama pull llama3")
    print("  4. Start: sentinel run")


def cmd_run(args):
    """Start the API server"""
    print_banner()
    
    host = args.host or '0.0.0.0'
    port = args.port or 8000
    
    print(f"{Colors.GREEN}Starting AI Sentinel server...{Colors.ENDC}")
    print(f"  Host: {host}")
    print(f"  Port: {port}")
    print(f"  Docs: http://{host if host != '0.0.0.0' else 'localhost'}:{port}/docs\n")
    
    # Import and run uvicorn
    try:
        import uvicorn
        from app.main import app
        uvicorn.run(app, host=host, port=port, reload=args.reload)
    except ImportError as e:
        print(f"{Colors.FAIL}Error: Missing dependency - {e}{Colors.ENDC}")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)


def cmd_logs(args):
    """View recent audit logs"""
    import httpx
    
    base_url = args.url or 'http://localhost:8000'
    api_key = args.api_key or os.environ.get('API_KEY', '')
    
    try:
        response = httpx.get(
            f"{base_url}/v1/logs",
            params={'limit': args.limit or 10},
            headers={'X-API-Key': api_key}
        )
        response.raise_for_status()
        logs = response.json()
        
        print(f"\n{Colors.BOLD}Recent Audit Logs{Colors.ENDC}")
        print("-" * 80)
        
        for log in logs:
            status = f"{Colors.FAIL}BLOCKED{Colors.ENDC}" if log.get('blocked') else f"{Colors.GREEN}ALLOWED{Colors.ENDC}"
            risk = log.get('risk_score', 0)
            risk_color = Colors.FAIL if risk >= 7 else Colors.WARNING if risk >= 4 else Colors.GREEN
            
            print(f"ID: {log.get('id'):>5} | {log.get('created_at', 'N/A')[:19]}")
            print(f"Provider: {log.get('provider', 'N/A')} | Model: {log.get('model', 'N/A')}")
            print(f"Status: {status} | Risk: {risk_color}{risk:.1f}{Colors.ENDC}")
            print(f"Prompt: {log.get('prompt', '')[:60]}...")
            print("-" * 80)
            
    except Exception as e:
        print(f"{Colors.FAIL}Error fetching logs: {e}{Colors.ENDC}")


def cmd_stats(args):
    """Show statistics"""
    import httpx
    
    base_url = args.url or 'http://localhost:8000'
    api_key = args.api_key or os.environ.get('API_KEY', '')
    
    try:
        response = httpx.get(
            f"{base_url}/v1/stats",
            headers={'X-API-Key': api_key}
        )
        response.raise_for_status()
        stats = response.json()
        
        print(f"\n{Colors.BOLD}AI Sentinel Statistics{Colors.ENDC}")
        print("=" * 40)
        print(f"  Total Requests:     {stats.get('total_requests', 0):>10}")
        print(f"  Blocked Requests:   {stats.get('blocked_requests', 0):>10}")
        print(f"  Block Rate:         {stats.get('block_rate', 0):>9.1f}%")
        print(f"  Avg Risk Score:     {stats.get('avg_risk_score', 0):>10.2f}")
        print(f"  Avg Response Time:  {stats.get('avg_response_time_ms', 0):>8.0f}ms")
        print("=" * 40)
        
        by_provider = stats.get('by_provider', {})
        if by_provider:
            print(f"\n{Colors.BOLD}By Provider:{Colors.ENDC}")
            for provider, count in by_provider.items():
                print(f"  {provider:>15}: {count}")
                
    except Exception as e:
        print(f"{Colors.FAIL}Error fetching stats: {e}{Colors.ENDC}")


def cmd_providers(args):
    """List available LLM providers"""
    import httpx
    
    base_url = args.url or 'http://localhost:8000'
    
    try:
        response = httpx.get(f"{base_url}/v1/providers")
        response.raise_for_status()
        data = response.json()
        
        print(f"\n{Colors.BOLD}Available LLM Providers{Colors.ENDC}")
        print("=" * 50)
        
        active = data.get('active_provider')
        print(f"Active Provider: {Colors.GREEN}{active}{Colors.ENDC}\n")
        
        for name, info in data.get('providers', {}).items():
            status = f"{Colors.GREEN}✓{Colors.ENDC}" if info.get('available') else f"{Colors.FAIL}✗{Colors.ENDC}"
            print(f"{status} {name}")
            if info.get('available'):
                print(f"    Default: {info.get('default_model')}")
                models = info.get('models', [])[:3]
                if models:
                    print(f"    Models: {', '.join(models)}")
            elif info.get('error'):
                print(f"    Error: {info.get('error')}")
            print()
            
    except Exception as e:
        print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")
        print("Is the server running? Start with: sentinel run")


def cmd_test(args):
    """Test prompt security analysis"""
    import httpx
    
    base_url = args.url or 'http://localhost:8000'
    api_key = args.api_key or os.environ.get('API_KEY', '')
    prompt = args.prompt
    
    print(f"\n{Colors.BOLD}Testing Prompt Security{Colors.ENDC}")
    print("-" * 50)
    print(f"Prompt: {prompt[:100]}{'...' if len(prompt) > 100 else ''}\n")
    
    try:
        response = httpx.post(
            f"{base_url}/v1/completion",
            json={
                'prompt': prompt,
                'max_tokens': 100
            },
            headers={'X-API-Key': api_key},
            timeout=60
        )
        
        data = response.json()
        security = data.get('security', {})
        
        # Display results
        blocked = security.get('blocked', False)
        status = f"{Colors.FAIL}🛑 BLOCKED{Colors.ENDC}" if blocked else f"{Colors.GREEN}✅ ALLOWED{Colors.ENDC}"
        
        print(f"Status: {status}")
        print(f"Risk Score: {security.get('risk_score', 0):.1f}/10")
        print(f"Severity: {security.get('severity', 'N/A')}")
        
        violations = security.get('violations', [])
        if violations:
            print(f"\n{Colors.WARNING}Violations:{Colors.ENDC}")
            for v in violations:
                print(f"  ⚠️  {v}")
        
        if not blocked and data.get('response'):
            print(f"\n{Colors.BOLD}Response:{Colors.ENDC}")
            print(data['response'][:500])
            
    except Exception as e:
        print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")


def cmd_health(args):
    """Check server health"""
    import httpx
    
    base_url = args.url or 'http://localhost:8000'
    
    try:
        response = httpx.get(f"{base_url}/health", timeout=5)
        data = response.json()
        
        status = data.get('status', 'unknown')
        status_color = Colors.GREEN if status == 'healthy' else Colors.WARNING
        
        print(f"\n{Colors.BOLD}AI Sentinel Health Check{Colors.ENDC}")
        print("=" * 40)
        print(f"  Status:  {status_color}{status.upper()}{Colors.ENDC}")
        print(f"  Version: {data.get('version', 'N/A')}")
        
        services = data.get('services', {})
        if services:
            print(f"\n{Colors.BOLD}Services:{Colors.ENDC}")
            for svc, info in services.items():
                if isinstance(info, dict):
                    svc_status = info.get('status', 'unknown')
                else:
                    svc_status = info
                color = Colors.GREEN if svc_status == 'healthy' else Colors.FAIL
                print(f"  {svc:>12}: {color}{svc_status}{Colors.ENDC}")
                
    except Exception as e:
        print(f"{Colors.FAIL}Server not reachable: {e}{Colors.ENDC}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='AI Sentinel - Enterprise AI Security Gateway',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  sentinel init                     # Initialize new project
  sentinel run                      # Start server
  sentinel run --port 8080          # Start on custom port
  sentinel logs --limit 20          # View last 20 logs
  sentinel test "Hello, world"      # Test prompt
  sentinel stats                    # View statistics
  sentinel providers                # List LLM providers
  sentinel health                   # Check server health
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize new project')
    init_parser.add_argument('-d', '--directory', help='Project directory')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Start the server')
    run_parser.add_argument('--host', default='0.0.0.0', help='Host to bind')
    run_parser.add_argument('--port', type=int, default=8000, help='Port to bind')
    run_parser.add_argument('--reload', action='store_true', help='Enable auto-reload')
    
    # Logs command
    logs_parser = subparsers.add_parser('logs', help='View audit logs')
    logs_parser.add_argument('-n', '--limit', type=int, default=10, help='Number of logs')
    logs_parser.add_argument('--url', help='Server URL')
    logs_parser.add_argument('--api-key', help='API key')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='View statistics')
    stats_parser.add_argument('--url', help='Server URL')
    stats_parser.add_argument('--api-key', help='API key')
    
    # Providers command
    providers_parser = subparsers.add_parser('providers', help='List LLM providers')
    providers_parser.add_argument('--url', help='Server URL')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Test prompt security')
    test_parser.add_argument('prompt', help='Prompt to test')
    test_parser.add_argument('--url', help='Server URL')
    test_parser.add_argument('--api-key', help='API key')
    
    # Health command
    health_parser = subparsers.add_parser('health', help='Check server health')
    health_parser.add_argument('--url', help='Server URL')
    
    args = parser.parse_args()
    
    commands = {
        'init': cmd_init,
        'run': cmd_run,
        'logs': cmd_logs,
        'stats': cmd_stats,
        'providers': cmd_providers,
        'test': cmd_test,
        'health': cmd_health
    }
    
    if args.command in commands:
        commands[args.command](args)
    else:
        print_banner()
        parser.print_help()


if __name__ == '__main__':
    main()
