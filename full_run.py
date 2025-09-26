import logging

from common.utils import load_words, set_up_logger, set_resolver_log_level
from debug.tester import Tester
from resolvers.nn_resolver import NnResolver
from resolvers.score_resolver import PureScoreResolver


def full_test():
    set_up_logger(logging.INFO)
    set_resolver_log_level(logging.ERROR)
    # resolver=NnResolver()
    resolver=PureScoreResolver()
    words = load_words()
    tester = Tester(
        resolver=resolver,
        words=words,
    )
    tester.test()


if __name__ == '__main__':
    full_test()
