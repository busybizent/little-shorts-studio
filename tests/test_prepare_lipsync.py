import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import prepare_lipsync


class PrepareLipSyncTests(unittest.TestCase):
    def test_runs_rhubarb_for_both_tracks_and_writes_full_timeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            milo = root / "milo.wav"
            pip = root / "pip.wav"
            milo.write_bytes(b"placeholder")
            pip.write_bytes(b"placeholder")
            fake = root / "rhubarb"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import json, pathlib, sys\n"
                "out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1])\n"
                "out.write_text(json.dumps({'mouthCues':["
                "{'start':0.0,'end':0.5,'value':'D'}]}))\n"
            )
            fake.chmod(0o755)
            output = root / "frames.json"
            argv = [
                "prepare_lipsync.py", "--milo", str(milo), "--pip", str(pip),
                "--frames", "12", "--fps", "12", "--output", str(output),
                "--rhubarb", str(fake),
            ]
            with patch("sys.argv", argv):
                prepare_lipsync.main()
            data = json.loads(output.read_text())
            self.assertEqual(data["frame_count"], 12)
            self.assertEqual(len(data["Milo"]), 12)
            self.assertEqual(len(data["Pip"]), 12)
            self.assertEqual(data["Milo"][0]["cue"], "D")
            self.assertEqual(data["Pip"][0]["cue"], "D")


if __name__ == "__main__":
    unittest.main()
