import logging


def load_words():
    with open("words.txt", "r") as f:
        return [x.strip() for x in f.readlines()]


def set_up_logger(
    log_level=logging.DEBUG):
    logging.basicConfig(
        level=log_level,
        format="[%(name)s] %(levelname)s: %(message)s",
    )


def set_resolver_log_level(log_level=logging.DEBUG):
    resolver_logger = logging.getLogger("resolver")
    resolver_logger.setLevel(log_level)
