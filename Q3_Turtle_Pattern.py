"""
Question 3 - Recursive Turtle Pattern

Draws a regular polygon where each edge is recursively "indented":
- split the edge into 3 equal parts
- replace the middle third with two sides of an equilateral triangle pointing inward
- repeat for the chosen recursion depth

Inputs:
- number of sides (>= 3)
- side length (> 0)
- recursion depth (>= 0)
"""

from __future__ import annotations

import turtle
from typing import Optional


def prompt_int(prompt: str, min_value: Optional[int] = None, max_value: Optional[int] = None) -> int:
    """Prompt until the user enters a valid integer within optional bounds."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue

        if min_value is not None and value < min_value:
            print(f"Value must be at least {min_value}.")
            continue
        if max_value is not None and value > max_value:
            print(f"Value must be at most {max_value}.")
            continue
        return value


def prompt_float(prompt: str, min_value: Optional[float] = None, max_value: Optional[float] = None) -> float:
    """Prompt until the user enters a valid number within optional bounds."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            print("Please enter a number.")
            continue

        if min_value is not None and value < min_value:
            print(f"Value must be at least {min_value}.")
            continue
        if max_value is not None and value > max_value:
            print(f"Value must be at most {max_value}.")
            continue
        return value


def draw_indent_edge(t: turtle.Turtle, length: float, depth: int) -> None:
    """
    Draw one edge using the recursive indentation rule.

    Base case (depth == 0): draw a straight line.
    Recursive case: draw 4 smaller segments (each length/3) with turns 60°, 120°, 60°.
    """
    if depth == 0:
        t.forward(length)
        return

    seg = length / 3.0

    draw_indent_edge(t, seg, depth - 1)
    t.right(60)
    draw_indent_edge(t, seg, depth - 1)
    t.left(120)
    draw_indent_edge(t, seg, depth - 1)
    t.right(60)
    draw_indent_edge(t, seg, depth - 1)


def draw_pattern_polygon(sides: int, side_length: float, depth: int) -> None:
    """Set up turtle and draw the full polygon pattern."""
    screen = turtle.Screen()
    screen.title("Question 3 - Recursive Turtle Pattern")
    screen.bgcolor("white")

    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)  # fastest
    t.pensize(2)

    # Speeds up drawing for deeper recursion
    screen.tracer(False)

    # Start near the center
    t.penup()
    t.goto(-side_length / 2.0, side_length / 3.0)
    t.pendown()

    # Draw clockwise so the "right 60" indentation tends to go inward
    turn = 360.0 / sides
    for _ in range(sides):
        draw_indent_edge(t, side_length, depth)
        t.right(turn)

    screen.tracer(True)
    turtle.done()


def main() -> None:
    print("Recursive Turtle Pattern Generator")

    sides = prompt_int("Enter number of sides (>= 3): ", min_value=3)
    side_length = prompt_float("Enter side length (> 0): ", min_value=1.0)
    depth = prompt_int("Enter recursion depth (>= 0): ", min_value=0)

    draw_pattern_polygon(sides, side_length, depth)


if __name__ == "__main__":
    main()
