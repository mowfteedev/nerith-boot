import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import install


class InstallerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "ventoy"
        self.config = self.folder / "ventoy.json"

    def test_new(self):
        install.apply(self.root, False)
        self.assertTrue(self.config.exists())
        install.apply(self.root, True)
        self.assertFalse(self.config.exists())

    def test_preserve_and_restore(self):
        self.folder.mkdir()
        original = b'{"control":[{"mode":"1"}],"theme":{"file":"old"},"other":42}'
        self.config.write_bytes(original)
        old = self.folder / "nerith" / "old.png"
        old.parent.mkdir()
        old.write_bytes(b"old")
        install.apply(self.root, False)
        settings = json.loads(self.config.read_bytes())
        self.assertEqual(settings["control"], [{"mode": "1"}])
        self.assertEqual(settings["other"], 42)
        self.assertEqual(settings["theme"], json.loads(Path("theme.json").read_text()))
        with self.assertRaises(ValueError):
            install.apply(self.root, False)
        install.apply(self.root, True)
        self.assertEqual(self.config.read_bytes(), original)
        self.assertEqual(old.read_bytes(), b"old")

    def test_bad_config(self):
        self.folder.mkdir()
        self.config.write_text("{")
        with self.assertRaises(ValueError):
            install.apply(self.root, False)
        self.assertEqual(self.config.read_text(), "{")

    def test_detect(self):
        disks = {"blockdevices": [{"tran": "usb", "children": [
            {"type": "part", "label": "Ventoy", "path": "/dev/test1", "mountpoint": "/mnt/test"},
            {"label": "VTOYEFI"}]}]}
        with patch("install.command", side_effect=[json.dumps(disks), "/mnt/test"]):
            self.assertEqual(install.detect(), Path("/mnt/test"))

    def test_bundle(self):
        theme = json.loads(Path("theme.json").read_text())
        for f in theme["file"] + theme["fonts"]:
            self.assertTrue(Path(f.removeprefix("/ventoy/")).is_file())
        for f in theme["file"]:
            text = Path(f.removeprefix("/ventoy/")).read_text()
            self.assertIn("#07090C", text)
            menu = text.split("+ boot_menu {")[1].split("}")[0]
            values = dict(line.strip().split(" = ") for line in menu.strip().splitlines())
            self.assertEqual(int(values["height"]), 7 * (int(values["item_height"]) + int(values["item_spacing"])))


if __name__ == "__main__":
    unittest.main()
