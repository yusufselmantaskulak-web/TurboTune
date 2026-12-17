"""AMD ADLX köprüsü.

AMD sürücüsüyle gelen amdadlx64.dll'i ctypes ile çağırır; derleyici gerekmez.
Vtable sıraları AMD'nin açık kaynak ADLX C başlıklarından alınmıştır (MIT lisanslı).
"""

import ctypes as C
import threading

P = C.c_void_p
PP = C.POINTER(C.c_void_p)
PB = C.POINTER(C.c_bool)
PI = C.POINTER(C.c_int)
OK = (0, 1, 2)  # ADLX_OK, ALREADY_ENABLED, ALREADY_INITIALIZED


class IntRange(C.Structure):
    _fields_ = [("minValue", C.c_int), ("maxValue", C.c_int), ("step", C.c_int)]


class AdlxError(RuntimeError):
    pass


def _call(obj, index, *args, argtypes=(), restype=C.c_int):
    vtbl = C.cast(obj, C.POINTER(C.POINTER(C.c_void_p)))[0]
    fn = C.CFUNCTYPE(restype, C.c_void_p, *argtypes)(vtbl[index])
    return fn(obj, *args)


def _check(result, what):
    if result not in OK:
        raise AdlxError(f"AMD: {what} başarısız (kod {result})")


def _release(obj):
    if obj:
        _call(obj, 1)


# İsim -> (nereden, getter indeksi, SetEnabled indeksi)
FLAGS = {
    "anti_lag": ("3d", 3, 5),
    "chill": ("3d", 4, 8),
    "boost": ("3d", 5, 7),
    "sharpening": ("3d", 6, 7),
    "enhanced_sync": ("3d", 7, 5),
    "frtc": ("3d", 9, 7),
    "rsr": ("rsr", 14, 5),
    "freesync": ("display", 9, 5),
}
COLOR = {"hue": 5, "saturation": 9, "brightness": 13, "contrast": 17, "temperature": 21}
AUTO = {"undervolt": (3, 6, 9), "oc_gpu": (4, 7, 10), "oc_vram": (5, 8, 11)}

_LISTENER_FN = C.CFUNCTYPE(C.c_bool, C.c_void_p, C.c_void_p)
# AMD "bitti" haberini geç gönderebilir; dinleyici belleği program boyunca yaşamalı.
_KEEP_ALIVE = []


def _serialized(cls):
    """Her genel metodu tek bir kilitle sarar: izleyici ve arayüz aynı anda AMD'ye çağrı yapmasın."""
    for name, fn in list(vars(cls).items()):
        if callable(fn) and not name.startswith("_"):
            def wrap(fn=fn):
                def inner(self, *a, **k):
                    with self._lock:
                        return fn(self, *a, **k)
                inner._locked = True
                inner.__name__ = fn.__name__
                return inner
            setattr(cls, name, wrap())
    return cls


@_serialized
class AmdApi:
    def __init__(self, dll, system):
        self._lock = threading.RLock()
        self._dll = dll
        self.system = system
        gpus = P()
        _check(_call(system, 1, C.byref(gpus), argtypes=(PP,)), "GPU listesi")
        self.gpu = P()
        _check(_call(gpus, 11, 0, C.byref(self.gpu), argtypes=(C.c_uint, PP)), "GPU")
        _release(gpus)
        self.s3d = self._service(7, "3D ayarları")
        self.displays = self._service(3, "ekran servisi")
        self.tuning = self._service(8, "GPU ayar servisi")

    def _service(self, index, what):
        out = P()
        _check(_call(self.system, index, C.byref(out), argtypes=(PP,)), what)
        return out

    # --- yardımcılar ---
    def _bool(self, obj, index):
        value = C.c_bool()
        _check(_call(obj, index, C.byref(value), argtypes=(PB,)), "okuma")
        return value.value

    def _display_list(self):
        lst = P()
        _check(_call(self.displays, 4, C.byref(lst), argtypes=(PP,)), "ekran listesi")
        result = []
        for i in range(_call(lst, 3)):
            disp = P()
            if _call(lst, 11, i, C.byref(disp), argtypes=(C.c_uint, PP)) in OK:
                result.append(disp)
        _release(lst)
        return result

    def _feature(self, source, getter, display=None):
        out = P()
        if source == "3d":
            res = _call(self.s3d, getter, self.gpu, C.byref(out), argtypes=(P, PP))
        elif source == "rsr":
            res = _call(self.s3d, getter, C.byref(out), argtypes=(PP,))
        else:
            res = _call(self.displays, getter, display, C.byref(out), argtypes=(P, PP))
        return out if res in OK and out else None

    def _flag_objects(self, name):
        source, getter, _ = FLAGS[name]
        if source == "display":
            displays = self._display_list()
            objs = [self._feature(source, getter, d) for d in displays]
            for d in displays:
                _release(d)
            return [o for o in objs if o]
        obj = self._feature(source, getter)
        return [obj] if obj else []

    # --- genel API ---
    def gpu_name(self):
        name = C.c_char_p()
        _call(self.gpu, 7, C.byref(name), argtypes=(C.POINTER(C.c_char_p),))
        return (name.value or b"AMD").decode(errors="replace")

    def get_flag(self, name):
        objs = self._flag_objects(name)
        try:
            supported = [o for o in objs if self._bool(o, 3)]
            if not supported:
                return None
            return self._bool(supported[0], 4)
        finally:
            for o in objs:
                _release(o)

    def set_flag(self, name, value):
        setter = FLAGS[name][2]
        objs = self._flag_objects(name)
        try:
            done = False
            for o in objs:
                if self._bool(o, 3):
                    _check(_call(o, setter, bool(value), argtypes=(C.c_bool,)), f"{name} ayarı")
                    done = True
            if not done:
                raise AdlxError(f"{name} bu kartta desteklenmiyor")
        finally:
            for o in objs:
                _release(o)

    def get_vsync(self):
        obj = self._feature("3d", 8)
        if not obj:
            return None
        try:
            if not self._bool(obj, 3):
                return None
            mode = C.c_int()
            _check(_call(obj, 5, C.byref(mode), argtypes=(PI,)), "VSync okuma")
            return mode.value
        finally:
            _release(obj)

    def set_vsync(self, mode):
        obj = self._feature("3d", 8)
        if not obj:
            raise AdlxError("VSync desteklenmiyor")
        try:
            _check(_call(obj, 6, int(mode), argtypes=(C.c_int,)), "VSync ayarı")
        finally:
            _release(obj)

    def _colors(self):
        displays = self._display_list()
        objs = []
        for d in displays:
            out = P()
            if _call(self.displays, 16, d, C.byref(out), argtypes=(P, PP)) in OK and out:
                objs.append(out)
            _release(d)
        return objs

    def get_color(self):
        objs = self._colors()
        try:
            if not objs:
                return {}
            result = {}
            for key, getter in COLOR.items():
                if self._bool(objs[0], getter - 2):  # Is...Supported
                    value = C.c_int()
                    if _call(objs[0], getter, C.byref(value), argtypes=(PI,)) in OK:
                        result[key] = value.value
            return result
        finally:
            for o in objs:
                _release(o)

    def set_color(self, values):
        objs = self._colors()
        try:
            for o in objs:
                for key, value in values.items():
                    getter = COLOR[key]
                    if self._bool(o, getter - 2):
                        _check(_call(o, getter + 1, int(value), argtypes=(C.c_int,)), f"renk {key}")
        finally:
            for o in objs:
                _release(o)

    def refresh_rate(self):
        displays = self._display_list()
        try:
            rate = C.c_double()
            if displays:
                _call(displays[0], 9, C.byref(rate), argtypes=(C.POINTER(C.c_double),))
            return rate.value
        finally:
            for d in displays:
                _release(d)

    def sam_enabled(self):
        t1 = P()
        if _call(self.tuning, 2, "IADLXGPUTuningServices1", C.byref(t1), argtypes=(C.c_wchar_p, PP)) not in OK:
            return None
        sam = P()
        try:
            if _call(t1, 18, self.gpu, C.byref(sam), argtypes=(P, PP)) not in OK or not sam:
                return None
            if not self._bool(sam, 3):
                return None
            return self._bool(sam, 4)
        finally:
            _release(sam)
            _release(t1)

    # --- canlı ölçüm ---
    def gpu_metrics(self):
        pm = P()
        _check(_call(self.system, 9, C.byref(pm), argtypes=(PP,)), "ölçüm servisi")
        metrics = P()
        try:
            _check(_call(pm, 18, self.gpu, C.byref(metrics), argtypes=(P, PP)), "GPU ölçümü")
            out = {}
            for key, index, ctype in (
                ("gpu_usage", 4, C.c_double), ("gpu_clock", 5, C.c_int), ("gpu_temp", 7, C.c_double),
                ("gpu_hotspot", 8, C.c_double), ("vram_mb", 12, C.c_int),
            ):
                value = ctype()
                ok = _call(metrics, index, C.byref(value), argtypes=(C.POINTER(ctype),)) in OK
                out[key] = round(value.value, 1) if ok else None
            return out
        finally:
            _release(metrics)
            _release(pm)

    # --- GPU ayarı (overclock) ---
    def tuning_at_factory(self):
        value = C.c_bool()
        _check(_call(self.tuning, 4, self.gpu, C.byref(value), argtypes=(P, PB)), "fabrika durumu")
        return value.value

    def reset_tuning(self):
        _check(_call(self.tuning, 5, self.gpu, argtypes=(P,)), "fabrika ayarına dönüş")

    def _sub_tuning(self, getter, supported_index, iid):
        ok = C.c_bool()
        _call(self.tuning, supported_index, self.gpu, C.byref(ok), argtypes=(P, PB))
        if not ok.value:
            return None
        base = P()
        if _call(self.tuning, getter, self.gpu, C.byref(base), argtypes=(P, PP)) not in OK:
            return None
        out = P()
        res = _call(base, 2, iid, C.byref(out), argtypes=(C.c_wchar_p, PP))
        _release(base)
        return out if res in OK else None

    def auto_tuning_support(self):
        auto = self._sub_tuning(12, 6, "IADLXGPUAutoTuning")
        if not auto:
            return {k: False for k in AUTO}
        try:
            return {k: self._bool(auto, idx[0]) for k, idx in AUTO.items()}
        finally:
            _release(auto)

    def auto_tuning_current(self):
        """Şu an hangi otomatik ayarın etkin olduğu (IsCurrent...)."""
        auto = self._sub_tuning(12, 6, "IADLXGPUAutoTuning")
        if not auto:
            return {k: False for k in AUTO}
        try:
            return {k: self._bool(auto, idx[1]) for k, idx in AUTO.items()}
        finally:
            _release(auto)

    def start_auto(self, kind, timeout=60):
        auto = self._sub_tuning(12, 6, "IADLXGPUAutoTuning")
        if not auto:
            raise AdlxError("Otomatik ayar desteklenmiyor")
        done = threading.Event()

        def on_complete(_this, _event):
            done.set()
            return True

        callback = _LISTENER_FN(on_complete)
        vtbl = (C.c_void_p * 1)(C.cast(callback, C.c_void_p))
        listener = (C.c_void_p * 1)(C.addressof(vtbl))
        _KEEP_ALIVE.append((callback, vtbl, listener))
        try:
            _check(
                _call(auto, AUTO[kind][2], C.addressof(listener), argtypes=(C.c_void_p,)),
                f"otomatik {kind}",
            )
            done.wait(timeout)
        finally:
            _release(auto)

    def _power(self):
        return self._sub_tuning(17, 11, "IADLXManualPowerTuning")

    def power_limit(self):
        power = self._power()
        if not power:
            return None
        try:
            rng = IntRange()
            cur = C.c_int()
            _check(_call(power, 3, C.byref(rng), argtypes=(C.POINTER(IntRange),)), "güç aralığı")
            _check(_call(power, 4, C.byref(cur), argtypes=(PI,)), "güç sınırı")
            return rng.minValue, rng.maxValue, cur.value
        finally:
            _release(power)

    def set_power_limit(self, value):
        power = self._power()
        if not power:
            raise AdlxError("Güç sınırı desteklenmiyor")
        try:
            _check(_call(power, 5, int(value), argtypes=(C.c_int,)), "güç sınırı ayarı")
        finally:
            _release(power)


_cached = None


def open_amd():
    """AMD kartı ve sürücüsü varsa AmdApi döner, yoksa None."""
    global _cached
    if _cached is not None:
        return _cached
    try:
        dll = C.CDLL("amdadlx64.dll")
        version = C.c_uint64()
        if dll.ADLXQueryFullVersion(C.byref(version)) not in OK:
            return None
        system = P()
        if dll.ADLXInitialize(version, C.byref(system)) not in OK or not system:
            return None
        _cached = AmdApi(dll, system)
        return _cached
    except (OSError, AdlxError, AttributeError):
        return None
