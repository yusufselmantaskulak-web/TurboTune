class FakeAmd:
    """AmdApi'nin bellekteki taklidi."""

    def __init__(self, **flags):
        self.flags = {
            "anti_lag": False,
            "chill": True,
            "boost": False,
            "sharpening": False,
            "enhanced_sync": True,
            "frtc": False,
            "rsr": True,
            "freesync": False,
        }
        self.flags.update(flags)
        self.vsync = 3
        self.color = {"hue": 0, "saturation": 100, "brightness": 0, "contrast": 100, "temperature": 6500}
        self.sam = True
        self.factory = True
        self.auto_started = []
        self.name = "AMD Radeon RX 6600"

    def gpu_name(self):
        return self.name

    def get_flag(self, name):
        return self.flags.get(name)

    def set_flag(self, name, value):
        if self.flags.get(name) is None:
            raise RuntimeError("desteklenmiyor")
        self.flags[name] = value

    def get_vsync(self):
        return self.vsync

    def set_vsync(self, mode):
        self.vsync = mode

    def get_color(self):
        return dict(self.color)

    def set_color(self, values):
        self.color.update(values)

    def sam_enabled(self):
        return self.sam

    def tuning_at_factory(self):
        return self.factory

    def reset_tuning(self):
        self.factory = True
        self.auto_started.clear()

    def auto_tuning_support(self):
        return {"undervolt": True, "oc_gpu": True, "oc_vram": False}

    def auto_tuning_current(self):
        last = self.auto_started[-1] if self.auto_started else None
        return {k: k == last for k in ("undervolt", "oc_gpu", "oc_vram")}

    def start_auto(self, kind, timeout=60):
        self.auto_started.append(kind)
        self.factory = False
