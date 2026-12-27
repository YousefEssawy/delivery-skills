"""Runs skills/i18n-locale-sync/scripts/locale_parity.py the way a user does: files in, exit code and report out."""
import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "skills/i18n-locale-sync/scripts/locale_parity.py"
PO_HEADER = 'msgid ""\nmsgstr "Content-Type: text/plain; charset=UTF-8\\n"\n\n'


def run_checker(files):
    """Write {relative path: dict or text} to a temporary folder and check that folder."""
    with tempfile.TemporaryDirectory() as folder:
        for name, content in files.items():
            path = Path(folder, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
            path.write_text(text, encoding="utf-8")
        done = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), folder],
            capture_output=True, encoding="utf-8", timeout=30,
        )
        return done.returncode, done.stdout + done.stderr


def run_all(file_sets):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(run_checker, file_sets))


class LocaleParityTests(unittest.TestCase):
    def test_valid_locales_pass(self):
        cases = {
            "nested keys": {"en.json": {"a": {"b": "x"}}, "ar.json": {"a": {"b": "س"}}},
            "arabic plural forms english does not have": {
                "en.json": {"Items_one": "1 item", "Items_other": "{{count}} items"},
                "ar.json": {"Items_zero": "لا عناصر", "Items_one": "عنصر", "Items_two": "عنصران",
                            "Items_few": "{{count}} عناصر", "Items_many": "{{count}} عنصرا",
                            "Items_other": "{{count}} عنصر"},
            },
            "nested plural forms": {
                "en.json": {"items": {"one": "1", "other": "{n}"}},
                "ar.json": {"items": {"one": "1", "few": "{n}", "other": "{n}"}},
            },
            "one folder per locale": {
                "en/common.json": {"A": "x"}, "en/auth.json": {"B": "y"},
                "ar/common.json": {"A": "س"}, "ar/auth.json": {"B": "ص"},
            },
            "one folder per feature": {
                "en.json": {"A": "x"}, "ar.json": {"A": "س"},
                "admin/en.json": {"B": "y"}, "admin/ar.json": {"B": "ص"},
            },
            "locale at the end of the file name": {
                "app_en.arb": {"@@locale": "en", "A": "x", "@A": {}}, "app_pt_BR.arb": {"A": "y"},
            },
            "three-letter language": {"en.json": {"A": "x"}, "fil.json": {"A": "y"}},
            "file names without a locale code": {"english.json": {"A": "x"}, "arabic.json": {"A": "س"}},
            "shared parent folder that looks like a language": {
                "app/english.json": {"A": "x"}, "app/arabic.json": {"A": "س"},
            },
            "namespaces named like languages": {
                "en/id.json": {"A": "x"}, "en/no.json": {"B": "x"}, "en/is.json": {"C": "x"},
                "ar/id.json": {"A": "س"}, "ar/no.json": {"B": "س"}, "ar/is.json": {"C": "س"},
            },
            "feature folder named like a language": {"my/en.json": {"A": "x"}, "my/ar.json": {"A": "س"},
                                                    "home/en.json": {"B": "x"}, "home/ar.json": {"B": "س"}},
            "file name that reads as language and region": {
                "my_en.json": {"A": "x"}, "my_ar.json": {"A": "س"}, "no_en.json": {"B": "x"}, "no_ar.json": {"B": "س"},
            },
            "locale in both the folder and the file name": {
                "en/models.en.json": {"A": "x"}, "ar/models.ar.json": {"A": "س"},
            },
            "same region written in two ways": {
                "a/en.json": {"A": "x"}, "a/pt-BR.json": {"A": "y"}, "b/en.json": {"B": "x"}, "b/pt_br.json": {"B": "y"},
            },
            "byte order mark": {"en.json": '\ufeff{"A": "x"}', "ar.json": {"A": "س"}},
            "yaml rooted at its locale": {"en.yml": "en:\n  a: x\n", "ar.yml": "ar:\n  a: س\n"},
            "yaml with a single section": {"en.yml": "menu:\n  a: x\n", "ar.yml": "menu:\n  a: س\n"},
            "icu branches in different words": {
                "en.json": {"A": "{n, plural, one {item} other {items}}"},
                "ar.json": {"A": "{n, plural, one {عنصر} two {pair} other {عناصر}}"},
            },
            "reordered printf arguments": {"en.json": {"A": "%s of %s"}, "ar.json": {"A": "%2$s من %1$s"}},
            "escaped percent sign": {"en.json": {"A": "100%%d"}, "ar.json": {"A": "100"}},
            "value empty in every locale": {"en.json": {"A": ""}, "ar.json": {"A": ""}},
            "untranslated english source po": {
                "en/LC_MESSAGES/app.po": PO_HEADER + 'msgid "Hi %s"\nmsgstr ""\n',
                "ar/LC_MESSAGES/app.po": PO_HEADER + 'msgid "Hi %s"\nmsgstr "اهلا %s"\n',
            },
            "po plural entries": {
                "en.po": PO_HEADER + 'msgid "1 file"\nmsgid_plural "%d files"\nmsgstr[0] ""\nmsgstr[1] ""\n',
                "ar.po": PO_HEADER + 'msgid "1 file"\nmsgid_plural "%d files"\n'
                                     'msgstr[0] "ملف"\nmsgstr[1] "%d ملفات"\n',
            },
        }
        for name, (code, report) in zip(cases, run_all(cases.values())):
            with self.subTest(name):
                self.assertEqual(code, 0, report)
                self.assertNotIn("lost", report)

    def test_broken_locales_are_reported(self):
        cases = {
            "missing key": ({"en.json": {"A": "x", "B": "y"}, "ar.json": {"A": "س"}}, ["missing: B"]),
            "empty translation": ({"en.json": {"Save": "Save"}, "ar.json": {"Save": " "}}, ["empty: Save"]),
            "null translation": ({"en.json": {"Save": "Save"}, "ar.json": {"Save": None}}, ["empty: Save"]),
            "plural without its other form": (
                {"en.json": {"I_one": "1", "I_other": "n"}, "ar.json": {"I_one": "1"}}, ["missing: I_other"]),
            "similar names that are not plurals": (
                {"en.json": {"phase_one": "1", "phase_two": "2"}, "ar.json": {"phase_one": "1"}}, ["missing: phase_two"]),
            "namespace file missing from a locale": (
                {"en/common.json": {"A": "x"}, "en/auth.json": {"B": "y"}, "ar/common.json": {"A": "س"}},
                ["missing file", "auth.json", "ar"]),
            "same key missing in one namespace only": (
                {"en/common.json": {"A": "x"}, "en/auth.json": {"A": "y"},
                 "ar/common.json": {"A": "س"}, "ar/auth.json": {}},
                ["missing: A"]),
            "feature folders that are all named like languages": (
                {"hr/en.json": {"A": "x", "B": "y"}, "hr/ar.json": {"A": "س"},
                 "it/en.json": {"A": "x", "B": "y"}, "it/ar.json": {"A": "س"}},
                ["hr/ar.json", "it/ar.json", "missing: B"]),
            "shorter list": (
                {"en.json": {"Steps": [{"t": "a"}, {"t": "b"}]}, "ar.json": {"Steps": [{"t": "س"}]}},
                ["missing: Steps.1.t"]),
            "file that cannot be matched to a locale": (
                {"en.json": {"A": "x"}, "ar.json": {"A": "س"}, "arabic-old.json": {"A": "س"}}, ["arabic-old.json"]),
            "unparseable file": ({"en.json": {"A": "x"}, "ar.json": "{"}, ["PARSE ERRORS", "ar.json"]),
            "yaml sections with different names": (
                {"en.yml": "menu:\n  a: x\n", "ar.yml": "other:\n  a: س\n"}, ["missing: menu.a"]),
            "yaml rooted at another locale": (
                {"en.yml": "en:\n  a: x\n", "ar.yml": "en:\n  a: س\n"}, ["missing: a"]),
            "fuzzy po entry": (
                {"en.po": PO_HEADER + 'msgid "Save"\nmsgstr ""\n',
                 "ar.po": PO_HEADER + '#: a.c:1\n#, c-format, fuzzy\nmsgid "Save"\nmsgstr "حفظ"\n'},
                ["empty: Save"]),
            "po entries without blank lines": (
                {"en.po": PO_HEADER + 'msgid "A"\nmsgstr ""\nmsgid "B"\nmsgstr ""\n',
                 "ar.po": PO_HEADER + 'msgid "A"\nmsgstr "س"\n'},
                ["missing: B"]),
            "untranslated po entry": (
                {"en.po": PO_HEADER + 'msgid "Save"\nmsgstr "Save"\n', "ar.po": PO_HEADER + 'msgid "Save"\nmsgstr ""\n'},
                ["empty: Save"]),
            "missing multi-line po entry": (
                {"en.po": PO_HEADER + 'msgid ""\n"Long "\n"text"\nmsgstr "x"\n\nmsgid "A"\nmsgstr "x"\n',
                 "ar.po": PO_HEADER + 'msgid "A"\nmsgstr "س"\n'},
                ["missing: Long text"]),
        }
        outcomes = run_all(files for files, _ in cases.values())
        for (name, (_, expected)), (code, report) in zip(cases.items(), outcomes):
            with self.subTest(name):
                self.assertEqual(code, 1, report)
                for text in expected:
                    self.assertIn(text, report.replace("\\", "/"))

    def test_lost_placeholders_are_a_warning(self):
        cases = {
            "named": ({"en.json": {"Hi": "Hello {{name}}"}, "ar.json": {"Hi": "اهلا"}}, "ar: Hi (lost name)"),
            "printf": ({"en.json": {"A": "%s of %s"}, "ar.json": {"A": "%s"}}, "ar: A (lost %2)"),
            "python": ({"en.json": {"A": "%(n)d left"}, "ar.json": {"A": "باقي"}}, "ar: A (lost n)"),
            "variable beside an icu block": (
                {"en.json": {"A": "{name} has {n, plural, one {item} other {items}}"},
                 "ar.json": {"A": "لديه {n, plural, one {عنصر} other {عناصر}}"}}, "ar: A (lost name)"),
            "icu": ({"en.json": {"A": "{n, plural, one {item} other {items}}"}, "ar.json": {"A": "عناصر"}},
                    "ar: A (lost n)"),
        }
        for (name, (_, expected)), (code, report) in zip(cases.items(), run_all(files for files, _ in cases.values())):
            with self.subTest(name):
                self.assertEqual(code, 0, report)
                self.assertIn(expected, report)
                self.assertIn("check 1 lost placeholders", report)

    def test_uneven_plural_forms_are_mentioned_in_the_result(self):
        code, report = run_checker({"en.json": {"option_one": "1", "option_other": "2"}, "ar.json": {"option_other": "2"}})
        self.assertEqual(code, 0, report)
        self.assertIn("check 1 plural forms", report.splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
