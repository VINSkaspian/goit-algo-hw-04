#!/usr/bin/env python3
"""
Малює фрактал "сніжинка Коха" з вказаним рівнем рекурсії за допомогою turtle.

Використання:
    python koch_snowflake.py --level 4 --length 300 --speed 0

Параметри:
    --level  (int, >=0)   рівень рекурсії (типово 4)
    --length (float)      довжина сторони базового трикутника (типово 300)
    --speed  (0..10)      швидкість turtle (0 — миттєво)
"""
from __future__ import annotations
import argparse
import turtle as t

def koch_segment(length: float, level: int):
    if level == 0:
        t.forward(length)
    else:
        length /= 3.0
        koch_segment(length, level - 1)
        t.left(60)
        koch_segment(length, level - 1)
        t.right(120)
        koch_segment(length, level - 1)
        t.left(60)
        koch_segment(length, level - 1)

def draw_snowflake(length: float, level: int):
    for _ in range(3):
        koch_segment(length, level)
        t.right(120)

def main():
    parser = argparse.ArgumentParser(description="Сніжинка Коха (turtle)")
    parser.add_argument("--level", type=int, default=4)
    parser.add_argument("--length", type=float, default=300.0)
    parser.add_argument("--speed", type=int, default=0)
    args = parser.parse_args()

    if args.level < 0:
        raise SystemExit("--level має бути >= 0")

    t.setup(width=900, height=900)
    t.speed(args.speed)
    t.hideturtle()
    t.penup(); t.goto(-args.length/2, args.length/3); t.pendown()

    draw_snowflake(args.length, args.level)
    t.done()

if __name__ == "__main__":
    main()
