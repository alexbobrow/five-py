import logging
from collections import Counter, defaultdict

from common.models import GameResponse, Presence
from common.utils import load_words
from resolvers.base import IResolver


logger = logging.getLogger("resolver")


class PureScoreResolver(IResolver):
    """
    Алгоритм основанный на оценке слов O(N)
    Чем больше неоткрытых букв открывает слово, тем больше рейтинг слова.
    Процент отгадывания: 99.72%
    Время полного тестирования: 0:00:21
    """
    def __init__(self, init_words: list | None = None):
        super().__init__(init_words=init_words)
        self.words = load_words()
        self.filtered: set[int] = set(range(len(self.words)))
        self.game_responses: list[GameResponse] = []
        self.index = self.make_index()
        self.attempts = 0
        if init_words is None:
            init_words = ["норка", "билет"]
        self.init_words = init_words

    def apply_response(self, response: GameResponse) -> None:
        logger.debug("Применение ответа игры %s", response)
        self.game_responses.append(response)
        self.filtered = self.filter_by_game_response(filtered=self.filtered, game_response=response)
        logger.debug("Слов после фильтрации: %s", len(self.filtered))
        if len(self.filtered) < 100:
            logger.debug("Слова после фильтрации: %s", [self.words[wi] for wi in self.filtered])
        self.attempts += 1

    def make_index(self) -> dict:
        index = dict()
        for i, word in enumerate(self.words):
            for j, letter in enumerate(word):
                if not letter in index:
                    index[letter] = (set(), set(), set(), set(), set(), set())
                index[letter][j].add(i)
                index[letter][5].add(i)
        return index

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

    def rate_letters_by_words(self, words: list[str]):
        rate = dict()
        for word in words:
            for i, letter in enumerate(word):
                if not letter in rate:
                    rate[letter] = [0, 0, 0, 0, 0, 0]
                rate[letter][i] += 1
                rate[letter][5] += 1
        return rate

    def rate_words_by_letters_rating(self, letters_rating: dict, words: list[str]):
        words_rating = list()
        for word in words:
            rate = 0
            for i, letter in enumerate(word):
                letter_rating = letters_rating.get(letter)
                if letter_rating is None:
                    continue
                rate += letter_rating[5] + letter_rating[i]
            words_rating.append((word, rate))
        return sorted(words_rating, key=lambda x: x[1], reverse=True)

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

        filtered_words = [self.words[wi] for wi in self.filtered]
        logger.debug("Отфильтрованных %s", len(self.filtered))

        letters_to_open = self.get_letters_to_open()
        logger.debug("Надо открыть: %s", letters_to_open)

        words_by_opening = self.rate_words_by_opening_letters(set(letters_to_open), self.words)
        logger.debug("Слова с рейтом: %s", words_by_opening)

        max_opening = max([x[1] for x in words_by_opening])
        opening_threshold = max_opening

        words_by_opening_cutted_flat = [x[0] for x in words_by_opening if x[1] >= opening_threshold]
        logger.debug("Слова с рейтом, сокращённые: %s", words_by_opening_cutted_flat)

        letters_rating = self.rate_letters_by_words(filtered_words)
        logger.debug("Рейтинг букв с местами: %s", letters_rating)

        words_rated_by_letters_rating = self.rate_words_by_letters_rating(letters_rating, words_by_opening_cutted_flat)
        logger.debug("финал: %s", words_rated_by_letters_rating)

        if not words_rated_by_letters_rating:
            return IResolver.ResolverResponse(
                guess_words=[],
                disclose_words=[],
                next_word=filtered_words[0],
            )

        return IResolver.ResolverResponse(
            guess_words=[words_rated_by_letters_rating[0][0]],
            disclose_words=[],
            next_word=words_rated_by_letters_rating[0][0],
        )

    def get_letters_to_open(self):
        opened = set(self.get_opened_letters())
        to_open = set()
        for wi in self.filtered:
            to_open |= set(self.words[wi]) - opened
        return list(to_open)

    def get_opened_letters(self):
        opened_letters = []
        for game_response in self.game_responses:
            opened_letters += [x.letter for x in game_response.letters]
        return list(set(opened_letters))

    def reset(self):
        self.filtered = set(range(len(self.words)))
        self.game_responses = []
        self.attempts = 0

    def rate_words_by_opening_letters(self, letters: set, words: list[str]):
        words_rating = defaultdict(int)
        for word in words:
            words_rating[word] = len(letters & set(word))
        return sorted(list(words_rating.items()), key=lambda x: x[1], reverse=True)
