#!/usr/bin/env python3
"""
Кейс-задача №4: Игра «Угадай число»
Направление: 09.03.02 Информационные системы и технологии
Профиль: Тестирование и DevOps

Особенности:
- Генерация случайного числа от 1 до 100
- Подсказки (больше/меньше)
- Ограничение попыток (10)
- Автосохранение прогресса в JSON
- Статистика игр
- Обработка Ctrl+C
"""

import json
import random
import sys
from datetime import datetime
from pathlib import Path

SAVE_FILE = Path.home() / ".guess_game_save.json"
STATS_FILE = Path.home() / ".guess_game_stats.json"

DEFAULT_MIN = 1
DEFAULT_MAX = 100
DEFAULT_ATTEMPTS = 10


def load_stats():
    if STATS_FILE.exists():
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"games": 0, "wins": 0, "total_attempts": 0, "best_attempts": None}


def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)


def load_save():
    if SAVE_FILE.exists():
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_game(state):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def remove_save():
    if SAVE_FILE.exists():
        SAVE_FILE.unlink()


def get_valid_input(prompt, min_val, max_val):
    while True:
        user_input = input(prompt).strip()
        if not user_input:
            print("Ошибка: пустой ввод. Попробуйте снова.")
            continue
        try:
            value = int(user_input)
        except ValueError:
            print(f"Ошибка: '{user_input}' не является целым числом.")
            continue
        if value < min_val or value > max_val:
            print(f"Ошибка: число должно быть от {min_val} до {max_val}.")
            continue
        return value


def print_progress(used, total):
    filled = used
    empty = total - used
    bar = "■" * filled + "□" * empty
    print(f"Прогресс: [{bar}] {used}/{total}")


def provide_hint(target, attempt, total_attempts, min_hint, max_hint):
    if attempt == total_attempts // 2:
        print(f"💡 Подсказка: число между {min_hint} и {max_hint}")
    if attempt == total_attempts - 2:
        parity = "чётное" if target % 2 == 0 else "нечётное"
        print(f"💡 Подсказка: загаданное число {parity}")


def play_round(min_val=DEFAULT_MIN, max_val=DEFAULT_MAX,
               max_attempts=DEFAULT_ATTEMPTS, resume_state=None):
    if resume_state:
        target = resume_state["target"]
        attempts_left = resume_state["attempts_left"]
        history = resume_state.get("history", [])
        min_hint = resume_state.get("min_hint", min_val)
        max_hint = resume_state.get("max_hint", max_val)
        print("🔄 Загружено сохранение. Продолжаем!")
    else:
        target = random.randint(min_val, max_val)
        attempts_left = max_attempts
        history = []
        min_hint, max_hint = min_val, max_val

    print(f"\n{'='*50}")
    print(f"🎮  Угадайте число от {min_val} до {max_val}")
    print(f"   Попыток: {attempts_left}")
    print(f"{'='*50}\n")

    used_attempts = max_attempts - attempts_left

    while attempts_left > 0:
        if attempts_left == 1:
            print("⚠️  Внимание: последняя попытка!")

        guess = get_valid_input(f"Введите число ({min_val}-{max_val}): ", min_val, max_val)
        used_attempts += 1
        history.append(guess)

        if guess < target:
            print("📉 Слишком маленькое!")
            if guess > min_hint:
                min_hint = guess + 1
        elif guess > target:
            print("📈 Слишком большое!")
            if guess < max_hint:
                max_hint = guess - 1
        else:
            print(f"\n🎉 Поздравляю! Вы угадали {target} за {used_attempts} попыток!")
            print_progress(used_attempts, max_attempts)
            remove_save()
            return True, used_attempts

        attempts_left -= 1
        print_progress(used_attempts, max_attempts)
        print(f"   Осталось: {attempts_left}")
        provide_hint(target, used_attempts, max_attempts, min_hint, max_hint)

        save_game({
            "target": target,
            "attempts_left": attempts_left,
            "history": history,
            "min_hint": min_hint,
            "max_hint": max_hint,
            "date": datetime.now().isoformat()
        })

    print(f"\n💀 Попытки закончились. Загаданное число: {target}")
    remove_save()
    return False, used_attempts


def main():
    print("Добро пожаловать в игру «Угадай число»!")
    print("Команды: число, 'save' — сохранить, 'exit' — выход.\n")

    stats = load_stats()
    save = load_save()

    if save:
        ans = input("Найдено сохранение. Продолжить? (y/n): ").strip().lower()
        if ans == 'y':
            won, attempts = play_round(resume_state=save)
        else:
            won, attempts = play_round()
    else:
        won, attempts = play_round()

    stats["games"] += 1
    if won:
        stats["wins"] += 1
        stats["total_attempts"] += attempts
        if stats["best_attempts"] is None or attempts < stats["best_attempts"]:
            stats["best_attempts"] = attempts
            print("🏆 Новый рекорд!")

    save_stats(stats)
    print(f"\n📊 Побед {stats['wins']}/{stats['games']}, лучший: {stats['best_attempts']} попыток")

    again = input("\nЕщё раз? (y/n): ").strip().lower()
    if again == 'y':
        main()
    else:
        print("Спасибо за игру!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nИгра прервана. Прогресс сохранён.")
        sys.exit(0)
