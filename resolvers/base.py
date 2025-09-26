from abc import ABC, abstractmethod
from dataclasses import dataclass

from common.models import GameResponse


class IResolver(ABC):
    class NoOptions(Exception):
        ...

    @dataclass
    class ResolverResponse:
        guess_words: list
        disclose_words: list
        next_word: str

    def __init__(self, init_words: list | None = None):
        ...

    @abstractmethod
    def apply_response(self, game_response: GameResponse) -> None:
        ...

    @abstractmethod
    def resolve(self) -> "ResolverResponse":
        ...
