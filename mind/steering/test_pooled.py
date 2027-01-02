from unittest import TestCase
from unittest.mock import patch

from judge.referee import ProtocolError
from . import test_client
from .client import Client


def pooled(*args, **kwargs):
    return Client(*args, **kwargs, variant="pooled")


class PooledChecks(test_client.SandboxTests):
    def setUp(self):
        self.enterContext(patch.object(test_client, "Client", pooled))


class CrossVersion(TestCase):
    def test_checkpoint_formats_are_isolated(self):
        with Client(7) as a, pooled(7) as b:
            a.score(b"example", 1)
            b.score(b"example", 1)
            x, y = a.snapshot(), b.snapshot()
        for fn, state in [(Client, y), (pooled, x)]:
            with self.assertRaises(ProtocolError):
                with fn(7, state):
                    self.fail("Cross-version state accepted")
