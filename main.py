# Task 2 - Guess the Number (Backend)

import random

DIFFICULTIES = {
    "Easy (1–50)": (1, 50),
    "Medium (1–100)": (1, 100),
    "Hard (1–500)": (1, 500),
}

class GuessNumberGame:
    def __init__(self, low=1, high=100):
        self.low = low
        self.high = high
        self.reset_game(low, high)

    def reset_game(self, low=None, high=None):
        if low is not None and high is not None:
            self.low = low
            self.high = high
        self.secret_number = random.randint(self.low, self.high)
        self.attempts = 0
        self.min_hint = self.low
        self.max_hint = self.high

    def check_guess(self, guess: int):
        """Returns a dict with keys:
           - status: 'low' | 'high' | 'correct' | 'out_of_range'
           - message: str
           - attempts: int
           - diff: int (abs difference)
           - range_hint: (min_hint, max_hint)
        """
        if guess < self.low or guess > self.high:
            return {
                "status": "out_of_range",
                "message": f"Enter a number between {self.low} and {self.high}.",
                "attempts": self.attempts,
                "diff": None,
                "range_hint": (self.min_hint, self.max_hint),
            }

        self.attempts += 1
        diff = abs(guess - self.secret_number)

        if guess < self.secret_number:
            # update min bound
            if guess + 1 > self.min_hint:
                self.min_hint = guess + 1
            return {
                "status": "low",
                "message": "Too low! Try a bigger number.",
                "attempts": self.attempts,
                "diff": diff,
                "range_hint": (self.min_hint, self.max_hint),
            }
        elif guess > self.secret_number:
            # update max bound
            if guess - 1 < self.max_hint:
                self.max_hint = guess - 1
            return {
                "status": "high",
                "message": "Too high! Try a smaller number.",
                "attempts": self.attempts,
                "diff": diff,
                "range_hint": (self.min_hint, self.max_hint),
            }
        else:
            return {
                "status": "correct",
                "message": f"Correct! You guessed it in {self.attempts} attempts.",
                "attempts": self.attempts,
                "diff": 0,
                "range_hint": (self.min_hint, self.max_hint),
            }
