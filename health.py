#!/usr/bin/env python3
"""
Advanced Health Check System with Metrics Collection
Author: Abhi Gabani
Description: Comprehensive system monitoring with REST API and Prometheus metrics
"""

import os
import sys
import json
import time
import psutil
import platform
from datetime import datetime
from flask import Flask, jsonify, request
from prometheus_client import Counter, Gauge, Histogram, generate_latest
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint'])
RESPONSE_TIME = Histogram('http_request_duration_seconds', 'HTTP request duration')
SYSTEM_CPU = Gauge('system_cpu_percent', 'System CPU usage percentage')
SYSTEM_MEMORY = Gauge('system_memory_percent', 'System memory usage percentage')
SYSTEM_DISK = Gauge('system_disk_percent', 'System disk usage percentage')

class SystemMonitor:
    """Advanced system monitoring class"""
    
    @staticmethod
    def get_system_info():
        """Get comprehensive system information"""
        return {
            "hostname": platform.node(),
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "cpu_cores": psutil.cpu_count(),
            "total_memory_gb": round(psutil.virtual_memory().total / (1024**3), 2),
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            "uptime_hours": round((time.time() - psutil.boot_time()) / 3600, 2)
        }
    
    @staticmethod
    def get_health_metrics():
        """Get real-time health metrics"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Update Prometheus metrics
        SYSTEM_CPU.set(cpu_percent)
        SYSTEM_MEMORY.set(memory.percent)
        SYSTEM_DISK.set(disk.percent)
        
        return {
            "cpu_usage": cpu_percent,
            "memory": {
                "total": round(memory.total / (1024**3), 2),
                "available": round(memory.available / (1024**3), 2),
                "used_percent": memory.percent
            },
            "disk": {
                "total": round(disk.total / (1024**3), 2),
                "free": round(disk.free / (1024**3), 2),
                "used_percent": round((disk.used / disk.total) * 100, 2)
            },
            "load_average": os.getloadavg() if hasattr(os, 'getloadavg') else "N/A (Windows)",
            "network": {
                "bytes_sent": psutil.net_io_counters().bytes_sent,
                "bytes_recv": psutil.net_io_counters().bytes_recv
            }
        }

@app.route('/')
def hello():
    """Enhanced hello endpoint with system info"""
    REQUEST_COUNT.labels(method='GET', endpoint='/').inc()
    
    return jsonify({
        "message": "Hello, DevOps! 🚀",
        "version": "2.0.0",
        "author": "Abhi Gabani",
        "timestamp": datetime.now().isoformat(),
        "environment": os.getenv('ENVIRONMENT', 'development'),
        "system_info": SystemMonitor.get_system_info()
    })

@app.route('/health')
def health_check():
    """Comprehensive health check endpoint"""
    REQUEST_COUNT.labels(method='GET', endpoint='/health').inc()
    
    try:
        metrics = SystemMonitor.get_health_metrics()
        
        # Determine health status
        status = "healthy"
        if metrics["cpu_usage"] > 80 or metrics["memory"]["used_percent"] > 90:
            status = "warning"
        if metrics["cpu_usage"] > 95 or metrics["memory"]["used_percent"] > 95:
            status = "critical"
            
        return jsonify({
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "metrics": metrics,
            "checks": {
                "cpu_ok": metrics["cpu_usage"] < 80,
                "memory_ok": metrics["memory"]["used_percent"] < 90,
                "disk_ok": metrics["disk"]["used_percent"] < 90
            }
        }), 200 if status == "healthy" else 503
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/metrics')
def metrics():
    """Prometheus metrics endpoint"""
    REQUEST_COUNT.labels(method='GET', endpoint='/metrics').inc()
    return generate_latest()

@app.route('/info')
def system_info():
    """Detailed system information"""
    REQUEST_COUNT.labels(method='GET', endpoint='/info').inc()
    
    return jsonify({
        "system": SystemMonitor.get_system_info(),
        "processes": len(psutil.pids()),
        "users": [user.name for user in psutil.users()],
        "environment_vars": dict(os.environ)
    })

if __name__ == '__main__':
    print("🚀 Starting Advanced DevOps Health Monitor...")
    print("📊 Endpoints available:")
    print("  - GET /          - Hello message with system info")
    print("  - GET /health    - Health check with metrics") 
    print("  - GET /metrics   - Prometheus metrics")
    print("  - GET /info      - Detailed system information")
    
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)