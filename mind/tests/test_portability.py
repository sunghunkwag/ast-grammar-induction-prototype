import unittest

from cycle.score import NAMES


class Portability(unittest.TestCase):
    def test_held_support_changes_only_local_choice_for_this_fold(self):
        from cycle.portability import evaluate
        samples={(s,w,p):[1000.]*640 for s in range(1,17) for w in range(9) for p in ("support","query")}
        for w in range(1,9):
            samples[1,w,"support"][NAMES.index("cross21")]=999.
        before=evaluate(samples)[0]
        samples[1,0,"support"][NAMES.index("phase7")]=1.
        after=evaluate(samples)[0]
        self.assertEqual(after["local"],"phase7")
        self.assertEqual(before["local"],"pool")
        self.assertEqual(before["held_full"],"cross21")
        self.assertEqual(after["held_full"],before["held_full"])
        self.assertEqual(after["shared_full"],"pool")
