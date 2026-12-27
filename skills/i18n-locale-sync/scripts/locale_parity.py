#!/usr/bin/env python3
"""
locale_parity.py - verify that every locale carries the same translations.

The bugs this catches, none of which a normal build flags:
    missing       a key one locale has and another does not (users see a raw key or a silent fallback)
    missing file  a namespace or feature file that a locale does not have at all
    empty         a key that is there with an empty value while another locale has text
    placeholder   a translation that lost a variable such as {{name}}, {name}, %{name}, %(name)s or %s. A warning only:
                  a language may say the value in words (Arabic writes "2 letters" as one word)

Usage:
    python locale_parity.py <dir>                 # all locale files found under <dir>
    python locale_parity.py en.json ar.json ...   # explicit files
    python locale_parity.py "public/i18n/*.json"  # a glob (quote it)

Supports JSON, ARB (Flutter - @-metadata keys ignored), YAML (needs PyYAML), and gettext .po.
Nested keys are flattened with dots (a.b.c, list items a.0), so nested and flat files compare correctly.

Files are compared per set: en/common.json with ar/common.json, admin/en.json with admin/ar.json, app_en.arb with
app_ar.arb. When no file name or folder holds a locale code, all files are compared as one set.

Plural forms (_zero, _one, _two, _few, _many next to _other) may differ between locales, because languages have
different forms; only _other is required everywhere. The report lists the differences, but the script does not know which
forms a language needs. In a .po file an empty msgstr is allowed for English, where gettext shows the msgid itself.

Exit code: 0 if all locales match, 1 if not or a file could not be read or matched to a locale, 2 on wrong usage.
"""
import sys
import os
import glob
import json
import re
from collections import Counter, defaultdict

# ISO 639-1. A list, not a pattern: folders such as "ui" or "js" are not languages.
LANGUAGES = set(
    "aa ab ae af ak am an ar as av ay az ba be bg bh bi bm bn bo br bs ca ce ch co cr cs cu cv cy da de dv dz ee el en "
    "eo es et eu fa ff fi fj fo fr fy ga gd gl gn gu gv ha he hi ho hr ht hu hy hz ia id ie ig ii ik io is it iu ja jv ka "
    "kg ki kj kk kl km kn ko kr ks ku kv kw ky la lb lg li ln lo lt lu lv mg mh mi mk ml mn mr ms mt my na nb nd ne ng nl "
    "nn no nr nv ny oc oj om or os pa pi pl ps pt qu rm rn ro ru rw sa sc sd se sg si sk sl sm sn so sq sr ss st su sv sw "
    "ta te tg th ti tk tl tn to tr ts tt tw ty ug uk ur uz ve vi vo wa wo xh yi yo za zh zu".split()
)
REGION = r"(?:[-_][A-Za-z]{4})?(?:[-_](?:[A-Za-z]{2}|\d{3}))?"
LOCALE_AT_END = re.compile(rf"(?:^|(?<=[._-]))([A-Za-z]{{2}}){REGION}$")
THREE_LETTER_LOCALE = re.compile(rf"[a-z]{{3}}{REGION}")

PLURAL_FORM = re.compile(r"(.*[._])(?:zero|one|two|few|many)")
ICU_ARGUMENT = re.compile(r"\{\s*(\w+)\s*,\s*(?:plural|select|selectordinal)\s*,", re.ASCII)
NAMED_PLACEHOLDER = re.compile(r"\{\s*-?\s*(\w[\w.]*)\s*[,}]|%\((\w+)\)[a-z]", re.ASCII)
PRINTF_PLACEHOLDER = re.compile(r"%(?:(\d+)\$)?[sd@]")
PO_LINE = re.compile(r'(?:(msgctxt|msgid_plural|msgid|msgstr)(?:\[\d+\])?\s+)?"(.*)"')

MAX_LISTED = 40


def flatten(node, prefix=""):
    """Map the dotted path of every translatable leaf to its text."""
    if not isinstance(node, (dict, list)):
        return {prefix: "" if node is None else str(node)}
    entries = {}
    for key, child in node.items() if isinstance(node, dict) else enumerate(node):
        # ARB metadata keys start with '@' and are not translations.
        if str(key).startswith("@"):
            continue
        entries.update(flatten(child, f"{prefix}.{key}" if prefix else str(key)))
    return entries


def po_entries(text, is_english):
    """Map every msgid (with its context) of a .po file to its translation."""
    entries = {}
    for block in re.split(r"\n\s*\n", text):
        fields = defaultdict(list)
        field = None
        for line in block.splitlines():
            match = PO_LINE.fullmatch(line.strip())
            if not match:
                continue
            if match[1]:
                field = match[1]
                fields[field].append("")
            if field:
                fields[field][-1] += match[2]
        source = "".join(fields["msgid"])
        if not source:
            continue
        translations = fields["msgstr"]
        translation = translations[-1] if translations and all(translations) else ""
        if is_english:
            translation = translation or "".join(fields["msgid_plural"]) or source
        entries[" | ".join(fields["msgctxt"] + [source])] = translation
    return entries


def load_entries(path, locale):
    """Return {key: text} for a locale file, or raise with a readable message."""
    ext = os.path.splitext(path)[1].lower()
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    if ext in (".json", ".arb"):
        return flatten(json.loads(text))

    if ext in (".yaml", ".yml"):
        try:
            import yaml  # type: ignore
        except ImportError:
            raise RuntimeError("YAML file found but PyYAML is not installed (pip install pyyaml)")
        document = yaml.safe_load(text) or {}
        # Rails-style files nest everything under the locale code; unwrap a single top-level key.
        if isinstance(document, dict) and len(document) == 1:
            only = next(iter(document.values()))
            if isinstance(only, dict):
                document = only
        return flatten(document)

    if ext == ".po":
        return po_entries(text, is_english=re.split("[-_]", locale)[0].lower() == "en")

    raise RuntimeError(f"Unsupported locale format: {ext}")


def collect_files(args):
    files = []
    for a in args:
        if os.path.isdir(a):
            for ext in ("json", "arb", "yaml", "yml", "po"):
                files += glob.glob(os.path.join(a, "**", f"*.{ext}"), recursive=True)
        else:
            files += glob.glob(a)
    return list(dict.fromkeys(files))


def reading_at(parts, i, start):
    """Read parts[i][start:] as the locale: return (file set, locale)."""
    file_set = "/".join(parts[:i] + [parts[i][:start] + "{locale}"] + parts[i + 1:])
    return file_set, parts[i][start:].replace("_", "-")


def locale_readings(path, shared_folders):
    """Every way to read a path as (file set, locale): file name first, then the nearest folder.

    The first `shared_folders` folders hold every file, so they cannot tell locales apart and are not read.
    """
    stem, ext = os.path.splitext(path)
    parts = stem.split("/")
    exact, three_letter = [], []
    for i in reversed(range(shared_folders, len(parts))):
        match = LOCALE_AT_END.search(parts[i])
        if match and match[1].lower() in LANGUAGES:
            exact.append(reading_at(parts, i, match.start()))
        elif THREE_LETTER_LOCALE.fullmatch(parts[i]):
            three_letter.append(reading_at(parts, i, 0))
    return [(file_set + ext, locale) for file_set, locale in exact or three_letter]


def group_by_set(files):
    """Return ({file set: {locale: path}}, [paths with no recognisable locale])."""
    full_paths = {path: os.path.abspath(path).replace("\\", "/") for path in files}
    shared_folders = len(os.path.commonprefix([full.split("/")[:-1] for full in full_paths.values()]))
    readings = {path: locale_readings(full, shared_folders) for path, full in full_paths.items()}
    # A path can be read in several ways (en/id.json): the reading most files share is the real one.
    popularity = Counter(file_set for options in readings.values() for file_set, _ in options)
    sets, unmatched = defaultdict(dict), []
    for path, options in readings.items():
        if options:
            file_set, locale = max(options, key=lambda option: popularity[option[0]])
            sets[file_set][locale] = path
        else:
            unmatched.append(path)
    if not sets:
        return {"all files": {path: path for path in unmatched}}, []
    return sets, unmatched


def placeholders(text):
    """Names of the variables in a message; printf arguments are numbered %1, %2, ... by position."""
    text = text.replace("%%", "")
    names = {braced or percent for braced, percent in NAMED_PLACEHOLDER.findall(text)}
    positions = enumerate(PRINTF_PLACEHOLDER.findall(text), start=1)
    return names | {f"%{explicit or position}" for position, explicit in positions}


def required_placeholders(texts):
    """Variables every translation of one key must keep."""
    # shortcut: with ICU plural/select only the argument itself is compared, because branch words in braces look like
    # variables; parse the message properly if variables inside branches get lost.
    icu_arguments = {name for text in texts for name in ICU_ARGUMENT.findall(text)}
    return icu_arguments or set().union(*map(placeholders, texts))


def optional_plural_forms(keys):
    """Plural forms that a language may lack: those with an 'other' form beside them."""
    matches = ((key, PLURAL_FORM.fullmatch(key)) for key in keys)
    return {key for key, match in matches if match and match[1] + "other" in keys}


def find_problems(entries_by_locale, all_keys, plural_forms):
    """Return {locale: [missing and empty keys]}."""
    with_text = {key for entries in entries_by_locale.values() for key, text in entries.items() if text.strip()}
    problems = {}
    for locale, entries in entries_by_locale.items():
        missing = sorted(all_keys - plural_forms - entries.keys())
        empty = sorted(key for key in entries if key in with_text and not entries[key].strip())
        problems[locale] = [f"missing: {key}" for key in missing] + [f"empty: {key}" for key in empty]
    return problems


def find_lost_placeholders(entries_by_locale, keys):
    """Return one line per translation that lacks a variable another locale has."""
    lines = []
    for key in sorted(keys):
        texts = {locale: entries[key] for locale, entries in entries_by_locale.items() if entries.get(key, "").strip()}
        required = required_placeholders(texts.values())
        for locale, text in texts.items():
            lost = sorted(required - placeholders(text))
            if lost:
                lines.append(f"{locale}: {key} (lost {', '.join(lost)})")
    return lines


def print_limited(lines):
    for line in lines[:MAX_LISTED]:
        print(f"      {line}")
    if len(lines) > MAX_LISTED:
        print(f"      ... and {len(lines) - MAX_LISTED} more")


def report_set(file_set, paths, entries, locales):
    """Print the comparison of one file set; return (number of problems, number of lost placeholders)."""
    entries_by_locale = {locale: entries[path] for locale, path in sorted(paths.items())}
    all_keys = set().union(*entries_by_locale.values())
    plural_forms = optional_plural_forms(all_keys)
    problems = find_problems(entries_by_locale, all_keys, plural_forms)
    print(file_set)
    for locale in locales:
        if locale not in paths:
            print(f"  [X] missing file for {locale}")
            continue
        status = f"[X] {len(problems[locale])} problems" if problems[locale] else "[OK] in sync"
        print(f"  {status:<16} {paths[locale]}")
        print_limited(problems[locale])

    lost = find_lost_placeholders(entries_by_locale, all_keys - plural_forms)
    if lost:
        print("  [!] placeholder lost; correct only if the text says the value in words:")
        print_limited(lost)
    uneven = sorted(k for k in plural_forms if any(k not in entries for entries in entries_by_locale.values()))
    if uneven:
        print("  Note: plural forms only some locales have; check that each language has the forms it needs:")
        print_limited(uneven)
    return sum(map(len, problems.values())) + len(set(locales) - set(paths)), len(lost)


def load_all(sets):
    """Return ({path: entries}, [(path, error message)])."""
    entries, errors = {}, []
    for paths in sets.values():
        for locale, path in paths.items():
            try:
                entries[path] = load_entries(path, locale)
            except Exception as e:  # noqa: BLE001 - report, don't crash the whole run
                errors.append((path, str(e)))
    return entries, errors


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)

    files = collect_files(sys.argv[1:])
    sets, unmatched = group_by_set(files)
    locales = sorted({locale for paths in sets.values() for locale in paths})
    if len(locales) < 2:
        print(f"Need at least 2 locales to compare; found {len(locales)} in {len(files)} files.")
        sys.exit(2)

    entries, errors = load_all(sets)
    if errors:
        print("PARSE ERRORS (fix these first; nothing was compared):")
        for path, msg in errors:
            print(f"  [X] {path}: {msg}")
        sys.exit(1)

    print(f"Comparing {len(locales)} locales in {len(files)} files.\n")
    counts = [report_set(file_set, sets[file_set], entries, locales) for file_set in sorted(sets)]
    problem_count, lost_count = map(sum, zip(*counts))
    if unmatched:
        print("NOT COMPARED: no locale code in the file or folder name (pass the locale files explicitly):")
        print_limited(unmatched)

    print()
    if problem_count or unmatched:
        print("RESULT: locales are OUT OF SYNC - fix the problems above.")
        sys.exit(1)
    to_check = f"; check {lost_count} lost placeholders above" if lost_count else ""
    print(f"RESULT: all locales in sync - 0 problems{to_check}.")


if __name__ == "__main__":
    main()
