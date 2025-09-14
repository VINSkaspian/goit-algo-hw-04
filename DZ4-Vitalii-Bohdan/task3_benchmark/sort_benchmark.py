#!/usr/bin/env python3
"""
Порівнює час виконання трьох алгоритмів сортування:
- insertion_sort (O(n^2))
- merge_sort (O(n log n))
- Timsort (вбудований sorted) — гібрид merge + insertion

Генерує набори даних різних типів (випадкові, відсортовані, зворотні, майже відсортовані)
та вимірює час за допомогою timeit. За бажанням будує графік.

Використання:
    python sort_benchmark.py --sizes 1000 2000 5000 8000 --repeat 5 --plot

Результати:
    - консольна таблиця
    - CSV: results/latest_results.csv
    - PNG-графік (за --plot): results/latest_plot.png
"""
from __future__ import annotations
import argparse
import csv
from dataclasses import dataclass
from random import Random
import timeit
from typing import Callable, List
from pathlib import Path

try:
    import matplotlib.pyplot as plt  # опційно для --plot
    HAS_MPL = True
except Exception:  # matplotlib не обов'язковий
    HAS_MPL = False

# === Алгоритми ===
def insertion_sort(arr: List[int]) -> List[int]:
    a = arr[:]  # не псувати вхід
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a

def merge_sort(arr: List[int]) -> List[int]:
    n = len(arr)
    if n <= 1:
        return arr[:]
    mid = n // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)

def _merge(left: List[int], right: List[int]) -> List[int]:
    i = j = 0
    out: List[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    if i < len(left):
        out.extend(left[i:])
    if j < len(right):
        out.extend(right[j:])
    return out

def timsort(arr: List[int]) -> List[int]:
    return sorted(arr)

ALGORITHMS: dict[str, Callable[[List[int]], List[int]]] = {
    "Insertion": insertion_sort,
    "Merge": merge_sort,
    "Timsort": timsort,
}

# === Набори даних ===
@dataclass
class Dataset:
    name: str
    data: List[int]

def make_datasets(n: int, seed: int = 42) -> list[Dataset]:
    rnd = Random(seed)
    base = [rnd.randint(0, 10**9) for _ in range(n)]
    almost = base[:]
    # зробимо 1% елементів "зламаними" місцями
    k = max(1, n // 100)
    for i in range(k):
        j = rnd.randrange(n)
        almost[i], almost[j] = almost[j], almost[i]
    return [
        Dataset("random", base),
        Dataset("sorted", sorted(base)),
        Dataset("reversed", sorted(base, reverse=True)),
        Dataset("almost_sorted", almost),
    ]

# === Вимірювання ===
def measure(func: Callable[[List[int]], List[int]], data: List[int], repeat: int) -> float:
    # Використаємо timeit.repeat для стабільності; number=1, беремо найкращий час
    stmt = lambda: func(data)
    times = timeit.repeat(stmt, repeat=repeat, number=1)
    return min(times)

def run_benchmark(sizes: list[int], repeat: int, plot: bool) -> list[dict]:
    results: list[dict] = []
    for n in sizes:
        for ds in make_datasets(n):
            row = {"n": n, "dataset": ds.name}
            for name, algo in ALGORITHMS.items():
                t = measure(algo, ds.data, repeat)
                row[name] = t
            results.append(row)
    save_results(results)
    if plot:
        if not HAS_MPL:
            print("[WARN] matplotlib не встановлено — графік не буде збережено")
        else:
            save_plot(results)
    return results

def save_results(rows: list[dict]) -> None:
    outdir = Path(__file__).parent / "results"
    outdir.mkdir(parents=True, exist_ok=True)
    outcsv = outdir / "latest_results.csv"
    cols = ["n", "dataset", "Insertion", "Merge", "Timsort"]
    with outcsv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"CSV збережено: {outcsv}")

def save_plot(rows: list[dict]) -> None:
    outdir = Path(__file__).parent / "results"
    outdir.mkdir(parents=True, exist_ok=True)
    outpng = outdir / "latest_plot.png"

    # Побудуємо графік для випадкових даних (найпоказовіше)
    random_rows = [r for r in rows if r["dataset"] == "random"]
    random_rows.sort(key=lambda r: r["n"])  # за розміром

    xs = [r["n"] for r in random_rows]
    ins = [r["Insertion"] for r in random_rows]
    mer = [r["Merge"] for r in random_rows]
    tim = [r["Timsort"] for r in random_rows]

    import matplotlib.pyplot as plt
    plt.figure()
    plt.plot(xs, ins, marker="o", label="Insertion")
    plt.plot(xs, mer, marker="o", label="Merge")
    plt.plot(xs, tim, marker="o", label="Timsort")
    plt.xlabel("n (кількість елементів)")
    plt.ylabel("час, с (кращий з repeat)")
    plt.title("Порівняння алгоритмів сортування (dataset=random)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(outpng, dpi=150)
    print(f"Графік збережено: {outpng}")

def pretty_print(rows: list[dict]) -> None:
    # Виведемо компактну таблицю
    header = f"{'n':>6}  {'dataset':>15}  {'Insertion':>10}  {'Merge':>10}  {'Timsort':>10}"
    print(header)
    print("-" * len(header))
    for r in rows:
        print(f"{r['n']:>6}  {r['dataset']:>15}  {r['Insertion']:>10.6f}  {r['Merge']:>10.6f}  {r['Timsort']:>10.6f}")

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Бенчмарк сортувань: insertion vs merge vs timsort")
    p.add_argument("--sizes", type=int, nargs="*", default=[1000, 2000, 5000, 8000], help="масиви для тесту")
    p.add_argument("--repeat", type=int, default=5, help="кількість повторів timeit (береться мінімум)")
    p.add_argument("--plot", action="store_true", help="зберегти графік (потрібен matplotlib)")
    return p.parse_args()

def main():
    args = parse_args()
    rows = run_benchmark(args.sizes, args.repeat, args.plot)
    pretty_print(rows)

if __name__ == "__main__":
    main()
