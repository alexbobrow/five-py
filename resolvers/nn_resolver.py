import logging

from common.models import GameResponse, Presence
from common.utils import load_words
from game.game import Game
from resolvers.base import IResolver


logger = logging.getLogger("resolver")


class NnResolver(IResolver):
    """
    Алгоритм основанный на подборе слов через игру O(N**2)
    Чем больше слов отсеивает слово, тем выше рейтинг слова
    Процент отгадывания: 100%
    Время полного тестирования: 0:01:15
    """
    def __init__(self, init_words: list | None = None):
        super().__init__(init_words=init_words)
        self.words = load_words()
        self.filtered: set[int] = set(range(len(self.words)))
        self.game_responses: list[GameResponse] = []
        self.attempts = 0
        self.index = self.make_index()
        if init_words is None:
            init_words = ["норка", "билет"]
        self.init_words = init_words

    def make_index(self) -> dict:
        index = dict()
        for i, word in enumerate(self.words):
            for j, letter in enumerate(word):
                if not letter in index:
                    index[letter] = (set(), set(), set(), set(), set(), set())
                index[letter][j].add(i)
                index[letter][5].add(i)
        return index

    def apply_response(self, response: GameResponse) -> None:
        logger.debug("Применение ответа игры %s", response)
        self.game_responses.append(response)
        self.filtered = self.filter_by_game_response(filtered=self.filtered, game_response=response)
        self.attempts += 1
        logger.debug("Слов после фильтрации: %s", len(self.filtered))

        if len(self.filtered) < 100:
            logger.debug("Слова после фильтрации: %s", [self.words[wi] for wi in self.filtered])

    def resolve(self) -> IResolver.ResolverResponse:
        logger.debug("Расчёт подсказки, попытка %s", self.attempts + 1)

        if self.attempts + 1 <= len(self.init_words):
            return IResolver.ResolverResponse(
                guess_words=[],
                disclose_words=[],
                next_word=self.init_words[self.attempts],
            )

        if len(self.filtered) == 1:
            wi = list(self.filtered)[0]
            word = self.words[wi]
            return IResolver.ResolverResponse(
                guess_words=[word],
                disclose_words=[],
                next_word=word,
            )

        if len(self.filtered) == 0:
            raise self.NoOptions()

        logger.debug("Отфильтрованных %s", len(self.filtered))

        words_for_calc = self.reduce_for_calc(self.filtered)

        logger.debug("Слова для расчёта %s", words_for_calc)

        disclose_words = self.calculate_disclose(words_for_calc)

        logger.debug("Слова для раскрытия %s", disclose_words)

        tries_left = 6 - self.attempts
        if tries_left > 1 and disclose_words:
            next_word = disclose_words[0]
        else:
            next_word = self.words[list(self.filtered)[0]]

        return IResolver.ResolverResponse(
            guess_words=[self.words[i] for i in self.filtered],
            disclose_words=disclose_words,
            next_word=next_word,
        )

    def reduce_for_calc(self, filtered: set[int]) -> list[str]:
        opened = set(self.get_opened_letters())
        to_open = set()
        for wi in filtered:
            to_open |= set(self.words[wi]) - opened

        res = []
        for word in self.words:
            match = len(set(word) & to_open)
            res.append((word, match))
        res = sorted(res, key=lambda x: x[1], reverse=True)
        return [x[0] for x in res if x[1] > 0][:50]

    def calculate_disclose(self, source_words: list[str]):
        res = []
        for word_from_src in source_words:
            word_score = 0
            for wi in self.filtered:
                word_from_filtered = self.words[wi]
                test_game = Game(words=self.words, word=word_from_filtered)
                try:
                    test_game_response = test_game.generate_game_response(word=word_from_src)
                except Game.Win:
                    continue
                word_score += len(self.filter_by_game_response(filtered=self.filtered, game_response=test_game_response))
            res.append((word_from_src, word_score))
        res = sorted(res, key=lambda x: x[1], reverse=False)
        return [pair[0] for pair in res[:10]]

    def filter_by_match(self, words: list, game_responses: list[GameResponse] | None = None):
        if game_responses is None:
            game_responses = self.game_responses
        res = []
        for i, word in enumerate(words):
            match = False
            for game_response in game_responses:
                if self.check_word_match(game_response, word):
                    match = True
                else:
                    match = False
                    break
            if match:
                res.append(word)
        return res

    def filter_by_game_response(self, filtered: set[int], game_response: GameResponse) -> set[int]:
        res = filtered.copy()

        letter_constraints: dict[str, list[Presence]] = {}

        for i, grl in enumerate(game_response.letters):
            letter_constraints.setdefault(grl.letter, []).append((i, grl.presence))

        for letter, constraints in letter_constraints.items():
            for pos, presence in constraints:
                if presence == Presence.EXACT:
                    res &= self.index[letter][pos]

                elif presence == Presence.CONTAINS:
                    res &= self.index[letter][5] - self.index[letter][pos]

                elif presence == Presence.MISSING:
                    has_other = any(p != Presence.MISSING for _, p in constraints)
                    if has_other:
                        res -= self.index[letter][pos]
                    else:
                        res -= self.index[letter][5]

        return res

    def get_opened_letters(self):
        opened_letters = []
        for game_response in self.game_responses:
            opened_letters += [x.letter for x in game_response.letters]
        return list(set(opened_letters))

    def reset(self):
        self.filtered = set(range(len(self.words)))
        self.game_responses = []
        self.attempts = 0
