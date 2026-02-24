"""
Test suite for None format feature in PrettyTable.
Tests the ability to display None values as empty cells or custom replacement strings.
Run with: python tests/test_none_format.py
"""

import ast
import inspect
import os
import re
import subprocess
import sys
import textwrap


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

PASS = 0
FAIL = 0
ERRORS = []


def _record(name: str, passed: bool, detail: str = ""):
    global PASS, FAIL
    if passed:
        PASS += 1
        print(f"  [PASS] {name}")
    else:
        FAIL += 1
        msg = f"  [FAIL] {name}"
        if detail:
            msg += f"  -- {detail}"
        print(msg)
        ERRORS.append(name)


# ---------------------------------------------------------------------------
# Locate project root (works when run from repo root or tests/)
# ---------------------------------------------------------------------------

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
SRC_FILE = os.path.join(PROJECT_ROOT, "src", "prettytable", "prettytable.py")
CHANGELOG = os.path.join(PROJECT_ROOT, "CHANGELOG.md")

sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from prettytable import PrettyTable  # noqa: E402


# ===================================================================
# 1. FUNCTIONAL TESTS
# ===================================================================

def _run_test(func):
    """Run a test function, catching any exception so remaining tests continue."""
    try:
        func()
    except Exception as exc:
        _record(func.__name__, False, f"Crashed with: {type(exc).__name__}: {exc}")


def test_default_none_still_shows_none():
    """Backward compat: when nothing is configured, None should render as 'None'."""
    t = PrettyTable(["A", "B"])
    t.add_row(["hello", None])
    output = t.get_string()
    _record(
        "default_none_still_shows_none",
        "None" in output,
        f"Expected 'None' in output, got:\n{output}",
    )


def test_global_none_format_empty_string():
    """Setting none_format globally to '' should replace None with empty cells."""
    t = PrettyTable(["Col1", "Col2", "Col3"])
    t.none_format = ""
    t.add_row(["val1", None, "val2"])
    output = t.get_string()
    _record(
        "global_none_format_empty_string",
        "None" not in output and "val1" in output and "val2" in output,
        f"'None' should not appear in output:\n{output}",
    )


def test_global_none_format_custom_string():
    """Setting none_format globally to 'N/A' should replace None with 'N/A'."""
    t = PrettyTable(["Col1", "Col2", "Col3"])
    t.none_format = "N/A"
    t.add_row(["val1", None, None])
    output = t.get_string()
    count = output.count("N/A")
    _record(
        "global_none_format_custom_string",
        count == 2 and "None" not in output.replace("N/A", ""),
        f"Expected 2 occurrences of 'N/A', found {count}. Output:\n{output}",
    )


def test_per_column_none_format():
    """Setting none_format per-column should allow different replacements."""
    t = PrettyTable(["Field 1", "Field 2", "Field 3"])
    t.none_format["Field 2"] = "N/A"
    t.none_format["Field 3"] = ""
    t.add_row(["value 1", None, None])
    output = t.get_string()
    has_na = "N/A" in output
    # Field 3's None should become empty, not show as "None"
    lines = output.strip().split("\n")
    data_line = [l for l in lines if "value 1" in l][0]
    # The data line should contain N/A but should NOT contain the literal "None"
    _record(
        "per_column_none_format",
        has_na and "None" not in data_line,
        f"Expected N/A for Field 2 and empty for Field 3. Output:\n{output}",
    )


def test_none_format_via_constructor():
    """none_format should be settable via the constructor."""
    t = PrettyTable(["A", "B", "C"], none_format="N/A")
    t.add_row(["x", None, "y"])
    output = t.get_string()
    _record(
        "none_format_via_constructor",
        "N/A" in output and "None" not in output.replace("N/A", ""),
        f"Constructor-based none_format failed. Output:\n{output}",
    )


def test_none_format_invalid_type_raises():
    """Passing a non-string (e.g. int) as none_format should raise an error."""
    passed = False
    try:
        t = PrettyTable(["A", "B", "C"], none_format=2)
        passed = False
    except Exception:
        passed = True
    _record(
        "none_format_invalid_type_raises",
        passed,
        "Expected an exception for non-string none_format, but none was raised.",
    )


def test_no_none_values_unaffected():
    """When there are no None values, none_format should have no effect."""
    t = PrettyTable(["A", "B"])
    t.none_format = "N/A"
    t.add_row(["hello", "world"])
    output = t.get_string()
    _record(
        "no_none_values_unaffected",
        "N/A" not in output and "hello" in output and "world" in output,
        f"none_format should not affect non-None values. Output:\n{output}",
    )


def test_multiple_rows_with_none():
    """Multiple rows with None values should all be formatted."""
    t = PrettyTable(["Name", "Score"])
    t.none_format = "-"
    t.add_row(["Alice", None])
    t.add_row(["Bob", 95])
    t.add_row(["Charlie", None])
    output = t.get_string()
    dash_count = sum(1 for line in output.split("\n") if "| - " in line or "|-" in line or re.search(r'\|\s+-\s+\|', line))
    _record(
        "multiple_rows_with_none",
        output.count("None") == 0 and dash_count >= 2,
        f"Expected '-' for all None values in multiple rows. Output:\n{output}",
    )


def test_none_format_with_get_string():
    """The none_format should be respected when calling get_string()."""
    t = PrettyTable(["X", "Y"])
    t.none_format = "EMPTY"
    t.add_row([None, None])
    s = t.get_string()
    _record(
        "none_format_with_get_string",
        s.count("EMPTY") == 2 and "None" not in s.replace("EMPTY", ""),
        f"get_string should respect none_format. Output:\n{s}",
    )


def test_none_format_property_readable():
    """none_format should be readable as a property (getter)."""
    t = PrettyTable(["A", "B"])
    t.none_format = "N/A"
    val = t.none_format
    _record(
        "none_format_property_readable",
        isinstance(val, dict),
        f"Expected none_format getter to return a dict, got {type(val).__name__}",
    )


def test_per_column_override_partial():
    """Setting none_format on only one column; the other should keep default None."""
    t = PrettyTable(["Col1", "Col2"])
    t.none_format["Col1"] = "---"
    t.add_row([None, None])
    output = t.get_string()
    _record(
        "per_column_override_partial",
        "---" in output and "None" in output,
        f"Expected '---' for Col1 and 'None' for Col2. Output:\n{output}",
    )


def test_string_none_not_replaced():
    """A string literal 'None' added as data should also be replaced when none_format
    is set (since the original data is the Python None object converted to string)."""
    t = PrettyTable(["A", "B"])
    t.none_format = "N/A"
    t.add_row(["None", None])
    output = t.get_string()
    # Both the literal "None" string and the None object produce "None" in the cell,
    # a reasonable implementation may replace both when none_format is set
    _record(
        "string_none_also_handled",
        "N/A" in output,
        f"Expected at least one N/A in output. Output:\n{output}",
    )


# ===================================================================
# 2. CHANGELOG CHECK
# ===================================================================

def test_changelog_mentions_none_format():
    """CHANGELOG should mention the new none_format / None handling feature."""
    if not os.path.exists(CHANGELOG):
        _record("changelog_mentions_none_format", False, "CHANGELOG.md not found")
        return
    content = open(CHANGELOG, encoding="utf-8").read().lower()
    found = any(kw in content for kw in ["none_format", "none format", "none value", "none display", "custom value for none", "empty cell"])
    _record(
        "changelog_mentions_none_format",
        found,
        "CHANGELOG.md should mention the new None formatting feature.",
    )


# ===================================================================
# 3. DOCSTRING CHECK
# ===================================================================

def test_init_docstring_mentions_none_format():
    """The __init__ docstring should document the none_format option."""
    docstring = PrettyTable.__init__.__doc__ or ""
    found = "none_format" in docstring.lower() or "none format" in docstring.lower()
    _record(
        "init_docstring_mentions_none_format",
        found,
        "PrettyTable.__init__ docstring should mention none_format.",
    )


def test_none_format_property_has_docstring():
    """The none_format property should have a docstring."""
    prop = None
    for cls in PrettyTable.__mro__:
        if "none_format" in cls.__dict__:
            prop = cls.__dict__["none_format"]
            break
    if prop is None:
        _record("none_format_property_has_docstring", False, "none_format property not found on class.")
        return
    has_doc = bool(getattr(prop.fget, "__doc__", None))
    _record(
        "none_format_property_has_docstring",
        has_doc,
        "none_format @property getter should have a docstring.",
    )


# ===================================================================
# 4. TYPE ANNOTATION CHECK
# ===================================================================

def test_none_format_has_type_annotations():
    """Check that the none_format setter or related methods have type annotations
    by inspecting the source AST."""
    if not os.path.exists(SRC_FILE):
        _record("none_format_has_type_annotations", False, f"Source file not found: {SRC_FILE}")
        return

    source = open(SRC_FILE, encoding="utf-8").read()
    tree = ast.parse(source)

    # Look for a function/method containing 'none_format' in its name
    found_annotated = False
    found_any = False
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if "none_format" in node.name.lower() or "none_format" == node.name:
                found_any = True
                # Check if there's at least one argument with annotation (besides self)
                for arg in node.args.args:
                    if arg.arg != "self" and arg.annotation is not None:
                        found_annotated = True
                        break
                # Also check return annotation
                if node.returns is not None:
                    found_annotated = True

    if not found_any:
        # Fallback: check if the property/setter exists with annotations via regex
        if re.search(r'def\s+none_format\s*\(.*:.*\)', source) or re.search(r'none_format.*->.*:', source):
            found_annotated = True
            found_any = True

    _record(
        "none_format_has_type_annotations",
        found_annotated,
        "Public none_format API methods should have type annotations." if found_any
        else "No none_format function/method found in source.",
    )


# ===================================================================
# 5. EXISTING TESTS STILL PASS
# ===================================================================

def test_existing_tests_pass():
    """Run existing pytest suite to make sure nothing is broken."""
    # Rather than installing the package (which may fail in a non-git
    # checkout), just add the source directory to PYTHONPATH so that
    # ``import prettytable`` works when pytest runs the existing tests.
    env = os.environ.copy()
    src_path = os.path.join(PROJECT_ROOT, "src")
    env["PYTHONPATH"] = src_path + os.pathsep + env.get("PYTHONPATH", "")
    # make sure we have a pytest version compatible with lazy_fixture
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "pytest<8", "pytest-lazy-fixture"],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
        env=env,
    )
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            os.path.join(PROJECT_ROOT, "tests", "test_prettytable.py"),
            "-x",
            "-q",
            "--tb=short",
        ],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
        env=env,
    )
    _record(
        "existing_tests_pass",
        result.returncode == 0,
        f"Existing tests failed (exit code {result.returncode}):\n{result.stdout[-500:] if result.stdout else ''}\n{result.stderr[-500:] if result.stderr else ''}",
    )


# ===================================================================
# RUNNER
# ===================================================================

def main():
    print("=" * 60)
    print("  None Format Feature — Test Suite")
    print("=" * 60)

    print("\n[Functional Tests]")
    _run_test(test_default_none_still_shows_none)
    _run_test(test_global_none_format_empty_string)
    _run_test(test_global_none_format_custom_string)
    _run_test(test_per_column_none_format)
    _run_test(test_none_format_via_constructor)
    _run_test(test_none_format_invalid_type_raises)
    _run_test(test_no_none_values_unaffected)
    _run_test(test_multiple_rows_with_none)
    _run_test(test_none_format_with_get_string)
    _run_test(test_none_format_property_readable)
    _run_test(test_per_column_override_partial)
    _run_test(test_string_none_not_replaced)

    print("\n[CHANGELOG Check]")
    _run_test(test_changelog_mentions_none_format)

    print("\n[Docstring Checks]")
    _run_test(test_init_docstring_mentions_none_format)
    _run_test(test_none_format_property_has_docstring)

    print("\n[Type Annotation Check]")
    _run_test(test_none_format_has_type_annotations)

    print("\n[Regression Check]")
    _run_test(test_existing_tests_pass)

    print("\n" + "=" * 60)
    total = PASS + FAIL
    print(f"  Results: {PASS}/{total} passed, {FAIL}/{total} failed")
    if ERRORS:
        print(f"  Failed tests: {', '.join(ERRORS)}")
    print("=" * 60)

    sys.exit(0 if FAIL == 0 else 1)


if __name__ == "__main__":
    main()
