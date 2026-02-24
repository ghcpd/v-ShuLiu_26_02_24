#!/usr/bin/env python
"""Demonstration of the none_format feature."""

from prettytable import PrettyTable

# Example 1: Default behavior (backward compatibility)
print("=== Example 1: Default behavior (shows 'None') ===")
t = PrettyTable()
t.field_names = ["Name", "Score", "Comment"]
t.add_row(["Alice", None, "Good"])
t.add_row(["Bob", 95, None])
print(t)

# Example 2: Global replacement with empty string
print("\n=== Example 2: Global replacement (empty string) ===")
t = PrettyTable()
t.field_names = ["Name", "Score", "Comment"]
t.none_format = ""
t.add_row(["Alice", None, "Good"])
t.add_row(["Bob", 95, None])
print(t)

# Example 3: Global replacement with custom placeholder
print("\n=== Example 3: Global replacement ('N/A') ===")
t = PrettyTable()
t.field_names = ["Name", "Score", "Comment"]
t.none_format = "N/A"
t.add_row(["Alice", None, "Good"])
t.add_row(["Bob", 95, None])
print(t)

# Example 4: Per-column overrides
print("\n=== Example 4: Per-column overrides ===")
t = PrettyTable()
t.field_names = ["Name", "Score", "Comment"]
t.none_format["Score"] = "-"
t.none_format["Comment"] = "N/A"
t.add_row(["Alice", None, "Good"])
t.add_row(["Bob", 95, None])
print(t)

# Example 5: Via constructor
print("\n=== Example 5: Via constructor ===")
t = PrettyTable(["Name", "Score", "Comment"], none_format="[missing]")
t.add_row(["Alice", None, "Good"])
t.add_row(["Bob", 95, None])
print(t)
