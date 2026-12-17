from tests.fakes import FakeSystem
from turbotune.hardware import detect


def hw_sys(**over):
    data = {
        "Cpu": "AMD Ryzen 5 5600 6-Core Processor   ",
        "Gpus": ["AMD Radeon RX 6600"],
        "RamBytes": 34359738368,
        "BoardMaker": "Micro-Star International Co., Ltd.",
        "BoardProduct": "MPG B550 GAMING PLUS (MS-7C56)",
        "Chassis": [3],
        "Os": "Microsoft Windows 11 Pro",
    }
    data.update(over)
    sys = FakeSystem()
    sys.ps["TurboTuneHW"] = [data]
    return sys


def test_detect_amd_desktop():
    hw = detect(hw_sys())
    assert hw.cpu == "AMD Ryzen 5 5600 6-Core Processor"
    assert hw.cpu_vendor == "AMD"
    assert hw.gpu_vendor == "AMD"
    assert hw.board_vendor == "MSI"
    assert hw.ram_gb == 32.0
    assert hw.is_laptop is False


def test_detect_laptop_nvidia():
    hw = detect(
        hw_sys(
            Cpu="Intel(R) Core(TM) i7-12700H",
            Gpus=["Intel(R) Iris(R) Xe Graphics", "NVIDIA GeForce RTX 3060 Laptop GPU"],
            Chassis=[10],
            BoardMaker="ASUSTeK COMPUTER INC.",
        )
    )
    assert hw.cpu_vendor == "Intel"
    assert hw.gpu_vendor == "NVIDIA"  # ayrık kart önce
    assert hw.is_laptop is True
    assert hw.board_vendor == "ASUS"


def test_detect_single_gpu_as_string():
    hw = detect(hw_sys(Gpus="AMD Radeon RX 6600", Chassis=3))
    assert hw.gpus == ["AMD Radeon RX 6600"]
    assert hw.is_laptop is False
