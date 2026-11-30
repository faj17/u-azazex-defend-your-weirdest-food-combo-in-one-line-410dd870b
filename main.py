#!/usr/bin/env python3
"""Defend Your Weirdest Food Combo in One Line — writes the entry to /output/entry.txt."""
import os

ENTRY = "Watermelon, feta, and hot sauce: cold sweet crunch meets salty cream and a slow burn, so summer tastes like it planned this all along."

def main():
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)

if __name__ == "__main__":
    main()
