# Task: Handle None Values in Table Output

## Problem

Right now, when you add a row to a PrettyTable that contains Python `None` values, it just prints the literal string `"None"` in the cell. That looks ugly and isn't what most users expect — they'd rather see an empty cell, or maybe a custom placeholder like `"N/A"` or `"-"`.

For example, this code:

```python
from prettytable import PrettyTable

t = PrettyTable()
t.field_names = ["Name", "Score", "Comment"]
t.add_row(["Alice", None, "Good"])
print(t)
```

Currently outputs:

```
+-------+-------+---------+
| Name  | Score | Comment |
+-------+-------+---------+
| Alice | None  |  Good   |
+-------+-------+---------+
```

But users would like an option to show it as empty or a custom value instead.

## Goal

Add a feature so users can control how `None` values are displayed in the table. It should support:

1. **A global setting** — apply the same replacement (e.g. `""`, `"N/A"`) to all columns at once.
2. **Per-column overrides** — let users set different replacements for different columns (e.g. column A shows `"N/A"` while column B shows `""`).
3. **Backward compatibility** — if nothing is configured, `None` should still display as `"None"` like it does today. Don't break existing behavior.
4. **Validation** — the replacement value should be a string. If someone passes in a non-string value, raise an appropriate error.

## Deliverables

- **Code changes**: Implement the feature in the library source code.
- **Tests**: Make sure the existing tests still pass. The new feature should also be well-tested.
- **Docs**: Update any relevant docstrings so people know this option exists. If there's a CHANGELOG, add a brief note about the new feature there too.
- **Type annotations**: Any new public-facing attributes or methods should have proper type hints.

## How to Verify

First, create and activate a virtual environment, install the project, then run the test script:

```bash
python -m venv .venv
# On Windows: .venv\Scripts\activate
# On Linux/Mac: source .venv/bin/activate
pip install -e .
pip install pytest
python tests/test_none_format.py
```

The test script `tests/test_none_format.py` covers all the scenarios above. All tests should pass after your changes.
