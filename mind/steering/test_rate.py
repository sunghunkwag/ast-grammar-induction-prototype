from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import test_client
from .client import Client
from .stream import advance


def rate(*args, **kwargs):
    return Client(*args, **kwargs, variant="rate")


class RateChecks(test_client.SandboxTests):
    # Once a bit has been seen the learned update law can change the next forecast.
    shared_prefix = 1

    def setUp(self):
        self.enterContext(patch.object(test_client, "Client", rate))


class Inheritance(TestCase):
    def test_publisher_identity_and_cut(self):
        data = bytes(range(256))
        with rate(9) as a, Client(9, variant="pooled") as b:
            for i, d in enumerate((data, data[::-1], b"hello" * 37)):
                for c in a, b:
                    c.score(d, i)
                info = a.stats()
                self.assertIn(info.pop("law"), range(16))
                self.assertEqual(info, b.stats())
                x, y = a.target(data[:200]), b.target(data[:200])
                for name in ("core", "scratch", "swap", "frozen", "replay", "blend"):
                    self.assertEqual(x[name, 200], y[name, 200])

    def test_persistent_stream(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            a, b = root / "before", root / "after"
            path = root / "input"
            path.write_bytes(b"partial window" * 3)
            advance(1, "rate", path, 2, None, a)
            result = advance(1, "rate", path, 5, a, b)
            self.assertEqual(result["publisher"]["lived"], path.stat().st_size * 16)
            with self.assertRaises(FileExistsError):
                advance(1, "rate", path, 2, b, a)
            with rate(1) as c:
                for world in (2, 5):
                    c.score(path.read_bytes(), world)
                self.assertEqual(c.snapshot(), b.read_bytes())
