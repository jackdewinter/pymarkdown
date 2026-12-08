"""
Extra tests.

https://github.com/jackdewinter/pymarkdown/issues/1772

"""

from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import act_and_assert, create_temporary_markdown_file
from typing import List

TABLES_CONFIG_MAP = {"extensions": {"markdown-tables": {"enabled": True}}}


def test_extra_issue_1762_scan_x(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [the
    docs](https://example.com)
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_parse_x() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

-   see [the
    docs](https://example.com)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[ulist(3,1):-::4::    \n]",
        "[para(3,5):\n]",
        "[text(3,5):see :]",
        "[link(3,9):inline:https://example.com:::::the\ndocs:False::::]",
        "[text(3,10):the\ndocs::\n]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<h1>Title</h1>
<ul>
<li>see <a href="https://example.com">the
docs</a></li>
</ul>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1762_fix_x(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [the
    docs](https://example.com)
"""
    expected_fixed_document_source = """# Title

- see [the
  docs](https://example.com)
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "-d",
            "md027",
            "--stack-trace",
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


def test_extra_issue_1762_scan_xa(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see ![the
    docs](https://example.com)
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_xa(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see ![the
    docs](https://example.com)
"""
    expected_fixed_document_source = """# Title

- see ![the
  docs](https://example.com)
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "-d",
            "md027",
            "--stack-trace",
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


def test_extra_issue_1762_scan_xb(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [image ![the
    docs](https://example.com)
    inner](https://example.com)
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_xb(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [image ![the
    docs](https://example.com)
    inner](https://example.com)
"""
    expected_fixed_document_source = """# Title

- see [image ![the
  docs](https://example.com)
  inner](https://example.com)
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "-d",
            "md027",
            "--stack-trace",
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


def test_extra_issue_1762_scan_a(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [the docs](https://example.com)
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_a(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [the docs](https://example.com)
"""
    expected_fixed_document_source = """# Title

- see [the docs](https://example.com)
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--stack-trace",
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


def test_extra_issue_1762_scan_b(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [the docs](https://example.com
    )
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_b(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [the docs](https://example.com
    )
"""
    expected_fixed_document_source = """# Title

- see [the docs](https://example.com
  )
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--stack-trace",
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


def test_extra_issue_1762_scan_c(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [the docs](
    https://example.com)
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_c(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [the docs](
    https://example.com)
"""
    expected_fixed_document_source = """# Title

- see [the docs](
  https://example.com)
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--stack-trace",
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


def test_extra_issue_1762_scan_d(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [the docs](https://example.com "abc"
    )
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_d(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [the docs](https://example.com "abc"
    )
"""
    expected_fixed_document_source = """# Title

- see [the docs](https://example.com "abc"
  )
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--stack-trace",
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


def test_extra_issue_1762_scan_e(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [the docs](https://example.com
    "abc")
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_e(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [the docs](https://example.com
    "abc")
"""
    expected_fixed_document_source = """# Title

- see [the docs](https://example.com
  "abc")
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--stack-trace",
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


def test_extra_issue_1762_scan_f(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

-   see [the docs](
    https://example.com "abc")
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1762_fix_f(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

-   see [the docs](
    https://example.com "abc")
"""
    expected_fixed_document_source = """# Title

- see [the docs](
  https://example.com "abc")
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--stack-trace",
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
