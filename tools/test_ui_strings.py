#!/usr/bin/env python3
"""Tests for the interface catalogues: tools/build_locale.py and the
interface checks in tools/check_translations.py.

    python3 -m unittest discover -s tools -p "test_*.py"
"""

import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_locale  # noqa: E402
import check_translations  # noqa: E402
import i18n_dat  # noqa: E402


class Table(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir)

    def table(self, text):
        path = os.path.join(self.dir, "table.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_shipped_table_and_po_files_are_current(self):
        rows = build_locale.read_table(build_locale.DEFAULT_TABLE)
        for name, want in build_locale.outputs(rows).items():
            with open(os.path.join(build_locale.DEFAULT_OUT, name), encoding="utf-8") as f:
                self.assertEqual(f.read(), want, name)

    def test_english_is_the_msgid(self):
        rows = build_locale.read_table(self.table('Say "hi"|說嗨|说嗨|안녕|やあ\n'))
        po = build_locale.outputs(rows)
        self.assertIn('msgid "Say \\"hi\\""\nmsgstr "說嗨"', po["zh_TW.po"])
        self.assertIn('msgid "Say \\"hi\\""\nmsgstr "Say \\"hi\\""', po["en.po"])
        self.assertIn('msgid "Say \\"hi\\""\nmsgstr ""', po["messages.pot"])

    def test_bad_rows(self):
        for text in ["One|一|一|하나\n", "One|一||하나|一\n", "%d left|剩|剩|남음|残り\n",
                     "A|甲|甲|가|ア\nA|甲|甲|가|ア\n"]:
            with self.assertRaises(ValueError, msg=text):
                build_locale.read_table(self.table(text))


class Scripts(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir)

    def script(self, text):
        with open(os.path.join(self.dir, "a.gd"), "w", encoding="utf-8") as f:
            f.write(text)

    def test_bare_literals_are_found(self):
        self.script('func f():\n\tb.text = "Cancel"\n\tadd_footer_button("OK", x)\n'
                    '\tl.text = "%s   %s" % [a, b]\n\tl.text = tr("Fine")\n')
        problems = check_translations.check_ui_strings(self.dir)
        self.assertEqual(len(problems), 2, problems)

    def test_keys_include_constants_passed_to_tr(self):
        self.script('const HINT := "Use letters"\nfunc f():\n\tx.text = tr(Other.HINT)\n'
                    '\ty = TranslationServer.translate("Gold")\n')
        self.assertEqual(sorted(check_translations.used_keys(self.dir)), ["Gold", "Use letters"])

    def test_engrave_is_not_staged(self):
        self.assertIn("engrave.txt", i18n_dat.STAGE_EXCLUDED)

    def test_staged_names_are_what_stage_writes(self):
        # The build declares staged_names() as its targets.
        for loc in i18n_dat.LOCALES:
            names = i18n_dat.staged_names(loc)
            self.assertNotIn("engrave", names)
            self.assertIn("quest.lua", names)
            self.assertIn("data", names)


if __name__ == "__main__":
    unittest.main()
