import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
class SyntheticTest(unittest.TestCase):
    def test_known_counts(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable,str(root/"scripts/python/run_workflow.py"),str(root/"data/synthetic"),d],check=True,capture_output=True)
            s=json.loads((Path(d)/"summary.json").read_text())
            self.assertEqual(s["completed"],12)
            self.assertEqual(s["target_mentions"],8)
            self.assertEqual(s["target_recommendations"],8)
            self.assertEqual(s["claims"],{"supported":8,"contradicted":11})
            subprocess.run([sys.executable,str(root/"scripts/python/verify_results.py"),str(root/"data/synthetic"),d],check=True,capture_output=True)
