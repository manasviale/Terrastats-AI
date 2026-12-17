import json
import sys
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parents[2] / "static" / "i18n" / "locales"
EXPECTED_LANGS = [
    "en",
    "as",
    "bn",
    "brx",
    "doi",
    "gom",
    "gu",
    "hi",
    "kn",
    "ks",
    "mai",
    "ml",
    "mni",
    "mr",
    "ne",
    "or",
    "pa",
    "sa",
    "sat",
    "sd",
    "ta",
    "te",
]


def flatten_keys(data: dict, prefix: str = "") -> set[str]:
    keys: set[str] = set()
    for k, v in data.items():
        full = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            keys |= flatten_keys(v, full)
        else:
            keys.add(full)
    return keys


def main() -> int:
    base_path = LOCALES_DIR / "en.json"
    base_keys = flatten_keys(json.loads(base_path.read_text(encoding="utf-8")))
    errors: list[str] = []

    for lang in EXPECTED_LANGS:
        path = LOCALES_DIR / f"{lang}.json"
        if not path.exists():
            errors.append(f"Missing locale file: {path}")
            continue
        keys = flatten_keys(json.loads(path.read_text(encoding="utf-8")))
        missing = base_keys - keys
        extra = keys - base_keys
        if missing:
            errors.append(f"{lang}.json missing keys: {sorted(missing)}")
        if extra:
            errors.append(f"{lang}.json extra keys: {sorted(extra)}")

    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1

    print(
        f"OK: All {len(EXPECTED_LANGS)} locale files have identical key sets "
        f"({len(base_keys)} keys)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
