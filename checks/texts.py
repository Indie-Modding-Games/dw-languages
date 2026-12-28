#!/usr/bin/env python3
"""Checks the texts: python3 checks/texts.py [folder with packs/]. Prints every problem and exits with 1 if there is one.

Every file is valid YAML without repeated keys. Every language of the interface has exactly English's keys, with the
same {placeholders}. Every translation of the story has its pack.yaml and only its own language's texts.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

PLACEHOLDER = re.compile(r"\{[a-z_0-9]+\}")


class Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    """The safe loader (the fast one when it is there) that refuses a key written twice."""


def mapping(loader: Loader, node: yaml.MappingNode) -> dict:
    seen = set()
    for key, _ in node.value:
        if key.value in seen:
            raise yaml.constructor.ConstructorError(None, None, f"repeated key {key.value}", key.start_mark)
        seen.add(key.value)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=True)


Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)


def flat(value: object, prefix: str) -> dict[str, object]:
    if not isinstance(value, dict):
        return {prefix: value}
    return {key: text for name, child in value.items() for key, text in flat(child, f"{prefix}.{name}").items()}


def problems(root: Path) -> list[str]:
    found = []
    files = {}
    for path in sorted(root.glob("packs/**/*.yaml")):
        try:
            files[path] = yaml.load(path.read_text(encoding="utf-8"), Loader=Loader)
        except yaml.YAMLError as error:
            found.append(f"{path.relative_to(root)}: {error}")

    def texts(folder: Path) -> dict[str, object]:
        return {k: v for path, data in files.items() if path.parent == folder for k, v in flat(data or {}, path.stem).items()}

    languages = {path.name for path in root.glob("packs/game_texts/localization/*")}
    for kind in ("localization", "text"):
        folder = root / "packs/game_texts" / kind
        english = texts(folder / "en")
        if not english:
            found.append(f"{folder.relative_to(root)}: no English texts")
        for language in sorted(languages):
            own = texts(folder / language)
            where = f"{kind}/{language}"
            found += [f"{where}: {key} is missing" for key in sorted(english.keys() - own.keys())]
            found += [f"{where}: {key} is not in English" for key in sorted(own.keys() - english.keys())]
            for key in sorted(english.keys() & own.keys()):
                expected, actual = (sorted(set(PLACEHOLDER.findall(str(t[key])))) for t in (english, own))
                if expected != actual:
                    found.append(f"{where}: {key} has {actual}, English has {expected}")

    for language in sorted(languages - {"en"}):
        pack = root / f"packs/{language}-translation"
        if not (pack / "pack.yaml").is_file():
            found.append(f"packs/{language}-translation: no pack.yaml")
        for folder in (pack / "text", pack / "signs"):
            found += [f"{p.relative_to(root)}: not {language}" for p in folder.glob("*") if p.name != language]
    return found


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    found = problems(root)
    print("\n".join(found) or "All the texts are right.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
