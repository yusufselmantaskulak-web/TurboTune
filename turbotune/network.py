"""Ağ: sunuculara gecikme ölçümü ve DNS seçimi."""

import socket
import time

from .checks.base import Check, CheckResult, Status

TARGETS = [
    {"name": "Cloudflare", "host": "1.1.1.1", "port": 443},
    {"name": "Google", "host": "8.8.8.8", "port": 443},
    {"name": "Frankfurt (AWS)", "host": "dynamodb.eu-central-1.amazonaws.com", "port": 443},
    {"name": "Stockholm (AWS)", "host": "dynamodb.eu-north-1.amazonaws.com", "port": 443},
    {"name": "Paris (AWS)", "host": "dynamodb.eu-west-3.amazonaws.com", "port": 443},
    {"name": "Bahreyn (AWS)", "host": "dynamodb.me-south-1.amazonaws.com", "port": 443},
    {"name": "Riot (Avrupa)", "host": "euw1.api.riotgames.com", "port": 443},
]

CLOUDFLARE = ["1.1.1.1", "1.0.0.1"]
FAST_PUBLIC = {"1.1.1.1", "1.0.0.1", "8.8.8.8", "8.8.4.4", "9.9.9.9", "149.112.112.112"}


def ping_targets():
    return [dict(t) for t in TARGETS]


def tcp_ping(host, port, tries=3, timeout=2.0):
    """TCP bağlantı süresi (ms). Windows dil ayarından bağımsızdır. Ulaşılamazsa None."""
    times = []
    for _ in range(tries):
        start = time.perf_counter()
        try:
            with socket.create_connection((host, port), timeout=timeout):
                times.append((time.perf_counter() - start) * 1000)
        except OSError:
            continue
    return round(min(times), 1) if times else None


ADAPTER_SCRIPT = (
    "# TurboTuneDNS\n"
    "$a = Get-NetAdapter -Physical | Where-Object Status -eq 'Up' | Sort-Object ifIndex | Select-Object -First 1; "
    "$d = Get-DnsClientServerAddress -InterfaceIndex $a.ifIndex -AddressFamily IPv4; "
    "$reg = (Get-ItemProperty \"HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters\\Interfaces\\$($a.InterfaceGuid)\").NameServer; "
    "[pscustomobject]@{Index=$a.ifIndex; Name=$a.Name; Servers=@($d.ServerAddresses); Static=[bool]$reg}"
)


class DnsCheck(Check):
    id = "dns"
    title = "DNS sunucusu (isteğe bağlı)"
    category = "Ağ"
    can_apply = True
    auto = False
    description = (
        "Cloudflare DNS (1.1.1.1) çoğu zaman internet sağlayıcısının DNS'inden hızlıdır; "
        "oyun içi pingi değiştirmez ama siteler ve oyun girişleri daha hızlı açılır."
    )

    def _adapter(self, sys):
        return sys.ps_json(ADAPTER_SCRIPT)[0]

    def scan(self, sys):
        adapter = self._adapter(sys)
        servers = adapter.get("Servers") or []
        if servers and servers[0] in FAST_PUBLIC:
            return CheckResult(Status.GOOD, f"Hızlı bir genel DNS kullanılıyor ({servers[0]}).")
        return CheckResult(Status.INFO, f"Şu an: {', '.join(servers) or 'otomatik'}. " + self.description)

    def apply(self, sys):
        adapter = self._adapter(sys)
        backup = {"index": adapter["Index"], "servers": adapter.get("Servers") or [], "static": bool(adapter.get("Static"))}
        sys.run_ps(f"Set-DnsClientServerAddress -InterfaceIndex {int(adapter['Index'])} -ServerAddresses {','.join(CLOUDFLARE)}")
        return backup

    def revert(self, sys, backup):
        index = int(backup["index"])
        if backup["static"] and backup["servers"]:
            sys.run_ps(f"Set-DnsClientServerAddress -InterfaceIndex {index} -ServerAddresses {','.join(backup['servers'])}")
        else:
            sys.run_ps(f"Set-DnsClientServerAddress -InterfaceIndex {index} -ResetServerAddresses")
