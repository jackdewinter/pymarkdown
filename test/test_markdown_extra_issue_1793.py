"""
Regression tests for line breaks in link and image labels.

https://github.com/jackdewinter/pymarkdown/issues/1793
"""

from pathlib import Path
from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import create_temporary_markdown_file

import pytest


@pytest.mark.parametrize("prefix", ["", "!"], ids=["link", "image"])
@pytest.mark.parametrize(
    "label",
    ["\nthe guide", "the guide\n", "the\nguide"],
    ids=["leading", "trailing", "middle"],
)
def test_extra_issue_1793_fix(
    scanner_default: MarkdownScanner, prefix: str, label: str
) -> None:
    """Fix must preserve the label and its line break on each pass."""
    document_source = f"# Title\n\nSee {prefix}[{label}](guide.md) for details.\n"
    with create_temporary_markdown_file(document_source) as source_path:
        original_bytes = Path(source_path).read_bytes()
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
