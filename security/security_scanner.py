#!/usr/bin/env python3
"""
Security Utilities for DevOps Application
Author: Abhi Gabani
Description: Security tools for vulnerability scanning and compliance checking
"""

import os
import json
import subprocess
import sys
from datetime import datetime
import requests
import yaml

class SecurityScanner:
    """Comprehensive security scanning utilities"""
    
    def __init__(self):
        self.scan_results = {
            "timestamp": datetime.now().isoformat(),
            "scans": {},
            "summary": {
                "total_vulnerabilities": 0,
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            }
        }
    
    def scan_dependencies(self):
        """Scan Python dependencies for known vulnerabilities"""
        print("🔍 Scanning Python dependencies...")
        
        try:
            # Run pip audit if available
            result = subprocess.run(
                ["pip", "audit", "--format=json"],
                capture_output=True,
                text=True,
                check=False
            )
            
            if result.returncode == 0:
                audit_data = json.loads(result.stdout) if result.stdout else []
                self.scan_results["scans"]["dependencies"] = {
                    "status": "completed",
                    "vulnerabilities": len(audit_data),
                    "details": audit_data
                }
                print(f"✅ Found {len(audit_data)} dependency vulnerabilities")
            else:
                print("⚠️ pip audit not available or failed")
                
        except Exception as e:
            print(f"❌ Dependency scan failed: {e}")
    
    def scan_secrets(self, directory="."):
        """Scan for potential secrets in code"""
        print("🔐 Scanning for secrets...")
        
        secret_patterns = [
            r"password\s*=\s*['\"].*['\"]",
            r"api_key\s*=\s*['\"].*['\"]", 
            r"secret\s*=\s*['\"].*['\"]",
            r"token\s*=\s*['\"].*['\"]",
        ]
        
        secrets_found = []
        
        try:
            for root, dirs, files in os.walk(directory):
                # Skip .git and other hidden directories
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                
                for file in files:
                    if file.endswith(('.py', '.yml', '.yaml', '.json', '.env')):
                        filepath = os.path.join(root, file)
                        try:
                            with open(filepath, 'r', encoding='utf-8') as f:
                                content = f.read()
                                
                            # Simple pattern matching (in production, use proper tools)
                            for pattern in secret_patterns:
                                import re
                                matches = re.findall(pattern, content, re.IGNORECASE)
                                if matches:
                                    secrets_found.append({
                                        "file": filepath,
                                        "pattern": pattern,
                                        "matches": len(matches)
                                    })
                        except Exception:
                            continue
            
            self.scan_results["scans"]["secrets"] = {
                "status": "completed",
                "potential_secrets": len(secrets_found),
                "details": secrets_found
            }
            print(f"🔍 Found {len(secrets_found)} potential secrets")
            
        except Exception as e:
            print(f"❌ Secret scan failed: {e}")
    
    def check_docker_security(self):
        """Check Docker security best practices"""
        print("🐳 Checking Docker security...")
        
        checks = []
        
        # Check if Dockerfile exists
        if os.path.exists("Dockerfile"):
            with open("Dockerfile", 'r') as f:
                dockerfile_content = f.read()
            
            # Security checks
            if "USER" in dockerfile_content:
                checks.append({"check": "Non-root user", "status": "PASS"})
            else:
                checks.append({"check": "Non-root user", "status": "FAIL"})
                
            if "HEALTHCHECK" in dockerfile_content:
                checks.append({"check": "Health check", "status": "PASS"})
            else:
                checks.append({"check": "Health check", "status": "FAIL"})
                
            if "--no-cache-dir" in dockerfile_content:
                checks.append({"check": "No pip cache", "status": "PASS"})
            else:
                checks.append({"check": "No pip cache", "status": "WARN"})
        
        self.scan_results["scans"]["docker"] = {
            "status": "completed",
            "checks": checks
        }
        
        passed = len([c for c in checks if c["status"] == "PASS"])
        print(f"🐳 Docker security: {passed}/{len(checks)} checks passed")
    
    def generate_report(self):
        """Generate comprehensive security report"""
        print("\n📊 Generating Security Report...")
        
        report_file = f"security_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w') as f:
            json.dump(self.scan_results, f, indent=2)
        
        print(f"📄 Security report saved: {report_file}")
        
        # Print summary
        print("\n🔒 Security Summary:")
        print("=" * 50)
        for scan_type, results in self.scan_results["scans"].items():
            print(f"{scan_type.upper()}: {results['status']}")
        
        return report_file

def main():
    """Main security scanning function"""
    print("🛡️ DevOps Security Scanner v1.0")
    print("Author: Abhi Gabani")
    print("=" * 40)
    
    scanner = SecurityScanner()
    
    # Run all security scans
    scanner.scan_dependencies()
    scanner.scan_secrets()
    scanner.check_docker_security()
    
    # Generate report
    report_file = scanner.generate_report()
    
    print(f"\n✅ Security scanning completed!")
    print(f"📊 Report: {report_file}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())