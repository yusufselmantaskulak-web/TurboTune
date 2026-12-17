import socket

from tests.fakes import FakeSystem
from turbotune.checks.base import Check, CheckResult, Status
from turbotune.network import DnsCheck, ping_targets, tcp_ping
from turbotune.score import system_score
from turbotune.startup import APPROVED, RUN, list_items, set_enabled
from turbotune.system import HKCU, HKLM


def test_tcp_ping_local_server():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(5)
    port = server.getsockname()[1]
    try:
        ms = tcp_ping("127.0.0.1", port, tries=2)
        assert ms is not None and 0 <= ms < 500
    finally:
        server.close()


def test_tcp_ping_unreachable_none():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()  # kimse dinlemiyor
    assert tcp_ping("127.0.0.1", port, tries=1, timeout=0.5) is None


def test_ping_targets_have_hosts():
    targets = ping_targets()
    assert len(targets) >= 5
    assert all(t["host"] and t["port"] for t in targets)


def adapter_sys(servers, static):
    sys = FakeSystem()
    sys.ps["TurboTuneDNS"] = [{"Index": 7, "Name": "Ethernet", "Servers": servers, "Static": static}]
    return sys


def test_dns_check_roundtrip_dhcp():
    sys = adapter_sys(["192.168.1.1"], False)
    check = DnsCheck()
    assert check.auto is False
    assert check.scan(sys).status == Status.INFO
    backup = check.apply(sys)
    assert backup == {"index": 7, "servers": ["192.168.1.1"], "static": False}
    assert "1.1.1.1,1.0.0.1" in sys.ran[-1][-1]
    check.revert(sys, backup)
    assert "-ResetServerAddresses" in sys.ran[-1][-1]


def test_dns_check_revert_static():
    sys = adapter_sys(["9.9.9.9"], True)
    check = DnsCheck()
    check.revert(sys, check.apply(sys))
    assert "9.9.9.9" in sys.ran[-1][-1]


def test_dns_already_cloudflare_good():
    assert DnsCheck().scan(adapter_sys(["1.1.1.1", "1.0.0.1"], True)).status == Status.GOOD


def test_startup_list_and_toggle():
    sys = FakeSystem()
    sys.reg_set(HKCU, RUN, "Discord", r'"C:\Discord\Update.exe" --start', "sz")
    sys.reg_set(HKLM, RUN, "AMD", r"C:\amd.exe", "sz")
    sys.reg_set(HKCU, APPROVED, "Discord", bytes([3] + [0] * 11), "binary")
    items = {i["name"]: i for i in list_items(sys)}
    assert items["Discord"]["enabled"] is False and items["Discord"]["scope"] == "HKCU"
    assert items["AMD"]["enabled"] is True and items["AMD"]["scope"] == "HKLM"
    set_enabled(sys, "AMD", "HKLM", False)
    assert sys.reg_get(HKLM, APPROVED, "AMD")[0] == 3
    set_enabled(sys, "Discord", "HKCU", True)
    assert {i["name"]: i for i in list_items(sys)}["Discord"]["enabled"] is True


class Fixed(Check):
    def __init__(self, id, status):
        self.id = id
        self.status = status

    def scan(self, sys):
        return CheckResult(self.status, "")


def test_score():
    results = {
        "a": CheckResult(Status.GOOD, ""),
        "b": CheckResult(Status.GOOD, ""),
        "c": CheckResult(Status.IMPROVE, ""),
        "d": CheckResult(Status.INFO, ""),
        "e": CheckResult(Status.ERROR, ""),
    }
    assert system_score(results) == 67
    assert system_score({}) == 100


def test_dns_any_fast_public_is_good():
    assert DnsCheck().scan(adapter_sys(["1.1.1.1"], True)).status == Status.GOOD
    assert DnsCheck().scan(adapter_sys(["8.8.8.8", "8.8.4.4"], True)).status == Status.GOOD


def test_startup_marks_important():
    sys = FakeSystem()
    sys.reg_set(HKLM, RUN, "Riot Vanguard", r"C:\vgtray.exe", "sz")
    sys.reg_set(HKLM, RUN, "SecurityHealth", r"C:\sh.exe", "sz")
    sys.reg_set(HKCU, RUN, "Steam", r"C:\steam.exe", "sz")
    items = {i["name"]: i for i in list_items(sys)}
    assert items["Riot Vanguard"]["important"] and items["SecurityHealth"]["important"]
    assert not items["Steam"]["important"]
