from game.game import Game


class Player:
    def __init__(self):
        self.game = Game()

    def play(self):
        try:
            word = input(f"Введите слово. Попытка {self.game.tries + 1}: ")
            word = word.strip()
            result = self.game.make_try(word)
        except Game.Win:
            print("Вы выиграли!")
            exit(0)
        except Game.Lose:
            print("Вы проиграли!")
            exit(0)
        except Game.WordValidationError:
            print("Неверный ввод")
        except Game.NoWordError:
            print("Слово не найдено")
        except Exception as e:
            print(f"Ошибка: {e.__repr__()}")
            exit(0)
        else:
            print(result)

        self.play()


if __name__ == '__main__':
    print('Буквы с "!" стоят на правильном месте, буквы с "?" есть в слове, но на другом месте')
    Player().play()
