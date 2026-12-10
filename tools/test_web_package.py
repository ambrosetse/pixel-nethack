"""tools/web/package.py: the itch.io zip has index.html at its root."""

import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "web"))
import package  # noqa: E402

EXPORT = package.REQUIRED + ["libpixelnethack.web.template_release.wasm32.wasm",
                             "libnethackcore.web.template_release.wasm32.wasm", "index.icon.png"]


class WebPackageTest(unittest.TestCase):
    def _export(self, root, names):
        d = os.path.join(root, "web")
        os.makedirs(d)
        for n in names:
            with open(os.path.join(d, n), "w") as f:
                f.write(n)
        return d

    def test_zip_has_index_at_root_and_notices(self):
        with tempfile.TemporaryDirectory() as root:
            export = self._export(root, EXPORT)
            notices = os.path.join(root, "notices")
            os.makedirs(notices)
            with open(os.path.join(notices, "LICENSE"), "w") as f:
                f.write("licence")
            out = package.package(export, "v1.2.3", os.path.join(root, "dist"), notices)
            self.assertEqual(os.path.basename(out), "PixelNethack-v1.2.3-web.zip")
            with zipfile.ZipFile(out) as z:
                names = set(z.namelist())
            self.assertIn("index.html", names)
            self.assertIn("LICENSE", names)
            self.assertTrue(set(EXPORT) <= names)
            self.assertFalse(any("/" in n for n in names))

    def test_incomplete_export_is_refused(self):
        with tempfile.TemporaryDirectory() as root:
            export = self._export(root, package.REQUIRED)
            with self.assertRaises(SystemExit) as e:
                package.package(export, "dev", os.path.join(root, "dist"))
            self.assertIn("libnethackcore.web.*.wasm", str(e.exception))


if __name__ == "__main__":
    unittest.main()
