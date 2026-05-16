"""Завдання 2. Розширення функціоналу префіксного дерева.

Клас Homework успадковує базовий Trie та додає два методи:
  * count_words_with_suffix — підрахунок слів із заданим суфіксом;
  * has_prefix — перевірка наявності слів із заданим префіксом.
"""

from trie import Trie


class Homework(Trie):
    def count_words_with_suffix(self, pattern) -> int:
        """Підраховує кількість слів, що закінчуються заданим суфіксом.

        Args:
            pattern: суфікс (рядок) для пошуку.

        Returns:
            Кількість слів із таким суфіксом; 0 — якщо їх немає.
            Враховує регістр символів.

        Raises:
            TypeError: якщо pattern не є рядком.
        """
        if not isinstance(pattern, str):
            raise TypeError(
                f"Illegal argument: pattern = {pattern} must be a string"
            )

        return sum(1 for word in self.keys() if word.endswith(pattern))

    def has_prefix(self, prefix) -> bool:
        """Перевіряє, чи існує хоча б одне слово із заданим префіксом.

        Args:
            prefix: префікс (рядок) для перевірки.

        Returns:
            True, якщо існує хоча б одне слово з таким префіксом,
            інакше False. Враховує регістр символів.

        Raises:
            TypeError: якщо prefix не є рядком.
        """
        if not isinstance(prefix, str):
            raise TypeError(
                f"Illegal argument: prefix = {prefix} must be a string"
            )

        return len(self.keys_with_prefix(prefix)) > 0


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс.
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # Перевірка наявності префікса.
    assert trie.has_prefix("app") == True  # apple, application
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True  # banana
    assert trie.has_prefix("ca") == True  # cat

    print("Усі тести пройдено успішно!")
