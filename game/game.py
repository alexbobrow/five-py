from collections import Counter
from random import choice

from common.models import GameResponse, GameResponseLetter, Presence
from common.utils import load_words


class Game:
    class Win(Exception):
        ...

    class Lose(Exception):
        def __init__(self, game_response: GameResponse):
            self.game_response = game_response

    class NoWordError(Exception):
        ...

    class WordValidationError(Exception):
        ...

    class GameEndedError(Exception):
        ...

    def __init__(self, words: list[str] | None = None, word: str | None = None):
        if words:
            self.words = words
        else:
            self.words = load_words()
        if word:
            self.word = word
        else:
            self.word = choice(self.words)

        self.tries = 0
        self.ended = False

    def generate_game_response(self, word: str) -> GameResponse:
        letters = [None] * 5
        counter = Counter(self.word)

        for i in range(0, 5):
            if word[i] == self.word[i]:
                letters[i] = GameResponseLetter(letter=word[i], presence=Presence.EXACT)
                counter[word[i]] -= 1

        for i in range(0, 5):
            if letters[i] is not None:
                continue
            if counter[word[i]] > 0:
                presence = Presence.CONTAINS
                counter[word[i]] -= 1
            else:
                presence = Presence.MISSING
            letters[i] = GameResponseLetter(letter=word[i], presence=presence)

        return GameResponse(letters=letters)


    def make_try(self, word: str) -> GameResponse:
        if self.ended:
            raise self.GameEndedError()

        if len(word) != 5:
            raise self.WordValidationError()

        if word not in self.words:
            raise self.NoWordError()

        if word == self.word:
            raise self.Win()

        game_response = self.generate_game_response(word=word)

        self.tries += 1
        if self.tries == 6:
            self.ended = True
            raise self.Lose(game_response=game_response)

        return game_response
