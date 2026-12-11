"""Vocabulary and scoring functions for Mandarin and English practice."""

import random
import unicodedata
from pathlib import Path
from tempfile import NamedTemporaryFile

Word = dict[str, str]


def save_seed(path: Path, seed: int) -> None:
    """Replace the seed file once the new seed has been written."""
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temporary = Path(temp.name)

    try:
        temporary.write_text(str(seed) + "\n", encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def load_seed(path: Path) -> int:
    """Read the saved seed, creating the starter seed if needed."""
    try:
        return int(path.read_text(encoding="utf-8-sig").strip())
    except FileNotFoundError:
        save_seed(path, 149)
        return 149


def make_round(words: list[str], seed: int, size: int = 50) -> list[str]:
    """Draw each prompt independently from the list using the saved seed."""
    if not words:
        return []

    return random.Random(seed).choices(words, k=size)


def reseed_round(words: list[str], seed: int, path: Path) -> tuple[int, list[str]]:
    """Save a new seed and draw a round for the current vocabulary list."""
    seed += random.randrange(1, 2**64)
    save_seed(path, seed)
    return seed, make_round(words, seed)


def normalize(answer: str) -> str:
    """Ignore spacing, case, and tone marks when comparing pinyin."""
    return "".join(plain_pinyin(answer).casefold().split())


def plain_pinyin(pinyin: str) -> str:
    """Remove the four pinyin tone marks while preserving the dots on ü."""
    tones = "\u0304\u0301\u030c\u0300"
    letters = unicodedata.normalize("NFD", pinyin)
    return unicodedata.normalize("NFC", "".join(c for c in letters if c not in tones))


def is_correct(word: Word, answer: str, language: str) -> bool:
    """Compare translations, allowing optional tones in the pinyin column."""
    expected = word[language]
    if language.casefold() == "pinyin":
        return normalize(answer) == normalize(expected)
    return answer.strip().casefold() == expected.casefold()
