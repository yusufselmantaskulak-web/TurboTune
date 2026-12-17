from turbotune.system import System


class FakeSystem(System):
    """Bellekte çalışan sahte sistem: testler gerçek Windows'a dokunmaz."""

    def __init__(self):
        self.reg = {}  # (root, path, name) -> (value, kind)
        self.commands = {}  # tuple(args) -> output
        self.ps = {}  # script substring -> object
        self.ran = []

    def reg_get(self, root, path, name):
        item = self.reg.get((root, path, name))
        return None if item is None else item[0]

    def reg_set(self, root, path, name, value, kind):
        self.reg[(root, path, name)] = (value, kind)

    def reg_delete(self, root, path, name):
        self.reg.pop((root, path, name), None)

    def reg_enum(self, root, path):
        return [(n, v[0]) for (r, p, n), v in self.reg.items() if r == root and p == path]

    def run(self, args):
        self.ran.append(tuple(args))
        return self.commands.get(tuple(args), "")

    def ps_json(self, script):
        for key, value in self.ps.items():
            if key in script:
                return value
        raise AssertionError(f"beklenmeyen ps betiği: {script}")
