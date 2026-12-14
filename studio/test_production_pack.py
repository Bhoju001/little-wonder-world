import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("production_pack.py")

class ProductionPackTests(unittest.TestCase):
    def test_builds_manifest_and_scene_prompts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "project.json"
            output = root / "pack"
            source.write_text(json.dumps({
                "project": {"title": "Test Episode", "target_minutes": 8, "audience": "Family"},
                "continuity": "A small orange fox.",
                "scenes": [
                    {"id": "scene-01", "title": "Opening", "visual_prompt": "Sunny yard", "estimated_seconds": 240},
                    {"id": "scene-02", "title": "Friendship", "visual_prompt": "Fox smiles", "estimated_seconds": 240}
                ]
            }), encoding="utf-8")
            subprocess.run([sys.executable, str(SCRIPT), "--input", str(source), "--output", str(output)], check=True, capture_output=True, text=True)
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["scenes"], ["scene-01.mp4", "scene-02.mp4"])
            self.assertTrue((output / "scene-prompts.md").is_file())
            self.assertTrue((output / "narration-draft.md").is_file())
            self.assertTrue((output / "subtitles-draft.srt").is_file())

    def test_rejects_duplicate_scene_ids(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "project.json"
            source.write_text(json.dumps({
                "project": {"title": "Bad", "target_minutes": 8},
                "scenes": [{"id": "same", "title": "A"}, {"id": "same", "title": "B"}]
            }), encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), "--input", str(source), "--output", str(root / "pack")], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)

if __name__ == "__main__":
    unittest.main()
