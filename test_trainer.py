"""Check the vocabulary logic and the same menu learners use."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main
from trainer import (
    is_correct,
    make_round,
    normalize,
    plain_pinyin,
)
from vocabulary import Vocabulary, load_config


class TrainerTests(unittest.TestCase):
    """Use small example word lists and temporary configuration files."""

    def test_optional_tones(self) -> None:
        """Accept accents on any subset of syllables and reject other words."""
        apple = {"english": "apple", "pinyin": "píng guǒ"}
        for answer in ("píng guǒ", "ping guǒ", "píng guo", " PINGGUO "):
            self.assertTrue(is_correct(apple, answer, "pinyin"))
        for answer in ("apple", "苹果", "ping gou", ""):
            self.assertFalse(is_correct(apple, answer, "pinyin"))

        self.assertTrue(is_correct(apple, " APPLE ", "english"))
        self.assertFalse(is_correct(apple, apple["pinyin"], "english"))
        self.assertEqual(normalize("guo\u030c"), "guo")
        self.assertEqual(plain_pinyin("lǜ"), "lü")

    def test_round_selection(self) -> None:
        """Keep a seed reproducible and handle word lists smaller than a round."""
        words = [str(i) for i in range(8)]
        first = make_round(words, 27)
        self.assertEqual(first, make_round(words, 27))
        self.assertEqual(len(first), 50)
        self.assertTrue(set(first) <= set(words))

        vocab = load_config(Path(main.__file__).with_name("config.json"))
        vocab.active = "cumulative"
        self.assertEqual(len(make_round(vocab.words(), 27)), 50)

        self.assertEqual(make_round(words[:1], 27), words[:1] * 50)
        self.assertEqual(make_round([], 27), [])

    def test_restart_after_second_word(self) -> None:
        """A miss resets the position and replays the original sequence."""
        current_list = ["cat", "dog"]
        vocab = Vocabulary("animals", "pinyin", "english", {"animals": current_list}, {
            "cat": {"english": "cat", "pinyin": "mao"},
            "dog": {"english": "dog", "pinyin": "gou"},
        })
        answers = ["cat", "wrong", "cat", "dog"]

        with patch("builtins.input", side_effect=answers) as inputs, redirect_stdout(io.StringIO()):
            main.play_round(current_list, vocab)

        self.assertEqual([call.args[0] for call in inputs.call_args_list],
                         ["1/2  mao > ", "2/2  gou > "] * 2)

    def test_config_selection_and_extra_language(self) -> None:
        """Switch lists, reopen the file, and practice a third language."""
        cat = {"english": "cat", "french": "chat", "spanish": "gato"}
        config = {
            "settings": {"active": "animals", "languages": list(cat),
                         "prompt": "french", "answer": "spanish"},
            "lists": {"animals": {"cat": cat}, "review": {"cat": cat}},
        }

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            path = folder / "config.json"
            path.write_text(json.dumps(config), encoding="utf-8")

            with (
                patch.object(main, "__file__", str(folder / "main.py")),
                patch("builtins.input", side_effect=["list cumulative", "start"] + ["gato"] * 50 + ["quit"]) as inputs,
                redirect_stdout(io.StringIO()) as output,
            ):
                main.main()
            self.assertIn("50/50  chat > ", [call.args[0] for call in inputs.call_args_list])
            self.assertIn("100%", output.getvalue())

            saved = json.loads(path.read_text(encoding="utf-8"))
            config["settings"]["active"] = "cumulative"
            self.assertEqual(saved, config)

            saved["lists"]["foods"] = {"pear": {"english": "pear", "french": "poire", "spanish": "pera"}}
            path.write_text(json.dumps(saved), encoding="utf-8")
            reopened = load_config(path)
            self.assertEqual(reopened.active, "cumulative")
            self.assertEqual(reopened.words(), ["cat", "pear"])

    def test_menu_replay_and_reseed(self) -> None:
        """Replay identical prompts and generate a round only on explicit reset."""
        words = ["cat"]
        commands = ["start", "cat", "reset", "cat", "reseed", ""]
        commands += ["cat"] * 50 + ["reverse", ""] + ["mao"] * 50
        commands.extend(["reseed", "reset", "quit"])
        output = io.StringIO()

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "config.json").write_text(
                json.dumps({
                    "settings": {"languages": ["english", "pinyin"], "prompt": "pinyin",
                                 "answer": "english", "active": "animals"},
                    "lists": {"animals": {"cat": {"english": "cat", "pinyin": "m\u0101o"}}},
                }),
                encoding="utf-8",
            )

            with (
                patch.object(main, "__file__", str(folder / "main.py")),
                patch("builtins.input", side_effect=commands) as inputs,
                patch.object(main, "reseed_round", wraps=main.reseed_round) as reseeds,
                redirect_stdout(output),
            ):
                main.main()

            prompts = [call.args[0] for call in inputs.call_args_list
                       if call.args[0].startswith("1/50 ")]
            self.assertEqual(prompts, ["1/50  māo > "] * 4 + ["1/50  cat > "])
            saved = int((folder / "seed.txt").read_text(encoding="utf-8"))
            seeds = [call.args[1] for call in reseeds.call_args_list]
            self.assertEqual(reseeds.call_count, 4)
            self.assertEqual(len({*seeds, saved}), 5)

            with (
                patch.object(main, "__file__", str(folder / "main.py")),
                patch("builtins.input", return_value="quit"),
                patch.object(main, "make_round", wraps=make_round) as reopened,
                redirect_stdout(output),
            ):
                main.main()
            reopened.assert_called_once_with(words, saved)
            self.assertFalse((folder / "progress.json").exists())

        self.assertIn("Answer: cat", output.getvalue())
        self.assertIn("Round ended at 0/50", output.getvalue())
        self.assertEqual(output.getvalue().count("50/50 (100%)"), 2)
