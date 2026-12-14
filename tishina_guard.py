#!/usr/bin/env python3
"""Tishina Guard: a read-only, local Windows security inventory."""

import ipaddress
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import threading
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer


TITLE = "Tishina Guard v1.0 — Local Security & Network Auditor by Georgi Penchev"
SENSITIVE_PORTS = {21, 23, 135, 139, 445, 3389, 5900}
TIMEOUT = 60

# These are fixed commands, never constructed from user input.
COMMANDS = {
    "firewall": r"""
$ErrorActionPreference = 'Stop'
$items = @(Get-NetFirewallProfile | ForEach-Object {
    [pscustomobject]@{ name = $_.Name; enabled = [bool]$_.Enabled }
})
ConvertTo-Json -InputObject $items -Depth 5 -Compress
""",
    "connections": r"""
$ErrorActionPreference = 'Stop'
$processes = @{}
Get-Process | ForEach-Object { $processes[[int]$_.Id] = $_.ProcessName }
$items = @(Get-NetTCPConnection -State Listen,Established | ForEach-Object {
    $name = $processes[[int]$_.OwningProcess]
    if (-not $name) { $name = '[unavailable]' }
    [pscustomobject]@{
        state = [string]$_.State; localAddress = $_.LocalAddress
        localPort = [int]$_.LocalPort; remoteAddress = $_.RemoteAddress
        remotePort = [int]$_.RemotePort; pid = [int]$_.OwningProcess
        process = $name
    }
})
ConvertTo-Json -InputObject $items -Depth 5 -Compress
""",
    "neighbors": r"""
$ErrorActionPreference = 'Stop'
$items = @(Get-NetNeighbor | Where-Object {
    $_.LinkLayerAddress -and $_.LinkLayerAddress -notmatch '^(00[:-]){5}00$'
} | ForEach-Object {
    [pscustomobject]@{
        address = $_.IPAddress; mac = $_.LinkLayerAddress
        interface = $_.InterfaceAlias; state = [string]$_.State
    }
})
ConvertTo-Json -InputObject $items -Depth 5 -Compress
""",
    "gateways": r"""
$ErrorActionPreference = 'Stop'
$items = @(Get-NetRoute | Where-Object {
    ($_.DestinationPrefix -eq '0.0.0.0/0' -and $_.NextHop -ne '0.0.0.0') -or
    ($_.DestinationPrefix -eq '::/0' -and $_.NextHop -ne '::')
} | Sort-Object RouteMetric | ForEach-Object {
    [pscustomobject]@{
        address = $_.NextHop; interface = $_.InterfaceAlias
        metric = [int]$_.RouteMetric
    }
})
ConvertTo-Json -InputObject $items -Depth 5 -Compress
""",
    "startup": r"""
$ErrorActionPreference = 'Stop'
$items = @()
$keys = @(
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\RunOnce',
    'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run',
    'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\RunOnce'
)
foreach ($key in $keys) {
    if (Test-Path -LiteralPath $key) {
        $entry = Get-ItemProperty -LiteralPath $key
        foreach ($property in $entry.PSObject.Properties) {
            if ($property.Name -notmatch '^PS(Path|ParentPath|ChildName|Drive|Provider)$') {
                $items += [pscustomobject]@{
                    name = $property.Name; command = [string]$property.Value; source = $key
                }
            }
        }
    }
}
foreach ($folder in @(
    [Environment]::GetFolderPath('Startup'),
    [Environment]::GetFolderPath('CommonStartup')
)) {
    if ($folder -and (Test-Path -LiteralPath $folder)) {
        foreach ($entry in @(Get-ChildItem -LiteralPath $folder -Force)) {
            $items += [pscustomobject]@{
                name = $entry.Name; command = $entry.FullName; source = $folder
            }
        }
    }
}
ConvertTo-Json -InputObject @($items) -Depth 5 -Compress
""",
}


def run_query(script):
    """Run a fixed PowerShell inventory query and return its JSON array."""
    preamble = "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new();\n"
    result = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", preamble + script],
        capture_output=True, encoding="utf-8", errors="replace", timeout=TIMEOUT,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"PowerShell exited with code {result.returncode}")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid PowerShell JSON: {exc}") from exc
    if not isinstance(data, list):
        raise RuntimeError("PowerShell returned an unexpected result.")
    return data


def is_external(address):
    try:
        ip = ipaddress.ip_address(address.split("%", 1)[0])
    except (ValueError, AttributeError):
        return False
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_global and not (ip.is_multicast or ip.is_unspecified)


def exposed_sensitive_ports(connections):
    return sorted({
        item["localPort"] for item in connections
        if item.get("state", "").lower() == "listen"
        and item.get("localAddress") in ("0.0.0.0", "::", "::0")
        and item.get("localPort") in SENSITIVE_PORTS
    })


def collect():
    report = {
        "title": TITLE,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "errors": {},
    }
    for name, script in COMMANDS.items():
        try:
            report[name] = run_query(script)
        except (OSError, subprocess.TimeoutExpired, RuntimeError) as exc:
            report[name] = []
            report["errors"][name] = str(exc)
    profiles = {str(item.get("name", "")).lower(): item for item in report["firewall"]}
    if not {"domain", "private", "public"}.issubset(profiles):
        report["errors"].setdefault("firewall", "One or more firewall profiles were not returned.")
    report["listeners"] = [c for c in report["connections"] if c.get("state", "").lower() == "listen"]
    report["external"] = [
        c for c in report["connections"]
        if c.get("state", "").lower() == "established" and is_external(c.get("remoteAddress"))
    ]
    report["sensitivePorts"] = exposed_sensitive_ports(report["connections"])
    report["disabledProfiles"] = [
        item["name"] for item in report["firewall"] if item.get("enabled") is False
    ]
    report["score"] = None if report["errors"] else max(
        0, 100 - 20 * len(report["disabledProfiles"]) - min(30, 10 * len(report["sensitivePorts"]))
    )
    del report["connections"]
    return report


def render_report(report):
    template = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "report.html"
    data = json.dumps(report, ensure_ascii=True).replace("<", "\\u003c")
    return template.read_text(encoding="utf-8").replace("__REPORT_DATA__", data).encode("utf-8")


def serve(page):
    token = secrets.token_urlsafe(24)
    route = "/" + token

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            expected_host = f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host", "") != expected_host or self.path != route:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(page)

        def log_message(self, format, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_port}{route}"
    print(f"\n{TITLE}\n{url}\nPress Ctrl+C to stop the local server.", flush=True)
    threading.Timer(0.3, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


def main():
    if os.name != "nt":
        print("Tishina Guard requires Windows and Windows PowerShell.", file=sys.stderr)
        return 1
    print("Collecting read-only local inventory; this may take a moment...", flush=True)
    try:
        serve(render_report(collect()))
    except (OSError, ValueError) as exc:
        print(f"Unable to start Tishina Guard: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
