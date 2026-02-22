#!/usr/bin/env python3
# ==================================
# Test Runner Script (Windows Compatible)
# ==================================

"""
AI Sentinel Test Runner

Usage:
    python run_tests.py unit           # Run unit tests only
    python run_tests.py integration    # Run integration tests
    python run_tests.py e2e            # Run E2E tests
    python run_tests.py security       # Run security tests
    python run_tests.py all            # Run all tests
    python run_tests.py coverage       # Run with coverage
"""

import subprocess
import sys
import argparse
from pathlib import Path


class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def run_command(cmd: list, description: str) -> int:
    """Run a command and return exit code"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}{description}{Colors.ENDC}")
    print(f"{Colors.BLUE}{'='*60}{Colors.ENDC}\n")
    
    # Use sys.executable to ensure we use the same Python
    result = subprocess.run(cmd, shell=True)
    
    if result.returncode == 0:
        print(f"\n{Colors.GREEN}# {description} PASSED{Colors.ENDC}")
    else:
        print(f"\n{Colors.FAIL}X {description} FAILED{Colors.ENDC}")
    
    return result.returncode


def run_unit_tests():
    """Run unit tests"""
    return run_command(
        f'"{sys.executable}" -m pytest tests/unit -v -m "unit" --tb=short',
        "Unit Tests"
    )


def run_integration_tests():
    """Run integration tests"""
    return run_command(
        f'"{sys.executable}" -m pytest tests/integration -v -m "integration" --tb=short',
        "Integration Tests"
    )


def run_e2e_tests():
    """Run E2E tests"""
    return run_command(
        f'"{sys.executable}" -m pytest tests/e2e -v -m "e2e" --tb=short',
        "End-to-End Tests"
    )


def run_security_tests():
    """Run security tests"""
    return run_command(
        f'"{sys.executable}" -m pytest tests/security -v -m "security" --tb=short',
        "Security Tests"
    )


def run_all_tests():
    """Run all tests"""
    return run_command(
        f'"{sys.executable}" -m pytest tests/ -v --tb=short',
        "All Tests"
    )


def run_with_coverage():
    """Run tests with coverage"""
    exit_code = run_command(
        f'"{sys.executable}" -m pytest tests/ -v --cov=app --cov-report=html --cov-report=term --cov-fail-under=70',
        "Tests with Coverage"
    )
    
    print(f"\n{Colors.BLUE}Coverage report: htmlcov/index.html{Colors.ENDC}")
    return exit_code


def run_lint():
    """Run linting"""
    print(f"\n{Colors.BOLD}Running Linting...{Colors.ENDC}")
    
    results = []
    results.append(run_command(f'"{sys.executable}" -m black --check --line-length=100 app tests', "Black"))
    results.append(run_command(f'"{sys.executable}" -m isort --check-only --profile black app tests', "isort"))
    results.append(run_command(f'"{sys.executable}" -m flake8 app --max-line-length=100 --ignore=E501,W503', "Flake8"))
    
    return max(results) if results else 0


def run_security_scan():
    """Run security scanning"""
    print(f"\n{Colors.BOLD}Running Security Scan...{Colors.ENDC}")
    
    results = []
    results.append(run_command(f'"{sys.executable}" -m bandit -r app -ll -ii', "Bandit"))
    
    return max(results) if results else 0


def main():
    parser = argparse.ArgumentParser(description="AI Sentinel Test Runner")
    parser.add_argument(
        "test_type",
        choices=["unit", "integration", "e2e", "security", "all", "coverage", "lint", "scan", "full"],
        help="Type of tests to run"
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    print(f"""
{Colors.HEADER}
============================================================
          AI Sentinel Test Runner
============================================================
{Colors.ENDC}""")
    
    test_functions = {
        "unit": run_unit_tests,
        "integration": run_integration_tests,
        "e2e": run_e2e_tests,
        "security": run_security_tests,
        "all": run_all_tests,
        "coverage": run_with_coverage,
        "lint": run_lint,
        "scan": run_security_scan,
    }
    
    if args.test_type == "full":
        # Run everything
        results = []
        results.append(run_lint())
        results.append(run_security_scan())
        results.append(run_with_coverage())
        exit_code = max(results) if results else 0
    else:
        exit_code = test_functions[args.test_type]()
    
    print(f"\n{Colors.BOLD}{'='*60}{Colors.ENDC}")
    if exit_code == 0:
        print(f"{Colors.GREEN}# All tests passed!{Colors.ENDC}")
    else:
        print(f"{Colors.FAIL}X Some tests failed (exit code: {exit_code}){Colors.ENDC}")
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
