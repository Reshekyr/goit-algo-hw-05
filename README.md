# goit-algo-hw-05 — Алгоритми пошуку

## Task 1
Додано метод `delete` для `HashTable` (видаляє пару ключ-значення, повертає True/False).

Файл: `task_1_hashtable.py`

## Task 2
Реалізовано двійковий пошук для відсортованого масиву дробових чисел.
Функція повертає `(iterations, upper_bound)`.

Файл: `task_2_binary_search.py`

## Task 3
Реалізовано пошук підрядка:
- Boyer–Moore (bad character)
- KMP
- Rabin–Karp

Проведено benchmark через `timeit` на 2 текстах для:
- підрядка, що існує
- підрядка, що не існує

Запуск:
```bash
python3 task_3_substring_benchmark.py --file1 article_1.txt --file2 article_2.txt --out substring_results.md
