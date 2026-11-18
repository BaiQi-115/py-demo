#!/usr/bin/env python3
"""
Tornado Web Server Example
"""

import tornado.ioloop
import tornado.web
import tornado.escape
import os
import json
import platform
import socket
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_os_info():
    """Get OS information (Ubuntu/CentOS, etc.)"""
    os_info = {
        "os_name": "Unknown",
        "os_version": "Unknown",
        "os_type": platform.system() or "Unknown",
        "platform": platform.platform() or "Unknown",
    }
    try:
        with open("/etc/os-release", "r") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    os_info["os_name"] = line.split("=", 1)[1].strip().strip('"')
                elif line.startswith("VERSION_ID="):
                    os_info["os_version"] = line.split("=", 1)[1].strip().strip('"')
    except FileNotFoundError:
        pass

    if os_info["os_name"] == "Unknown":
        os_info["os_name"] = platform.system() or "Unknown"
    if os_info["os_version"] == "Unknown":
        os_info["os_version"] = platform.release() or "Unknown"

    return os_info


def get_cpu_info():
    """Get CPU information"""
    try:
        import multiprocessing
        return {
            "logical_cores": multiprocessing.cpu_count(),
            "architecture": platform.machine(),
        }
    except ImportError:
        return {"logical_cores": os.cpu_count(), "architecture": platform.machine()}


def get_memory_info():
    """Get memory information (uses /proc/meminfo, compatible with Ubuntu/CentOS)"""
    mem_info = {"total_gb": 0, "available_gb": 0, "used_percent": 0}
    try:
        with open("/proc/meminfo", "r") as f:
            mem_values = {}
            for line in f:
                parts = line.split(":")
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip().split()[0]
                    mem_values[key] = int(value) * 1024  # kB to bytes

            total = mem_values.get("MemTotal", 0)
            available = mem_values.get("MemAvailable", 0)
            if total > 0:
                mem_info["total_gb"] = round(total / (1024 ** 3), 2)
                mem_info["available_gb"] = round(available / (1024 ** 3), 2)
                mem_info["used_percent"] = round(
                    ((total - available) / total) * 100, 1
                )
    except (FileNotFoundError, ZeroDivisionError, KeyError):
        pass
    return mem_info


class MainHandler(tornado.web.RequestHandler):
    """Main page handler"""

    def get(self):
        """Handle GET requests"""
        response = {
            "message": "Welcome to the Tornado Web Server!",
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "endpoints": {
                "/": "Home page",
                "/health": "Health check",
                "/info": "Server information",
                "/echo": "Echo message (POST)",
            },
        }
        self.write(response)


class HealthHandler(tornado.web.RequestHandler):
    """Health check handler"""

    def get(self):
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "service": "tornado-web-server",
            "version": "1.0.0",
        }
        self.write(health_status)


class InfoHandler(tornado.web.RequestHandler):
    """Server information handler"""

    def get(self):
        hostname = os.environ.get("HOSTNAME", socket.gethostname())
        python_version = os.environ.get("PYTHON_VERSION", platform.python_version())

        info = {
            "server": "Tornado Web Server",
            "version": "6.3.3",
            "python_version": python_version,
            "hostname": hostname,
            "environment": os.environ.get("ENVIRONMENT", "development"),
            "os": get_os_info(),
            "cpu": get_cpu_info(),
            "memory": get_memory_info(),
            "timestamp": datetime.now().isoformat(),
        }
        self.write(info)


class EchoHandler(tornado.web.RequestHandler):
    """Echo handler - for testing POST requests"""

    def post(self):
        try:
            data = tornado.escape.json_decode(self.request.body)
            echo_response = {
                "echo": data,
                "received_at": datetime.now().isoformat(),
                "method": self.request.method,
                "headers": dict(self.request.headers),
            }
            self.write(echo_response)
        except json.JSONDecodeError:
            self.set_status(400)
            self.write({"error": "Invalid JSON data"})

    def get(self):
        self.write({"message": "Please send JSON data to this endpoint using the POST method"})


def make_app():
    """Create the Tornado application"""
    return tornado.web.Application([
        (r"/", MainHandler),
        (r"/health", HealthHandler),
        (r"/info", InfoHandler),
        (r"/echo", EchoHandler),
    ])


if __name__ == "__main__":
    # Get the port, default is 8888
    port = int(os.environ.get("PORT", 8888))
    host = os.environ.get("HOST", "0.0.0.0")

    # Create the application
    app = make_app()

    # Start the server
    app.listen(port, address=host)

    logger.info(f"🚀 Tornado server started on {host}:{port}")
    logger.info("📝 Available endpoints:")
    logger.info("   GET  /        - Home page")
    logger.info("   GET  /health  - Health check")
    logger.info("   GET  /info    - Server information")
    logger.info("   POST /echo    - Echo message")
    logger.info("⏹️  Press Ctrl+C to stop the server")

    try:
        tornado.ioloop.IOLoop.current().start()
    except KeyboardInterrupt:
        logger.info("👋 Server is shutting down...")
