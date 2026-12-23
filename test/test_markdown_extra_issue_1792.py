"""
https://github.com/jackdewinter/pymarkdown/issues/1792
"""

from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import act_and_assert, create_temporary_markdown_file
from typing import List

import pytest


@pytest.mark.gfm
def test_extra_issue_1792_block_quote_unordered_list() -> None:
    """
    A tab in the text of a line that starts both containers.
    """

    # Arrange
    source_markdown = "> - one\ttwo"
    expected_tokens = [
        "[block-quote(1,1)::> ]",
        "[ulist(1,3):-::4:]",
        "[para(1,5):]",
        "[text(1,5):one\ttwo:]",
        "[end-para:::True]",
        "[end-ulist:::True]",
        "[end-block-quote:::True]",
    ]
    expected_gfm = """<blockquote>
<ul>
<li>one\ttwo</li>
</ul>
</blockquote>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


@pytest.mark.gfm
def test_extra_issue_1792_block_quote_ordered_list() -> None:
    """
    A tab in the text of a line that starts both containers.
    """

    # Arrange
    source_markdown = "> 1. one\ttwo"
    expected_tokens = [
        "[block-quote(1,1)::> ]",
        "[olist(1,3):.:1:5:]",
        "[para(1,6):]",
        "[text(1,6):one\ttwo:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>one\ttwo</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


@pytest.mark.gfm
def test_extra_issue_1792_unordered_list_unordered_list() -> None:
    """
    A tab in the text of a line that starts both containers.
    """

    # Arrange
    source_markdown = "- - one\ttwo"
    expected_tokens = [
        "[ulist(1,1):-::2:]",
        "[ulist(1,3):-::4:  ]",
        "[para(1,5):]",
        "[text(1,5):one\ttwo:]",
        "[end-para:::True]",
        "[end-ulist:::True]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>
<ul>
<li>one\ttwo</li>
</ul>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


@pytest.mark.gfm
def test_extra_issue_1792_ordered_list_unordered_list() -> None:
    """
    A tab in the text of a line that starts both containers.
    """

    # Arrange
    source_markdown = "1. - one\ttwo"
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[ulist(1,4):-::5:   ]",
        "[para(1,6):]",
        "[text(1,6):one\ttwo:]",
        "[end-para:::True]",
        "[end-ulist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<ul>
<li>one\ttwo</li>
</ul>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


@pytest.mark.gfm
def test_extra_issue_1792_unordered_list_block_quote() -> None:
    """
    A tab in the text of a line that starts both containers.
    """

    # Arrange
    source_markdown = "- > one\ttwo"
    expected_tokens = [
        "[ulist(1,1):-::2:]",
        "[block-quote(1,3):  :  > ]",
        "[para(1,5):]",
        "[text(1,5):one\ttwo:]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>
<blockquote>
<p>one\ttwo</p>
</blockquote>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1792_scan_reports_tab(
    scanner_default: MarkdownScanner,
) -> None:
    """
    MD010 reports the tab.
    """

    # Arrange
    document_source = "# Title\n\n> - one\ttwo\n"
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:8: MD010: Hard tabs [Column: 8] (no-hard-tabs)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)
