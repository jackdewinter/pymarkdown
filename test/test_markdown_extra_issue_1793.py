"""
Regression tests for line breaks in link and image labels.

https://github.com/jackdewinter/pymarkdown/issues/1793
"""

from pathlib import Path
from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import create_temporary_markdown_file
from typing import Tuple

import pytest


@pytest.mark.parametrize("prefix", ["", "!"], ids=["link", "image"])
@pytest.mark.parametrize(
    "label",
    ["\nthe guide", "the guide\n", "the\nguide", "  \nthe guide", "the guide  \n"],
    ids=["leading", "trailing", "middle", "leading-hard-break", "trailing-hard-break"],
)
def test_extra_issue_1793_fix(
    scanner_default: MarkdownScanner, prefix: str, label: str
) -> None:
    """Fix must preserve the label and its line break on each pass."""
    document_source = f"# Title\n\nSee {prefix}[{label}](guide.md) for details.\n"
    with create_temporary_markdown_file(document_source) as source_path:
        original_bytes = Path(source_path).read_bytes()
        # Run fix twice on the same clean file. Both passes must preserve every byte.
        for _ in range(2):
            result = scanner_default.invoke_main(
                arguments=["fix", source_path], suppress_first_line_heading_rule=False
            )
            result.assert_results(expected_results=ExpectedResults())
            assert Path(source_path).read_bytes() == original_bytes


def test_extra_issue_1793_fix_adjacent_link(scanner_default: MarkdownScanner) -> None:
    """Rehydrate the quoted paragraph while fixing spaces in the next link."""
    document_source = """# Title

> See [the guide
> ](guide.md) for details.
> Read [ more ](more.md).
"""
    with create_temporary_markdown_file(document_source) as source_path:
        expected_bytes = Path(source_path).read_bytes().replace(b"[ more ]", b"[more]")
        result = scanner_default.invoke_main(
            arguments=["fix", source_path], suppress_first_line_heading_rule=False
        )
        result.assert_results(
            expected_results=ExpectedResults(
                return_code=3, expected_output=f"Fixed: {source_path}"
            )
        )
        assert Path(source_path).read_bytes() == expected_bytes


def test_extra_issue_1793_scan(scanner_default: MarkdownScanner) -> None:
    """Scan still reports the original MD039 diagnostic."""
    document_source = "# Title\n\nSee [the guide\n](guide.md) for details.\n"
    with create_temporary_markdown_file(document_source) as source_path:
        result = scanner_default.invoke_main(
            arguments=["scan", source_path], suppress_first_line_heading_rule=False
        )
        result.assert_results(
            expected_results=ExpectedResults(
                return_code=1,
                expected_output=f"{source_path}:3:5: MD039: Spaces inside link text (no-space-in-links)",
            )
        )


@pytest.mark.parametrize("prefix", ["", "!"], ids=["link", "image"])
@pytest.mark.parametrize(
    "label, fixed",
    [
        ("  \nthe guide", "  \nthe guide"),
        ("the guide  \n", "the guide  \n"),
        ("the guide \n", "the guide\n"),
        ("the guide\t\n", "the guide\n"),
        ("\n  the  guide \n", "\n  the  guide\n"),
        ("\n\tthe guide ", "\n\tthe guide"),
        (" the \n  guide ", "the \n  guide"),
        (" the guide  \n", "the guide  \n"),
        (" the guide   \n", "the guide   \n"),
        (" the guide\\\n", "the guide\\\n"),
        (" the guide\\ \n", "the guide\\ \n"),
        ("  \nthe guide ", "  \nthe guide"),
    ],
)
def test_extra_issue_1793_md039_fix(
    scanner_default: MarkdownScanner, prefix: str, label: str, fixed: str
) -> None:
    """Isolate MD039 from trailing-space and tab fixes by other rules."""
    document_source = f"# Title\n\nSee {prefix}[{label}](guide.md) for details.\n"
    expected = f"# Title\n\nSee {prefix}[{fixed}](guide.md) for details.\n"
    _assert_md039_fix(scanner_default, document_source, expected, use_crlf=True)


@pytest.mark.parametrize("indent", ["  ", "\t"], ids=["spaces", "shared-tab"])
@pytest.mark.parametrize(
    "previous, marker",
    [
        ("", "- "),
        ("> - One\n", "- "),
        ("> - One\n> - Two\n", "- "),
        ("> 1. One\n", "2. "),
        ("> 1. One\n> 2. Two\n", "3. "),
    ],
)
def test_extra_issue_1793_md039_nested_indent(
    scanner_default: MarkdownScanner, previous: str, marker: str, indent: str
) -> None:
    """Later list markers do not consume continuation indentation records."""
    continuation = "> " + " " * len(marker)
    document = (
        f"# Title\n\n{previous}> {marker}See [\n"
        f"{continuation}{indent}the guide \n{continuation}](guide.md).\n"
        f"{continuation}Read ![more \n{continuation}](more.png).\n"
    )
    expected = document if indent == "\t" else document.replace(" \n", "\n")
    _assert_md039_fix(scanner_default, document, expected)


@pytest.mark.parametrize("prefix", ["", "!"], ids=["link", "image"])
@pytest.mark.parametrize("list_first", [True, False], ids=["before", "after"])
@pytest.mark.parametrize(
    "case",
    [
        ("> - See\n>   \tthe guide.", "guide \n", "guide \n"),
        ("> - See\n>   \tthe guide.", "guide\t\n", "guide\t\n"),
        ("> 1. See\n> \tthe guide.", "guide \n", "guide \n"),
        ("> - See\n> \t the guide.", "guide \n", "guide \n"),
        ("> - See\n> \tthe guide.", " guide \n", "guide\n"),
        ("- See\n  \tthe guide.", "guide \n", "guide\n"),
    ],
    ids=["shared", "shared-tab", "short", "tab-space", "mixed", "plain"],
)
def test_extra_issue_1793_md039_separate_list(
    scanner_default: MarkdownScanner,
    prefix: str,
    list_first: bool,
    case: Tuple[str, str, str],
) -> None:
    """A safe trim must not change indentation in a different paragraph."""
    block, label, fixed = case
    paragraph = f"See {prefix}[{label}](x)."
    parts = [block, paragraph] if list_first else [paragraph, block]
    document = "# Title\n\n" + "\n\n".join(parts) + "\n"
    _assert_md039_fix(scanner_default, document, document.replace(label, fixed))


def _assert_md039_fix(
    scanner: MarkdownScanner, document: str, expected: str, use_crlf: bool = False
) -> None:
    """Check all bytes and the return code on both passes."""
    with create_temporary_markdown_file(
        document, specify_distinct_line_ending=True, use_crlf_line_ending=use_crlf
    ) as source_path:
        expected_bytes = (
            expected.replace("\n", "\r\n") if use_crlf else expected
        ).encode()
        # Only the first pass may report a fix (3). The second must be a no-op (0).
        for code in (3 if expected != document else 0, 0):
            result = scanner.invoke_main(
                arguments=["-d", "*", "-e", "md039", "fix", source_path],
                suppress_first_line_heading_rule=False,
            )
            result.assert_results(f"Fixed: {source_path}" if code else "", "", code)
            assert Path(source_path).read_bytes() == expected_bytes
