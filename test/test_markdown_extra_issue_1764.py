"""
Extra tests.

https://github.com/jackdewinter/pymarkdown/issues/1762

"""

from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import act_and_assert, create_temporary_markdown_file
from typing import List


def test_extra_issue_1764_parse_x() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

* a
  ```text
  code
  ```
b
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[ulist(3,1):*::2::  \n  \n  ]",
        "[para(3,3):]",
        "[text(3,3):a:]",
        "[end-para:::False]",
        "[fcode-block(4,3):`:3:text:::::]",
        "[text(5,3):code:]",
        "[end-fcode-block:::3:False]",
        "[end-ulist:::True]",
        "[para(7,1):]",
        "[text(7,1):b:]",
        "[end-para:::True]",
        "[BLANK(8,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<ul>
<li>a
<pre><code class="language-text">code
</code></pre>
</li>
</ul>
<p>b</p>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1764_scan_x(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

* a
  ```text
  code
  ```
b
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:4:3: MD031: Fenced code blocks should be surrounded by blank lines (blanks-around-fences)
{source_path}:6:1: MD032: Lists should be surrounded by blank lines (blanks-around-lists)
{source_path}:6:3: MD031: Fenced code blocks should be surrounded by blank lines (blanks-around-fences)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1764_fix_x(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

* a
  ```text
  code
  ```
b
"""
    expected_fixed_document_source = """# Title

* a

  ```text
  code
  ```

b
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "fix",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=3, expected_output=f"""Fixed: {source_path}"""
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)
        with open(source_path, "rt", encoding="utf-8") as source_file:
            actual_fixed_document_source = source_file.read()

    # Assert
    execute_results.assert_results(expected_results=expected_results)
    assert expected_fixed_document_source == actual_fixed_document_source
