import os
import random

MAX_MISTAKES = 6

# Used if no words.txt file is found next to this script
DEFAULT_WORDS = [
    "python", "keyboard", "function", "variable", "program",
    "computer", "library", "console", "algorithm", "monitor",
]

# ASCII gallows art: index = number of wrong guesses (0 to 6)
GALLOWS = [
    r"""
       +---+
       |   |
           |
           |
           |
           |
    =========""",
    r"""
       +---+
       |   |
       O   |
           |
           |
           |
    =========""",
    r"""
       +---+
       |   |
       O   |
       |   |
           |
           |
    =========""",
    r"""
       +---+
       |   |
       O   |
      /|   |
           |
           |
    =========""",
    r"""
       +---+
       |   |
       O   |
      /|\  |
           |
           |
    =========""",
    r"""
       +---+
       |   |
       O   |
      /|\  |
      /    |
           |
    =========""",
    r"""
       +---+
       |   |
       O   |
      /|\  |
      / \  |
           |
    =========""",
]


def load_words(filename="words.txt"):
    """Use words.txt (if it sits next to this script), otherwise the built-in list."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            words = [w for w in (line.strip().lower() for line in f)
                     if w.isalpha() and len(w) >= 3]
        if words:
            return words
    return DEFAULT_WORDS


def masked_word(secret, guessed):
    """Show guessed letters and underscores for the rest, e.g. '_ A _ H E O N'."""
    return " ".join(ch if ch in guessed else "_" for ch in secret)


def get_letter(guessed):
    """Ask for a single letter. Invalid input and repeated letters are not penalized."""
    while True:
        guess = input("Guess a letter: ").strip().lower()
        if len(guess) != 1 or not guess.isalpha():
            print("Please enter a single letter.")
        elif guess in guessed:
            print("You already guessed that letter. No penalty!")
        else:
            return guess


def show_result(won, secret):
    print("\n" + "*" * 40)
    if won:
        print("  VICTORY! You guessed the word:", secret.upper())
    else:
        print("  DEFEAT! The word was:", secret.upper())
    print("*" * 40)


def play_round(secret):
    """Play one game. Returns True if the player wins, False if they lose."""
    guessed = set()  # every letter tried
    wrong = set()    # only the incorrect letters

    while True:
        mistakes = len(wrong)
        print(GALLOWS[mistakes])
        print(f"\nWord: {masked_word(secret, guessed)}")
        print(f"Wrong guesses ({mistakes}/{MAX_MISTAKES}): "
              f"{' '.join(sorted(wrong)) or 'none'}\n")

        if all(ch in guessed for ch in secret):
            return True
        if mistakes >= MAX_MISTAKES:
            return False

        letter = get_letter(guessed)
        guessed.add(letter)
        if letter in secret:
            print("Nice, that letter is in the word!\n")
        else:
            wrong.add(letter)
            print("Sorry, that letter is not in the word.\n")


def main():
    print("=" * 40)
    print("           WELCOME TO HANGMAN")
    print("=" * 40)
    words = load_words()

    while True:
        secret = random.choice(words)
        won = play_round(secret)
        show_result(won, secret)

        again = input("\nPlay again? (y/n): ").strip().lower()
        if again != "y":
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
