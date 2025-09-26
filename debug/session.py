import logging

from game.game import Game
from resolvers.base import IResolver


logger = logging.getLogger("session")


class Session:
    """
    Проиграть игровую сессию с конкретным решателем
    """
    def __init__(
        self,
        resolver: IResolver,
        game: Game | None = None,
    ):
        self.resolver = resolver
        self.game = game
        if game is None:
            self.game = Game()

    def play(self):
        logger.debug("Запуск игры. Загаданное слово %s", self.game.word)
        for attempt_id in range(6):
            self.attempt(attempt_id)

    def attempt(self, attempt_id: int):
        resolver_response = self.resolver.resolve()
        attempt_word = resolver_response.next_word
        logger.debug("Попытка слова %s", attempt_word)
        game_response = self.game.make_try(attempt_word)
        self.resolver.apply_response(game_response)
