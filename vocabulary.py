"""Read the trainer's editable JSON vocabulary file."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Vocabulary:
    """Settings and named lists loaded from config.json."""

    active: str
    prompt: str
    answer: str
    lists: dict[str, list[str]]
    translations: dict[str, dict[str, str]]

    def words(self) -> list[str]:
        """Merge entries by ID for cumulative practice, retaining file order."""
        if self.active != "cumulative":
            return self.lists[self.active]
        return list(self.translations)


def load_config(path: Path) -> Vocabulary:
    """Load language settings and named word lists from JSON."""
    with path.open(encoding="utf-8-sig") as source:
        data = json.load(source)

    try:
        settings = data["settings"]
        languages = settings["languages"]
        prompt, answer = settings["prompt"], settings["answer"]
        active = settings["active"]
        groups = data["lists"]
    except (KeyError, TypeError) as error:
        raise ValueError("Missing settings or lists in config.json.") from error

    if prompt not in languages or answer not in languages:
        raise ValueError("Choose the prompt and answer from the configured languages.")
    if prompt == answer:
        raise ValueError("Choose different prompt and answer languages.")

    if not groups:
        raise ValueError("Add at least one vocabulary list to config.json.")  #free me from my eternal torment
    if active not in [*groups, "cumulative"]:
        raise ValueError("Choose an existing vocabulary list or cumulative.")

    lists = {}
    known = {}
    for name, entries in groups.items():
        if not entries:
            raise ValueError("Add vocabulary to " + name + ".")

        for key, word in entries.items():
            if not word.get(prompt) or not word.get(answer):
                raise ValueError(name + "/" + key + " needs both quiz translations.")
            if key in known and known[key] != word:
                raise ValueError("Conflicting translations for " + key + " in " + name + ".")
            known[key] = word
        lists[name] = list(entries)

    return Vocabulary(active, prompt, answer, lists, known)


def select_list(path: Path, vocabulary: Vocabulary, name: str) -> None:  #i genuinely despise json
    """Update the saved selection while preserving the other JSON settings."""
    with path.open(encoding="utf-8-sig") as source:
        data = json.load(source)
    if name != "cumulative" and (name not in vocabulary.lists or name not in data["lists"]):
        raise ValueError("Unknown vocabulary list: " + name)

    data["settings"]["active"] = name
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as target:
        json.dump(data, target, ensure_ascii=False, indent=2)
        target.write("\n")
    temporary.replace(path)
    vocabulary.active = name
