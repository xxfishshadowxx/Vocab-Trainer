"""Practice ten Mandarin animal names in repeatable 50-word rounds."""

import random
from pathlib import Path

EXIT_COMMANDS = "exit end quit x"
ANIMALS = {
    "māo": "cat",
    "gǒu": "dog",
    "tù zi": "rabbit",
    "mǎ": "horse",
    "niú": "cow",
    "mián yáng": "sheep",
    "zhū": "pig",
    "niǎo": "bird",
    "yú": "fish",
    "yā": "duck",
}


def read_input(prompt: str) -> str:
    """Leave some space between prompts after the user types."""
    answer = input(prompt)
    print("\n" * 8, end="")
    return answer.strip().lower()


def main() -> None:
    """Run the menu and quiz using the same word order until reset."""
    seed_file = Path(__file__).with_name("seed.txt")
    seed = int(seed_file.read_text()) if seed_file.exists() else 149
    current_list = random.Random(seed).choices(list(ANIMALS), k=50)
    playing = False
    score = 0

    print('Type "start" to begin playing, or type "cmds" for a full list of options/commands.')
    while True:
        if playing:
            word = current_list[score]
            command = read_input(str(score + 1) + "/50  " + word + " > ")
        else:
            command = read_input("> ")

        if command in EXIT_COMMANDS.split(" "):
            if not playing:
                return
            playing = False
        elif command in ("reseed", "reset"):
            seed += random.randrange(1, 2**64)
            seed_file.write_text(str(seed) + "\n")
            current_list = random.Random(seed).choices(list(ANIMALS), k=50)
            score = 0
            if not playing:
                print("New practice round ready.")
        elif playing:
            if command == ANIMALS[word]:
                score += 1
                if score == len(current_list):
                    print(f"Round score: {score}/{len(current_list)} ({score / len(current_list):.0%})")
                    playing = False
            else:
                print("Answer: " + ANIMALS[word])
                print("Round ended at " + str(score) + "/50. Restarting from word 1.")
                score = 0
        elif command in ("", "start", "practice"):
            score = 0
            playing = True
        elif command in ("cmds", "commands"):
            print("start / practice - play the current round\n"
                  "reset / reseed - choose a new word order\n"
                  "exit / end / quit / x - leave the round or exit from the menu")
        else:
            print('Unknown command. Type "cmds" for help.')


if __name__ == "__main__":
    main()
