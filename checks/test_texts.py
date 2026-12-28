"""python3 -m unittest discover checks: what texts.py must refuse."""

import tempfile
import unittest
from pathlib import Path

from texts import problems


class Texts(unittest.TestCase):
    def found(self, **files: str) -> str:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            texts = {"en": 'hello: "Hi {name}"\n', "es": 'hello: "Hola {name}"\n', **files}
            for language, text in texts.items():
                for kind in ("localization", "text"):
                    path = root / "packs/game_texts" / kind / language / "menu.yaml"
                    path.parent.mkdir(parents=True)
                    path.write_text(text, encoding="utf-8")
            pack = root / "packs/es-translation/pack.yaml"
            pack.parent.mkdir(parents=True)
            pack.write_text("id: es_translation\n", encoding="utf-8")
            return "\n".join(problems(root))

    def test_right_texts_pass(self) -> None:
        self.assertEqual(self.found(), "")

    def test_a_missing_and_an_unknown_key(self) -> None:
        found = self.found(es='other: "Hola"\n')
        self.assertIn("menu.hello is missing", found)
        self.assertIn("menu.other is not in English", found)

    def test_a_changed_placeholder(self) -> None:
        self.assertIn("menu.hello has ['{nombre}']", self.found(es='hello: "Hola {nombre}"\n'))

    def test_a_repeated_key(self) -> None:
        self.assertIn("repeated key hello", self.found(es='hello: "Hola {name}"\nhello: "Hola"\n'))


if __name__ == "__main__":
    unittest.main()
