import logging
import time
from datetime import datetime

from common.utils import load_words
from debug.session import Session
from game.game import Game
from resolvers.base import IResolver


logger = logging.getLogger('tester')


class Tester:
    """
    Запустить игру для каждого слова с конкретным решателем, подсчитывая процент отгадываний
    """
    def __init__(
        self,
        resolver: IResolver,
        words: list[str] | None = None,
    ):
        self.resolver = resolver
        self.words = words
        if words is None:
            self.words = load_words()
        self.win_count = 0
        self.lose_words = []
        self.attempts_log = [0] * 6

    def test_word(self, word: str) -> None:
        game = Game(word=word)
        session = Session(
            resolver=self.resolver,
            game=game,
        )
        start_time = time.time()
        try:
            session.play()
        except Game.Win:
            self.win_count += 1
            self.attempts_log[game.tries] += 1
        except Game.Lose:
            self.lose_words.append(word)
        except Exception as e:
            logger.error("Ошибка %s на слове %s", e.__repr__(), word)
            raise e
        else:
            self.lose_words.append(word)
        end_time = time.time()
        logger.debug("%s, время выполнения: %.4f", word, end_time - start_time)
        self.resolver.reset()

    def test(self):
        started = datetime.now()
        logger.info("Запуск тестировщика, %s", started)

        for i, word in enumerate(self.words):
            if (i + 1) % 500 == 0:
                logger.info("%s/%s", i + 1, len(self.words))
            self.test_word(word)

        logger.info("Успешно %s", self.win_count)
        logger.info("Неуспешно %s", len(self.lose_words))
        if self.lose_words:
            logger.info("Не угаданные слова: %s", self.lose_words)
            success_rate = 100 - len(self.lose_words * 100) / len(self.words)
            logger.info("Процент успеха: %.2f", success_rate)

        elapsed = datetime.now() - started
        avg = sum([i * v for i, v in enumerate(self.attempts_log, start=1)]) / self.win_count
        logger.info("Заняло времени %s", elapsed)
        logger.info("Распределение по попыткам: %s", self.attempts_log)
        logger.info("Среднее кол-во попыток %.4f", avg)
