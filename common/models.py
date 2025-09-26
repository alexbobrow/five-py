import enum
from dataclasses import dataclass


class Presence(enum.IntEnum):
    EXACT = 0
    CONTAINS = 1
    MISSING = 2


@dataclass
class GameResponseLetter:
    """
    A! буква на правильном месте
    A? буква есть, но на другом месте
    А буквы нет
    """
    letter: str
    presence: Presence

    @classmethod
    def form_string(cls, letter):
        if len(letter) > 2:
            raise ValueError("Неверное значение для буквы (много символов)")
        if len(letter) == 1:
            return cls(letter=letter, presence=Presence.MISSING)
        if letter[1] == '?':
            return cls(letter=letter[0], presence=Presence.CONTAINS)
        if letter[1] == '!':
            return cls(letter=letter[0], presence=Presence.EXACT)
        raise ValueError("Неверное значение для буквы (неверный модификатор символов)")

    def to_string(self):
        if self.presence == Presence.EXACT:
            return self.letter + '!'
        if self.presence == Presence.CONTAINS:
            return self.letter + '?'
        if self.presence == Presence.MISSING:
            return self.letter

    def __str__(self):
        return self.to_string()


@dataclass
class GameResponse:
    letters: list[GameResponseLetter]

    @classmethod
    def from_string(cls, word: str):
        letters = word.split(" ")
        if len(letters) != 5:
            raise ValueError("Неверное кол-во букв")
        return cls(letters=[GameResponseLetter.form_string(x) for x in letters])

    def to_string(self):
        return " ".join([x.to_string() for x in self.letters])

    def __str__(self):
        return self.to_string()

    def is_guessed(self):
        return all([x.presence == Presence.EXACT for x in self.letters])

    @property
    def word(self) -> str:
        return ''.join(letter.letter for letter in self.letters)
