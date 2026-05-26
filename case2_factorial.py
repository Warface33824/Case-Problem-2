#!/usr/bin/env python3
"""
Кейс-задача №2: Вычисление факториала
Направление: 09.03.02 Информационные системы и технологии
Профиль: Тестирование и DevOps
"""

import math


def get_positive_integer():
    """
    Запрашивает у пользователя положительное целое число.
    Выполняет валидацию ввода.
    """
    while True:
        user_input = input(
            "Введите положительное целое число (или 'q' для выхода): "
        ).strip()

        if user_input.lower() == 'q':
            print("Завершение программы.")
            exit(0)

        try:
            number = int(user_input)
        except ValueError:
            print(f"Ошибка: '{user_input}' не является целым числом. Попробуйте снова.")
            continue

        if number < 0:
            print("Ошибка: число должно быть положительным (>= 0). Попробуйте снова.")
            continue

        return number


def calculate_factorial(n):
    """
    Вычисляет факториал числа n.
    Для всех n >= 0 использует math.factorial (оптимизированная C-реализация
    с поддержкой длинной арифметики).
    """
    if n == 0 or n == 1:
        return 1

    try:
        return math.factorial(n)
    except (OverflowError, ValueError) as e:
        raise RuntimeError(f"Не удалось вычислить факториал для {n}: {e}") from e


def main():
    print("=" * 50)
    print("Программа вычисления факториала")
    print("=" * 50)

    while True:
        number = get_positive_integer()

        try:
            result = calculate_factorial(number)
            print(f"\n{number}! = {result}")
            print(f"(Количество цифр в результате: {len(str(result))})")
        except RuntimeError as e:
            print(f"\nОшибка вычисления: {e}")

        print("-" * 50)


if __name__ == "__main__":
    main()
