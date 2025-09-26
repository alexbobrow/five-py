import logging
import time

from common.utils import set_up_logger
from debug.session import Session
from game.game import Game
from resolvers.score_resolver import PureScoreResolver


def session_run():
    set_up_logger(logging.INFO)
    # resolver=NnResolver()
    resolver=PureScoreResolver()
    session = Session(resolver=resolver)
    print(f"Старт игры, загаданное слово: {session.game.word}")
    start_time = time.time()
    try:
        session.play()
    except Game.Win:
        print(f"Слово отгадано, попыток: {session.game.tries}")
    except Game.Lose:
        print("Слово не отгадано")
    end_time = time.time()
    print(f"Заняло времени: {end_time - start_time:.4f}")


if __name__ == '__main__':
    session_run()