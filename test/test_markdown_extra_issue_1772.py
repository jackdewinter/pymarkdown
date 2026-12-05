"""
Extra tests.

https://github.com/jackdewinter/pymarkdown/issues/1772

"""

from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import create_temporary_markdown_file, detect_line_endings
from typing import List

from pymarkdown.general.source_providers import LineEndingsReport


def test_extra_issue_1772_primary_scan_line_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\nText   \nmore\n"
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:5: MD009: Trailing spaces [Expected: 0 or 2; Actual: 3] (no-trailing-spaces)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_scan_line_crlf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\nText   \nmore\n"
    expected_line_endings = LineEndingsReport.CRLF

    with create_temporary_markdown_file(
        document_source, specify_distinct_line_ending=True, use_crlf_line_ending=True
    ) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:5: MD009: Trailing spaces [Expected: 0 or 2; Actual: 3] (no-trailing-spaces)""",
        )

        # Act
        assert detect_line_endings(source_path) == expected_line_endings

        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_scan_line_lf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\nText   \nmore\n"
    expected_line_endings = LineEndingsReport.LF

    with create_temporary_markdown_file(
        document_source, specify_distinct_line_ending=True, use_crlf_line_ending=False
    ) as source_path:

        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:5: MD009: Trailing spaces [Expected: 0 or 2; Actual: 3] (no-trailing-spaces)""",
        )

        # Act
        assert detect_line_endings(source_path) == expected_line_endings

        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_fix_line_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\nText   \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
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


def test_extra_issue_1772_primary_fix_line_crlf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\nText   \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.CRLF

    with create_temporary_markdown_file(
        original_document_source,
        specify_distinct_line_ending=True,
        use_crlf_line_ending=True,
    ) as source_path:
        supplied_arguments: List[str] = [
            # "-x-fix-debug",
            "fix",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=3, expected_output=f"""Fixed: {source_path}"""
        )

        # Act
        before_fix_line_endings = detect_line_endings(source_path)
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)
        after_fix_line_endings = detect_line_endings(source_path)

        with open(source_path, "rt", encoding="utf-8") as source_file:
            actual_fixed_document_source = source_file.read()

    # Assert
    assert before_fix_line_endings == expected_line_endings
    assert after_fix_line_endings == expected_line_endings
    execute_results.assert_results(expected_results=expected_results)
    assert expected_fixed_document_source == actual_fixed_document_source


def test_extra_issue_1772_primary_fix_line_lf(scanner_default: MarkdownScanner) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\nText   \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.LF

    with create_temporary_markdown_file(
        original_document_source,
        specify_distinct_line_ending=True,
        use_crlf_line_ending=False,
    ) as source_path:
        supplied_arguments: List[str] = [
            # "-x-fix-debug",
            "fix",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=3, expected_output=f"""Fixed: {source_path}"""
        )

        # Act
        before_fix_line_endings = detect_line_endings(source_path)
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)
        after_fix_line_endings = detect_line_endings(source_path)

        with open(source_path, "rt", encoding="utf-8") as source_file:
            actual_fixed_document_source = source_file.read()

    # Assert
    assert before_fix_line_endings == expected_line_endings
    assert after_fix_line_endings == expected_line_endings
    execute_results.assert_results(expected_results=expected_results)
    assert expected_fixed_document_source == actual_fixed_document_source


def test_extra_issue_1772_primary_scan_token_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\n\nText  \nmore\n"
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:1:1: MD022: Headings should be surrounded by blank lines. [Expected: 1; Actual: 2; Below] (blanks-around-headings,blanks-around-headers)
{source_path}:3:1: MD012: Multiple consecutive blank lines [Expected: 1, Actual: 2] (no-multiple-blanks)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_scan_token_crlf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.CRLF

    with create_temporary_markdown_file(
        document_source, specify_distinct_line_ending=True, use_crlf_line_ending=True
    ) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:1:1: MD022: Headings should be surrounded by blank lines. [Expected: 1; Actual: 2; Below] (blanks-around-headings,blanks-around-headers)
{source_path}:3:1: MD012: Multiple consecutive blank lines [Expected: 1, Actual: 2] (no-multiple-blanks)""",
        )

        # Act
        assert detect_line_endings(source_path) == expected_line_endings

        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_scan_token_lf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.LF

    with create_temporary_markdown_file(
        document_source, specify_distinct_line_ending=True, use_crlf_line_ending=False
    ) as source_path:

        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:1:1: MD022: Headings should be surrounded by blank lines. [Expected: 1; Actual: 2; Below] (blanks-around-headings,blanks-around-headers)
{source_path}:3:1: MD012: Multiple consecutive blank lines [Expected: 1, Actual: 2] (no-multiple-blanks)""",
        )

        # Act
        assert detect_line_endings(source_path) == expected_line_endings

        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_fix_token_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\n\nText  \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            # "-x-fix-debug",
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


def test_extra_issue_1772_primary_fix_token_crlf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\n\nText  \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.CRLF

    with create_temporary_markdown_file(
        original_document_source,
        specify_distinct_line_ending=True,
        use_crlf_line_ending=True,
    ) as source_path:
        supplied_arguments: List[str] = [
            # "-x-fix-debug",
            "fix",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=3, expected_output=f"""Fixed: {source_path}"""
        )

        # Act
        before_fix_line_endings = detect_line_endings(source_path)
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)
        after_fix_line_endings = detect_line_endings(source_path)

        with open(source_path, "rt", encoding="utf-8") as source_file:
            actual_fixed_document_source = source_file.read()

    # Assert
    assert before_fix_line_endings == expected_line_endings
    assert after_fix_line_endings == expected_line_endings
    execute_results.assert_results(expected_results=expected_results)
    assert expected_fixed_document_source == actual_fixed_document_source


def test_extra_issue_1772_primary_fix_token_lf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\n\nText  \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.LF

    with create_temporary_markdown_file(
        original_document_source,
        specify_distinct_line_ending=True,
        use_crlf_line_ending=False,
    ) as source_path:
        supplied_arguments: List[str] = [
            # "-x-fix-debug",
            "fix",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=3, expected_output=f"""Fixed: {source_path}"""
        )

        # Act
        before_fix_line_endings = detect_line_endings(source_path)
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)
        after_fix_line_endings = detect_line_endings(source_path)

        with open(source_path, "rt", encoding="utf-8") as source_file:
            actual_fixed_document_source = source_file.read()

    # Assert
    assert before_fix_line_endings == expected_line_endings
    assert after_fix_line_endings == expected_line_endings
    execute_results.assert_results(expected_results=expected_results)
    assert expected_fixed_document_source == actual_fixed_document_source


def test_extra_issue_1772_primary_scan_both_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\n\nText   \nmore\n"
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:1:1: MD022: Headings should be surrounded by blank lines. [Expected: 1; Actual: 2; Below] (blanks-around-headings,blanks-around-headers)
{source_path}:3:1: MD012: Multiple consecutive blank lines [Expected: 1, Actual: 2] (no-multiple-blanks)
{source_path}:4:5: MD009: Trailing spaces [Expected: 0 or 2; Actual: 3] (no-trailing-spaces)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_scan_both_crlf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\n\nText   \nmore\n"
    expected_line_endings = LineEndingsReport.CRLF

    with create_temporary_markdown_file(
        document_source, specify_distinct_line_ending=True, use_crlf_line_ending=True
    ) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:1:1: MD022: Headings should be surrounded by blank lines. [Expected: 1; Actual: 2; Below] (blanks-around-headings,blanks-around-headers)
{source_path}:3:1: MD012: Multiple consecutive blank lines [Expected: 1, Actual: 2] (no-multiple-blanks)
{source_path}:4:5: MD009: Trailing spaces [Expected: 0 or 2; Actual: 3] (no-trailing-spaces)""",
        )

        # Act
        assert detect_line_endings(source_path) == expected_line_endings

        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_scan_both_lf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = "# Title\n\n\nText   \nmore\n"
    expected_line_endings = LineEndingsReport.LF

    with create_temporary_markdown_file(
        document_source, specify_distinct_line_ending=True, use_crlf_line_ending=False
    ) as source_path:

        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:1:1: MD022: Headings should be surrounded by blank lines. [Expected: 1; Actual: 2; Below] (blanks-around-headings,blanks-around-headers)
{source_path}:3:1: MD012: Multiple consecutive blank lines [Expected: 1, Actual: 2] (no-multiple-blanks)
{source_path}:4:5: MD009: Trailing spaces [Expected: 0 or 2; Actual: 3] (no-trailing-spaces)""",
        )

        # Act
        assert detect_line_endings(source_path) == expected_line_endings

        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1772_primary_fix_both_generic(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\n\nText   \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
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


def test_extra_issue_1772_primary_fix_both_crlf(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\n\nText   \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.CRLF

    with create_temporary_markdown_file(
        original_document_source,
        specify_distinct_line_ending=True,
        use_crlf_line_ending=True,
    ) as source_path:
        supplied_arguments: List[str] = [
            # "-x-fix-debug",
            "fix",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=3, expected_output=f"""Fixed: {source_path}"""
        )

        # Act
        before_fix_line_endings = detect_line_endings(source_path)
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)
        after_fix_line_endings = detect_line_endings(source_path)

        with open(source_path, "rt", encoding="utf-8") as source_file:
            actual_fixed_document_source = source_file.read()

    # Assert
    assert before_fix_line_endings == expected_line_endings
    assert after_fix_line_endings == expected_line_endings
    execute_results.assert_results(expected_results=expected_results)
    assert expected_fixed_document_source == actual_fixed_document_source


def test_extra_issue_1772_primary_fix_both_lf(scanner_default: MarkdownScanner) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = "# Title\n\n\nText   \nmore\n"
    expected_fixed_document_source = "# Title\n\nText  \nmore\n"
    expected_line_endings = LineEndingsReport.LF

    with create_temporary_markdown_file(
        original_document_source,
        specify_distinct_line_ending=True,
        use_crlf_line_ending=False,
    ) as source_path:
        supplied_arguments: List[str] = [
            # "-x-fix-debug",
            "fix",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=3, expected_output=f"""Fixed: {source_path}"""
        )

        # Act
        before_fix_line_endings = detect_line_endings(source_path)
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)
        after_fix_line_endings = detect_line_endings(source_path)

        with open(source_path, "rt", encoding="utf-8") as source_file:
            actual_fixed_document_source = source_file.read()

    # Assert
    assert before_fix_line_endings == expected_line_endings
    assert after_fix_line_endings == expected_line_endings
    execute_results.assert_results(expected_results=expected_results)
    assert expected_fixed_document_source == actual_fixed_document_source
