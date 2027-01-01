import random

# A list holding the 7 stages of the Hangman drawing (index 0 to index 6).
HANGMAN_STAGES = [
    # Stage 0: 0 mistakes (empty gallows)
    r"""
  +---+
  |   |
      |
      |
      |
      |
=========
""",
    # Stage 1: 1 mistake (head added)
    r"""
  +---+
  |   |
  O   |
      |
      |
      |
=========
""",
    # Stage 2: 2 mistakes (body added)
    r"""
  +---+
  |   |
  O   |
  |   |
      |
      |
=========
""",
    # Stage 3: 3 mistakes (left arm added)
    r"""
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========
""",
    # Stage 4: 4 mistakes (both arms added)
    r"""
  +---+
  |   |
  O   |
 /|\  |
      |
      |
=========
""",
    # Stage 5: 5 mistakes (left leg added)
    r"""
  +---+
  |   |
  O   |
 /|\  |
 /    |
      |
=========
""",
    # Stage 6: 6 mistakes (complete Hangman)
    r"""
  +---+
  |   |
  O   |
 /|\  |
 / \  |
      |
=========
""",
]

# A list of 20 simple English words to choose from.
WORDS = [
    "apple", "chair", "bread", "plant", "cloud",
    "smile", "water", "music", "table", "house",
    "river", "green", "happy", "pencil", "bridge",
    "garden", "window", "planet", "guitar", "school",
]


def get_player_guess(guessed_letters):
    """Ask the player for one valid, new English letter."""
    while True:
        # Read input, remove extra spaces, and convert it to lowercase.
        guess = input("Guess a letter: ").strip().lower()

        # Make sure the input is exactly one English letter (a to z).
        if len(guess) != 1 or guess not in "abcdefghijklmnopqrstuvwxyz":
            print("Invalid input! Please enter exactly one English letter (a-z).")
            continue

        # Check if the player already guessed this letter.
        if guess in guessed_letters:
            print(f"You already guessed '{guess}'. No attempt lost — try another letter.")
            continue

        # Save the valid new letter and return it.
        guessed_letters.add(guess)
        return guess


def ask_play_again():
    """Ask whether the player wants another round and validate the answer."""
    while True:
        answer = input("Do you want to play again? (yes/no): ").strip().lower()
        if answer in ("yes", "no"):
            return answer == "yes"
        print("Invalid input! Please type 'yes' or 'no'.")


# --- Main Game Loop ---
print("Welcome to Hangman! Guess the secret word one letter at a time.")

while True:
    # Start (or reset) the game values for a fresh round.
    secret_word = random.choice(WORDS).lower()
    guessed_letters = set()
    max_attempts = 6
    mistakes = 0

    while mistakes < max_attempts:
        # Show the Hangman drawing for the current number of mistakes.
        print(HANGMAN_STAGES[mistakes])

        # Build the word display: show guessed letters and "_" for hidden ones.
        display_letters = []
        for letter in secret_word:
            if letter in guessed_letters:
                display_letters.append(letter)
            else:
                display_letters.append("_")
        print("Word:", " ".join(display_letters))

        # Show previously guessed letters in alphabetical order.
        if guessed_letters:
            print("Guessed letters:", ", ".join(sorted(guessed_letters)))
        else:
            print("Guessed letters: None yet")

        # Show how many wrong guesses are left.
        remaining_attempts = max_attempts - mistakes
        print(f"Remaining attempts: {remaining_attempts}")

        # Win check: if no underscores remain, every letter has been guessed.
        if "_" not in display_letters:
            print(f"\nCongratulations! You won! The word was '{secret_word}'.")
            break

        # Ask the player for a valid, new letter.
        guess = get_player_guess(guessed_letters)

        # Check if the guessed letter is in the secret word.
        if guess in secret_word:
            print(f"Good job! '{guess}' is in the word.")
        else:
            mistakes += 1
            print(f"Sorry, '{guess}' is not in the word.")

    # Loss check: if the loop ended because mistakes reached max_attempts.
    if mistakes == max_attempts:
        print(HANGMAN_STAGES[mistakes])
        print(f"\nGame over! You lost. The secret word was '{secret_word}'.")

    # Ask whether to replay or exit the program.
    if not ask_play_again():
        print("Thanks for playing Hangman!")
        break

    print("\nStarting a new game!")
