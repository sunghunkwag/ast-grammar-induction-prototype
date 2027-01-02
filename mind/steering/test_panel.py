"""Check the offline panel without invoking the learner or opening any exam."""
import json
from unittest import TestCase
from unittest.mock import patch

from . import panel


class PanelTests(TestCase):
    def test_pinned_streams(self):
        donors, targets = panel.load()
        self.assertEqual((len(donors), len(targets)), (9, 6))
        self.assertTrue(all(isinstance(x, bytes) and len(x) >= 1088 for x in donors))
        self.assertTrue(all(isinstance(x, bytes) and len(x) >= 200 for x in targets))
        records = json.loads(panel.MANIFEST.read_text(encoding="utf-8"))["streams"]
        for field in ("id", "path", "source_sha256", "sha256"):
            self.assertEqual(len({r[field] for r in records}), 15, field)
        self.assertEqual(len({x[:200] for x in donors + targets}), 15)

    def test_corrupt_source_stops_before_extraction(self):
        with patch.object(panel, "_source", return_value=b""), patch.object(panel, "_extract") as extract:
            with self.assertRaisesRegex(ValueError, "Source digest mismatch for digits"):
                panel.load()
            extract.assert_not_called()

    def test_changed_extraction_with_correct_length_is_rejected(self):
        digits = panel.load()[0][0]
        with patch.object(panel, "_extract", return_value=digits[::-1]):
            with self.assertRaisesRegex(ValueError, "output length or digest for digits"):
                panel.load()
