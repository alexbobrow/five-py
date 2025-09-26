from common.models import GameResponse
from resolvers.base import IResolver
from resolvers.nn_resolver import NnResolver


class ResolverCli:
    def __init__(self):
        self.resolver: IResolver = self.make_resolver()

    def make_resolver(self):
        return NnResolver()

    def show_hint(self):
        print(
            'Вводите подсказки игры помечая буквы "!" если они стоят на\n'
            'правильном месте и "?" если буквы есть, но на другом месте.\n'
            'Разделяйте буквы через пробел. Например: н о р к! а?'
        )
        print("Команды:")
        print("/reset - сброс")
        print("")

    def reset(self):
        self.resolver = self.make_resolver()
        print("Решатель сброшен")

    def print_response(self, resolver_response):
        if len(resolver_response.guess_words) == 1:
            print(f"Загаданное слово: {resolver_response.guess_words[0]}")
            return

        print(f"Рекомендуемое слово: {resolver_response.next_word}")

        if len(resolver_response.disclose_words):
            print("Выгодные варианты для угадывания слова: " + " ".join(resolver_response.disclose_words))
        if len(resolver_response.guess_words):
            print(
                f"Подходящие слова ({len(resolver_response.guess_words)}): " + " ".join(resolver_response.guess_words)
            )

    def input_loop(self):
        try:
            inp = input("Введите ответ игры или команду: ")
            print("")
            if inp == "/reset":
                self.reset()
            else:
                self.resolver.apply_response(GameResponse.from_string(inp))
                resolver_response: IResolver.ResolverResponse = self.resolver.resolve()
                self.print_response(resolver_response)
                if len(resolver_response.guess_words) == 1:
                    exit(0)
        except Exception as e:
            print(f"Ошибка: {e.__repr__()}")
        self.input_loop()

    def help(self):
        resolver_response: IResolver.ResolverResponse = self.resolver.resolve()
        self.print_response(resolver_response)
        self.input_loop()


if __name__ == "__main__":
    resolver_cli = ResolverCli()
    resolver_cli.show_hint()
    resolver_cli.help()
