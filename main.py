"""Process input and output cycle for vocab trainer."""

from pathlib import Path

from trainer import (
    is_correct,
    load_seed,
    make_round,
    reseed_round,
)
from vocabulary import Vocabulary, load_config, select_list

EXIT_COMMANDS = "exit end quit x"  #I should probably stop doing stuff like this at some point but its engrained into me at this point


def read_input(prompt: str) -> str:
    """Read a response and leave blank space to keep things readable for the user!"""
    response = input(prompt)
    print("\n" * 8, end="")
    return response


def play_round(current_list: list[str], vocab: Vocabulary) -> bool:
    """Play the round, return True if the learner requests a new seed."""
    score = 0

    while score < len(current_list):
        key = current_list[score]
        word = vocab.translations[key]
        prompt = word[vocab.prompt]
        translation = word[vocab.answer]

        position = str(score + 1) + "/" + str(len(current_list))
        answer = read_input(position + "  " + prompt + " > ")
        command = answer.strip().lower()
        if command in ("reset", "reseed"):
            return True
        if command in EXIT_COMMANDS.split(" ") or command == "/menu":
            return False

        if is_correct(word, answer, vocab.answer):
            score += 1
        else:
            print("Answer: " + translation)
            print("Round ended at " + str(score) + "/" + str(len(current_list)) + ". Restarting from word 1.")
            score = 0

    print(f"Round score: {score}/{len(current_list)} ({score / len(current_list):.0%})")  #only f string in the entire program.... frick f strings (this is for I15)
    return False


def main() -> None: #def main NUNYA.... sorry im losing it
    """Load local files and run the practice menu."""
    folder = Path(__file__).resolve().parent
    config_path = folder / "config.json"
    vocab = load_config(config_path)

    seed_path = folder / "seed.txt"
    seed = load_seed(seed_path)
    current_list = make_round(vocab.words(), seed)

    print('Type "start" to begin playing, or type "cmds" for a full list of options/commands.')
    while True:  #bad practice but they are just so convenient for command line loops.....
        command = read_input("> ").strip().lower()

        if command in ("", "practice", "start"):
            while play_round(current_list, vocab):
                seed, current_list = reseed_round(vocab.words(), seed, seed_path)
        elif command in ("cmds", "commands"):
            print(
                "start / practice - play the current round\n"
                "switch - switch translation direction\n"
                "lists - show vocabulary lists and the current selection\n"
                "list NAME - switch to a list and save your selection\n"
                "reseed / reset - swaps seed for a new one\n"
                "cmds / commands - shows you this list!\n"
                "exit / end / quit / x  - return to the menu if during a round, otherwise terminate program"
            )
        elif command == "switch":
            vocab.prompt, vocab.answer = vocab.answer, vocab.prompt
            print("Translate from " + vocab.prompt + " to " + vocab.answer + ".")
        elif command == "lists":
            print("Current list: " + vocab.active)
            print(", ".join([*vocab.lists, "cumulative"]))
        elif command.startswith("list "):
            name = command[5:].strip()
            if name not in vocab.lists and name != "cumulative":
                print("Unknown vocabulary list: " + name)
                continue

            select_list(config_path, vocab, name)
            current_list = make_round(vocab.words(), seed)
            print("Selected " + name + " (" + str(len(current_list)) + " words this round).")
        elif command in ("reseed", "reset"):
            seed, current_list = reseed_round(vocab.words(), seed, seed_path)
            print("New practice round ready.")
        elif command in EXIT_COMMANDS.split(" "):
            return
        else:
            print('Type "start" to begin playing, or type "cmds" for a full list of options/commands.')


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:  #sometimes users like to delete files
        print("Could not use the trainer's data files: " + str(error))
