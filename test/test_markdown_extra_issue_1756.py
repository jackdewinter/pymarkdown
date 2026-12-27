"""
Extra tests.

https://github.com/jackdewinter/pymarkdown/issues/1756

"""

from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import act_and_assert, create_temporary_markdown_file
from typing import List

import pytest

# pylint: disable=too-many-lines

TABLES_CONFIG_MAP = {"extensions": {"markdown-tables": {"enabled": True}}}


def test_extra_issue_1756_scan_x(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Heading

1. one

2. two a | b
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=0,
            # expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1756_parse_x() -> (
    None
):  # reported issue; originally failed; header, bl, ol, bl, li with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """# Heading

1. one

2. two a | b
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Heading: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[olist(3,1):.:1:3::\n]",
        "[para(3,4):]",
        "[text(3,4):one:]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[li(5,1):3::2]",
        "[para(5,4):]",
        "[text(5,4):two a | b:]",
        "[end-para:::True]",
        "[BLANK(6,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<h1>Heading</h1>
<ol>
<li>
<p>one</p>
</li>
<li>
<p>two a | b</p>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_xa() -> (
    None
):  # originally failed; header, bl, ol, bl, li with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """# Heading

1. one

2. two a | b
   not three
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Heading: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[olist(3,1):.:1:3::\n   \n]",
        "[para(3,4):]",
        "[text(3,4):one:]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[li(5,1):3::2]",
        "[para(5,4):\n]",
        "[text(5,4):two a | b\nnot three::\n]",
        "[end-para:::True]",
        "[BLANK(7,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<h1>Heading</h1>
<ol>
<li>
<p>one</p>
</li>
<li>
<p>two a | b
not three</p>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_scan_a(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Heading

1. one a | b

2. two
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=0,
            # expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1756_parse_a() -> (
    None
):  # originally passed; header, bl, ol with only first line of table, bl, li
    """
    TBD
    """

    # Arrange
    source_markdown = """# Heading

1. one a | b

2. two
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Heading: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[olist(3,1):.:1:3::\n]",
        "[para(3,4):]",
        "[text(3,4):one a | b:]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[li(5,1):3::2]",
        "[para(5,4):]",
        "[text(5,4):two:]",
        "[end-para:::True]",
        "[BLANK(6,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<h1>Heading</h1>
<ol>
<li>
<p>one a | b</p>
</li>
<li>
<p>two</p>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1756_scan_b(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """1. one

2. two a | b
   two point one
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=0,
            # expected_output=f"""{source_path}:3:1: MD030: Spaces after list markers [Expected: 1; Actual: 3] (list-marker-space)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1756_parse_b() -> (
    None
):  # originally failed; ol, bl, li with with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[para(3,4):]",
        "[text(3,4):two a | b:]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<p>two a | b</p>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ba() -> (
    None
):  # originally failed; ol, bl, li with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. two a | b
   two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n   \n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[para(3,4):\n]",
        "[text(3,4):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<p>two a | b
two point one</p>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_c() -> (
    None
):  # originally failed; ol, li with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[para(2,4):]",
        "[text(2,4):two a | b:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>two a | b</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ca() -> (
    None
):  # originally passed; ol, li with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. two a | b
   two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::   \n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[para(2,4):\n]",
        "[text(2,4):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_d() -> (
    None
):  # originally passed; ol, li with bad second line of table, except in a paragraph and not a list
    """
    TBD
    """

    # Arrange
    source_markdown = """one

two a | b
two point one
"""
    expected_tokens = [
        "[para(1,1):]",
        "[text(1,1):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[text(3,1):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<p>one</p>
<p>two a | b
two point one</p>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_e() -> (
    None
):  # originally passed; ol, li with bad second line of table, except in a bq and not a list
    """
    TBD
    """

    # Arrange
    source_markdown = """> one
> two a | b
> two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> \n> \n]",
        "[para(1,3):\n\n]",
        "[text(1,3):one\ntwo a | b\ntwo point one::\n\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<p>one
two a | b
two point one</p>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_g() -> (
    None
):  # originally passed; ol, li, line with text, with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. two point zero
   two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n   \n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[para(3,4):\n]",
        "[text(3,4):two point zero\ntwo a | b::\n]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<p>two point zero
two a | b</p>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
        config_map=TABLES_CONFIG_MAP,
        show_debug=True,
    )


def test_extra_issue_1756_parse_h() -> (
    None
):  # ol, bl, li, ol with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. 1. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[olist(3,4):.:1:6:   :]",
        "[para(3,7):]",
        "[text(3,7):two a | b:]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<ol>
<li>two a | b</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ha() -> (
    None
):  # ol, li, ol with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. 1. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[olist(2,4):.:1:6:   :]",
        "[para(2,7):]",
        "[text(2,7):two a | b:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<ol>
<li>two a | b</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
        config_map=TABLES_CONFIG_MAP,
        show_debug=False,
    )


def test_extra_issue_1756_parse_hb() -> (
    None
):  # ol, bl, li, ol with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. 1. two a | b
      two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[olist(3,4):.:1:6:   :      \n]",
        "[para(3,7):\n]",
        "[text(3,7):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<ol>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_hc() -> (
    None
):  # ol, li, ol with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. 1. two a | b
      two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[olist(2,4):.:1:6:   :      \n]",
        "[para(2,7):\n]",
        "[text(2,7):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<ol>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ix() -> (
    None
):  # ol, bl, li, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. > two a | b
   > two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[block-quote(3,4):   :   > \n   > \n]",
        "[para(3,6):\n]",
        "[text(3,6):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(5,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


@pytest.mark.skip("https://github.com/jackdewinter/pymarkdown/issues/1780")
def test_extra_issue_1756_parse_ixa() -> (
    None
):  # ol, bl, li, bq for first line of table, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. > two a | b
     two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n\n   \n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[block-quote(3,4):   :   > \n\n]",
        "[para(3,6):\n  ]",
        "[text(3,6):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(5,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ia() -> (
    None
):  # ol, li, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > two a | b
   > two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :   > \n   > \n]",
        "[para(2,6):\n]",
        "[text(2,6):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


@pytest.mark.skip("https://github.com/jackdewinter/pymarkdown/issues/1780")
def test_extra_issue_1756_parse_iaa() -> (
    None
):  # ol, li, bq for first line of table, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > two a | b
     two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n   \n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :   > \n\n]",
        "[para(2,6):\n  ]",
        "[text(2,6):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ib() -> (
    None
):  # ol, bl, li, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one

2. > two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[li(3,1):3::2]",
        "[block-quote(3,4):   :   > \n]",
        "[para(3,6):]",
        "[text(3,6):two a | b:]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<p>one</p>
</li>
<li>
<blockquote>
<p>two a | b</p>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ic() -> (
    None
):  # ol, li, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :   > \n]",
        "[para(2,6):]",
        "[text(2,6):two a | b:]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<p>two a | b</p>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_j() -> (
    None
):  # ol within bq, bl, li, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
>
> 2. two a | b
>    two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n>\n> \n> ]",
        "[olist(1,3):.:1:5::\n   ]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[BLANK(2,2):]",
        "[li(3,3):5::2]",
        "[para(3,6):\n]",
        "[text(3,6):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>
<p>one</p>
</li>
<li>
<p>two a | b
two point one</p>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_ja() -> (
    None
):  # ol within bq, li, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
> 2. two a | b
>    two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> \n> ]",
        "[olist(1,3):.:1:5::   ]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[li(2,3):5::2]",
        "[para(2,6):\n]",
        "[text(2,6):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_jaa() -> (
    None
):  # ol within bq, li, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
> 2. two a | b
     two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> \n]",
        "[olist(1,3):.:1:5::     ]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[li(2,3):5::2]",
        "[para(2,6):\n]",
        "[text(2,6):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
        config_map=TABLES_CONFIG_MAP,
        show_debug=True,
    )


def test_extra_issue_1756_parse_jb() -> (
    None
):  # ol within bq, bl, li, with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
>
> 2. two a | b
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n>\n> ]",
        "[olist(1,3):.:1:5::]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[BLANK(2,2):]",
        "[li(3,3):5::2]",
        "[para(3,6):]",
        "[text(3,6):two a | b:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>
<p>one</p>
</li>
<li>
<p>two a | b</p>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_jc() -> (
    None
):  # ol within bq, li, with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
> 2. two a | b
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> ]",
        "[olist(1,3):.:1:5:]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[li(2,3):5::2]",
        "[para(2,6):]",
        "[text(2,6):two a | b:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>one</li>
<li>two a | b</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_oloo_x() -> (
    None
):  # ol, li, ol, ol with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. 1. 1. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[olist(2,4):.:1:6:   ]",
        "[olist(2,7):.:1:9:      :]",
        "[para(2,10):]",
        "[text(2,10):two a | b:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<ol>
<li>
<ol>
<li>two a | b</li>
</ol>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_oloo_a() -> (
    None
):  # ol, li, ol, ol with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. 1. 1. two a | b
         two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[olist(2,4):.:1:6:   ]",
        "[olist(2,7):.:1:9:      :         \n]",
        "[para(2,10):\n]",
        "[text(2,10):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<ol>
<li>
<ol>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_oolo_x() -> (
    None
):  # ol, ol, li, ol with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. 1. one
   2. 1. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[olist(1,4):.:1:6:   ]",
        "[para(1,7):]",
        "[text(1,7):one:]",
        "[end-para:::True]",
        "[li(2,4):6:   :2]",
        "[olist(2,7):.:1:9:      :]",
        "[para(2,10):]",
        "[text(2,10):two a | b:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<ol>
<li>one</li>
<li>
<ol>
<li>two a | b</li>
</ol>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_oolo_a() -> (
    None
):  # ol, ol, li, ol with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. 1. one
   2. 1. two a | b
         two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[olist(1,4):.:1:6:   ]",
        "[para(1,7):]",
        "[text(1,7):one:]",
        "[end-para:::True]",
        "[li(2,4):6:   :2]",
        "[olist(2,7):.:1:9:      :         \n]",
        "[para(2,10):\n]",
        "[text(2,10):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<ol>
<li>one</li>
<li>
<ol>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_oool_x() -> (
    None
):  # ol, ol, ol, li, with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. 1. 1. one
      2. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[olist(1,4):.:1:6:   ]",
        "[olist(1,7):.:1:9:      :]",
        "[para(1,10):]",
        "[text(1,10):one:]",
        "[end-para:::True]",
        "[li(2,7):9:      :2]",
        "[para(2,10):]",
        "[text(2,10):two a | b:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<ol>
<li>
<ol>
<li>one</li>
<li>two a | b</li>
</ol>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_oool_a() -> (
    None
):  # ol, ol, ol, li, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. 1. 1. one
      2. two a | b
         two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[olist(1,4):.:1:6:   ]",
        "[olist(1,7):.:1:9:      :         \n]",
        "[para(1,10):]",
        "[text(1,10):one:]",
        "[end-para:::True]",
        "[li(2,7):9:      :2]",
        "[para(2,10):\n]",
        "[text(2,10):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<ol>
<li>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olbo_x() -> (
    None
):  # ol, li, bq, ol with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > 1. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :   > ]",
        "[olist(2,6):.:1:8:]",
        "[para(2,9):]",
        "[text(2,9):two a | b:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<ol>
<li>two a | b</li>
</ol>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olbo_a() -> (
    None
):  # ol, li, bq, ol with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > 1. two a | b
   >    two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :   > \n   > ]",
        "[olist(2,6):.:1:8::   ]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<ol>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olbo_b() -> (
    None
):  # ol, li, bq, ol with bq present for first line of table, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > 1. two a | b
        two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :   > \n]",
        "[olist(2,6):.:1:8::        ]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<ol>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
        config_map=TABLES_CONFIG_MAP,
        show_debug=True,
    )


def test_extra_issue_1756_parse_obol_x() -> (
    None
):  # ol, bq, ol, li with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. > 1.
   > 2. two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[block-quote(1,4):   :   > \n   > ]",
        "[olist(1,6):.:1:8:]",
        "[BLANK(1,8):]",
        "[li(2,6):8::2]",
        "[para(2,9):]",
        "[text(2,9):two a | b:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<blockquote>
<ol>
<li></li>
<li>two a | b</li>
</ol>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_obol_a() -> (
    None
):  # ol, bq, ol, li with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. > 1.
   > 2. two a | b
   >    two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[block-quote(1,4):   :   > \n   > \n   > ]",
        "[olist(1,6):.:1:8::   ]",
        "[BLANK(1,8):]",
        "[li(2,6):8::2]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<blockquote>
<ol>
<li></li>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_obol_b() -> (
    None
):  # ol, bq, ol, li with bq present for first line of table, with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. > 1.
   > 2. two a | b
        two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::]",
        "[block-quote(1,4):   :   > \n   > \n]",
        "[olist(1,6):.:1:8::        ]",
        "[BLANK(1,8):]",
        "[li(2,6):8::2]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>
<blockquote>
<ol>
<li></li>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olob_x() -> (
    None
):  # ol, li, ol, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. 1. > two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[olist(2,4):.:1:6:   :]",
        "[block-quote(2,7):      :      > \n]",
        "[para(2,9):]",
        "[text(2,9):two a | b:]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<ol>
<li>
<blockquote>
<p>two a | b</p>
</blockquote>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olob_a() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. 1. > two a | b
      > two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[olist(2,4):.:1:6:   :\n]",
        "[block-quote(2,7):      :      > \n      > \n]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<ol>
<li>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olob_b() -> (
    None
):  # ol, li, ol, bq present for first line of table,  with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. 1. > two a | b
        two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[olist(2,4):.:1:6:   :      \n\n]",
        "[block-quote(2,7):      :      > \n\n]",
        "[para(2,9):\n  ]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<ol>
<li>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</li>
</ol>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olbb_x() -> (
    None
):  # ol, li, ol, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > > two a | b
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :]",
        "[block-quote(2,6):   :   > > \n]",
        "[para(2,8):]",
        "[text(2,8):two a | b:]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<blockquote>
<p>two a | b</p>
</blockquote>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olbb_a() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > > two a | b
   > > two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :]",
        "[block-quote(2,6):   :   > > \n   > > \n]",
        "[para(2,8):\n]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


@pytest.mark.skip("https://github.com/jackdewinter/pymarkdown/issues/1780")
def test_extra_issue_1756_parse_olbb_b() -> (
    None
):  # ol, li, ol, bq with bad second line of table, both bq missing
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > > two a | b
       two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n   \n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :]",
        "[block-quote(2,6):   :   > > \n\n]",
        "[para(2,8):\n    ]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olbb_c() -> (
    None
):  # ol, li, ol, bq with bad second line of table, first bq missing
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > > two a | b
     > two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :]",
        "[block-quote(2,6):   :   > > \n     > \n]",
        "[para(2,8):\n]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_olbb_d() -> (
    None
):  # ol, li, ol, bq with bad second line of table, second bq missing
    """
    TBD
    """

    # Arrange
    source_markdown = """1. one
2. > > two a | b
   >   two point one
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::\n\n\n]",
        "[para(1,4):]",
        "[text(1,4):one:]",
        "[end-para:::True]",
        "[li(2,1):3::2]",
        "[block-quote(2,4):   :]",
        "[block-quote(2,6):   :   > > \n   > \n]",
        "[para(2,8):\n  ]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>one</li>
<li>
<blockquote>
<blockquote>
<p>two a | b
two point one</p>
</blockquote>
</blockquote>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bolo_x() -> (
    None
):  # bq, ol, li, ol, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
> 2. 1. two a | b
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> ]",
        "[olist(1,3):.:1:5:]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[li(2,3):5::2]",
        "[olist(2,6):.:1:8:   ]",
        "[para(2,9):]",
        "[text(2,9):two a | b:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>one</li>
<li>
<ol>
<li>two a | b</li>
</ol>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bolo_a() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
> 2. 1. two a | b
>       two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> \n> ]",
        "[olist(1,3):.:1:5:]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[li(2,3):5::2]",
        "[olist(2,6):.:1:8:   :      ]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>one</li>
<li>
<ol>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bolo_b() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. one
> 2. 1. two a | b
        two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> \n]",
        "[olist(1,3):.:1:5:]",
        "[para(1,6):]",
        "[text(1,6):one:]",
        "[end-para:::True]",
        "[li(2,3):5::2]",
        "[olist(2,6):.:1:8:   :        ]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>one</li>
<li>
<ol>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bool_x() -> (
    None
):  # bq, ol, li, ol, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. 1. one
>    2. two a | b
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> ]",
        "[olist(1,3):.:1:5:]",
        "[olist(1,6):.:1:8:   ]",
        "[para(1,9):]",
        "[text(1,9):one:]",
        "[end-para:::True]",
        "[li(2,6):8:   :2]",
        "[para(2,9):]",
        "[text(2,9):two a | b:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>
<ol>
<li>one</li>
<li>two a | b</li>
</ol>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bool_a() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. 1. one
>    2. two a | b
>       two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> \n> ]",
        "[olist(1,3):.:1:5:]",
        "[olist(1,6):.:1:8:   :      ]",
        "[para(1,9):]",
        "[text(1,9):one:]",
        "[end-para:::True]",
        "[li(2,6):8:   :2]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bool_b() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. 1. one
>    2. two a | b
        two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n> \n]",
        "[olist(1,3):.:1:5:]",
        "[olist(1,6):.:1:8:   :        ]",
        "[para(1,9):]",
        "[text(1,9):one:]",
        "[end-para:::True]",
        "[li(2,6):8:   :2]",
        "[para(2,9):\n]",
        "[text(2,9):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bbol_x() -> (
    None
):  # bq, ol, li, ol, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> > 1. one
> > 2. two a | b
"""
    expected_tokens = [
        "[block-quote(1,1)::]",
        "[block-quote(1,3)::> > \n> > ]",
        "[olist(1,5):.:1:7:]",
        "[para(1,8):]",
        "[text(1,8):one:]",
        "[end-para:::True]",
        "[li(2,5):7::2]",
        "[para(2,8):]",
        "[text(2,8):two a | b:]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
    ]
    expected_gfm = """<blockquote>
<blockquote>
<ol>
<li>one</li>
<li>two a | b</li>
</ol>
</blockquote>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bbol_a() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> > 1. one
> > 2. two a | b
> >    two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::]",
        "[block-quote(1,3)::> > \n> > \n> > ]",
        "[olist(1,5):.:1:7::   ]",
        "[para(1,8):]",
        "[text(1,8):one:]",
        "[end-para:::True]",
        "[li(2,5):7::2]",
        "[para(2,8):\n]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<blockquote>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bbol_b() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> > 1. one
> > 2. two a | b
       two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::]",
        "[block-quote(1,3)::> > \n> > \n]",
        "[olist(1,5):.:1:7::       ]",
        "[para(1,8):]",
        "[text(1,8):one:]",
        "[end-para:::True]",
        "[li(2,5):7::2]",
        "[para(2,8):\n]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<blockquote>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bbol_c() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> > 1. one
> > 2. two a | b
>      two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::]",
        "[block-quote(1,3)::> > \n> > \n> ]",
        "[olist(1,5):.:1:7::     ]",
        "[para(1,8):]",
        "[text(1,8):one:]",
        "[end-para:::True]",
        "[li(2,5):7::2]",
        "[para(2,8):\n]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<blockquote>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bbol_d() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> > 1. one
> > 2. two a | b
  >    two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::]",
        "[block-quote(1,3)::> > \n> > \n  > ]",
        "[olist(1,5):.:1:7::   ]",
        "[para(1,8):]",
        "[text(1,8):one:]",
        "[end-para:::True]",
        "[li(2,5):7::2]",
        "[para(2,8):\n]",
        "[text(2,8):two a | b\ntwo point one::\n]",
        "[end-para:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<blockquote>
<ol>
<li>one</li>
<li>two a | b
two point one</li>
</ol>
</blockquote>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bolb_x() -> (
    None
):  # bq, ol, li, ol, bq with only first line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. > one
> 2. > two a | b
"""
    expected_tokens = [
        "[block-quote(1,1)::> ]",
        "[olist(1,3):.:1:5::]",
        "[block-quote(1,6)::> \n> \n]",
        "[para(1,8):\n]",
        "[text(1,8):one\n2. \a>\a&gt;\a two a | b::\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>
<blockquote>
<p>one
2. &gt; two a | b</p>
</blockquote>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1756_parse_bolb_a() -> (
    None
):  # ol, li, ol, bq with bad second line of table
    """
    TBD
    """

    # Arrange
    source_markdown = """> 1. > one
> 2. > two a | b
>      two point one
"""
    expected_tokens = [
        "[block-quote(1,1)::> ]",
        "[olist(1,3):.:1:5::\n   þ]",
        "[block-quote(1,6)::> \n> \n> \n]",
        "[para(1,8):\n\n  ]",
        "[text(1,8):one\n2. \a>\a&gt;\a two a | b\ntwo point one::\n\n]",
        "[end-para:::True]",
        "[end-block-quote:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>
<blockquote>
<p>one
2. &gt; two a | b
two point one</p>
</blockquote>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


@pytest.mark.parametrize(
    "marker, list_tag, start_token, end_token, text_column",
    [
        ("-", "ul", "[ulist(2,1):-::2::]", "[end-ulist:::True]", 3),
        ("1.", "ol", "[olist(2,1):.:1:3::]", "[end-olist:::True]", 4),
    ],
)
def test_possible_table_header_followed_by_list(
    marker: str, list_tag: str, start_token: str, end_token: str, text_column: int
) -> None:
    """A list interrupts a paragraph containing a pipe, even with tables enabled."""
    source_markdown = f"Use a | b here:\n{marker} first\n"
    expected_tokens = [
        "[para(1,1):]",
        "[text(1,1):Use a | b here::]",
        "[end-para:::True]",
        start_token,
        f"[para(2,{text_column}):]",
        f"[text(2,{text_column}):first:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        end_token,
    ]
    expected_gfm = f"""<p>Use a | b here:</p>
<{list_tag}>
<li>first</li>
</{list_tag}>"""

    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )
