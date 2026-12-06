"""
Extra tests.

https://github.com/jackdewinter/pymarkdown/issues/1672

"""

from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import create_temporary_markdown_file
from typing import List


def test_extra_issue_1672_primary_scan_line_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Repro

## Phase A

1. Step one.
2. Step two.

## Phase B

3. Step three:
   ```sh
   echo three
   ```
4. Step four.
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:10:1: MD029: Ordered list item prefix [Expected: 1; Actual: 3; Style: 1/2/3] (ol-prefix)
{source_path}:11:4: MD031: Fenced code blocks should be surrounded by blank lines (blanks-around-fences)
{source_path}:13:4: MD031: Fenced code blocks should be surrounded by blank lines (blanks-around-fences)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1672_primary_fix_line_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Repro

## Phase A

1. Step one.
2. Step two.

## Phase B

3. Step three:
   ```sh
   echo three
   ```
4. Step four.
"""
    expected_fixed_document_source = """# Repro

## Phase A

1. Step one.
2. Step two.

## Phase B

1. Step three:

   ```sh
   echo three
   ```

2. Step four.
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
