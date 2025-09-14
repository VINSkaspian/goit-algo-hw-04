# Task 3 — Бенчмарк сортувань (Insertion, Merge, Timsort)

Приклад запуску:
```bash
python task3_benchmark/sort_benchmark.py --sizes 1000 2000 5000 8000 --repeat 5 --plot
```
Вихід:
- Консольна таблиця з часами (береться найкращий з `repeat`).
- CSV: `results/latest_results.csv`.
- PNG-графік: `results/latest_plot.png` (якщо передано `--plot`).

> Примітка: для дуже великих `n` insertion sort може працювати довго. Обирайте розміри з урахуванням обмежень часу.