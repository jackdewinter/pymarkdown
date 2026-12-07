"""
Extra tests.

https://github.com/jackdewinter/pymarkdown/issues/1772

"""

from test.markdown_scanner import MarkdownScanner
from test.pytest_execute import ExpectedResults
from test.utils import act_and_assert, create_temporary_markdown_file
from typing import List

TABLES_CONFIG_MAP = {"extensions": {"markdown-tables": {"enabled": True}}}


def test_extra_issue_1769_scan_x(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    document_source = """# Title

<div>
  <span> | </span>
  <a href="https://example.com">Link</a>
</div>

#### Heading
"""
    with create_temporary_markdown_file(document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
            "scan",
            source_path,
        ]

        expected_results = ExpectedResults(
            return_code=1,
            expected_output=f"""{source_path}:3:1: MD033: Inline HTML [Element: div] (no-inline-html)
{source_path}:8:1: MD001: Heading levels should only increment by one level at a time. [Expected: h2; Actual: h4] (heading-increment,header-increment)""",
        )

        # Act
        execute_results = scanner_default.invoke_main(arguments=supplied_arguments)

    # Assert
    execute_results.assert_results(expected_results=expected_results)


def test_extra_issue_1769_parse_x() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

<div>
  <span> | </span>
  <a href="https://example.com">Link</a>
</div>

#### Heading
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[html-block(3,1)]",
        '[text(3,1):<div>\n  <span> | </span>\n  <a href="https://example.com">Link</a>\n</div>:]',
        "[end-html-block:::False]",
        "[BLANK(7,1):]",
        "[atx(8,1):4:0:]",
        "[text(8,6):Heading: ]",
        "[end-atx::]",
        "[BLANK(9,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<div>
  <span> | </span>
  <a href="https://example.com">Link</a>
</div>
<h4>Heading</h4>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1769_fix_x(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

<div>
  <span> | </span>
  <a href="https://example.com">Link</a>
</div>

#### Heading
"""
    expected_fixed_document_source = """# Title

<div>
  <span> | </span>
  <a href="https://example.com">Link</a>
</div>

## Heading
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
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


def test_extra_issue_1769_parse_a() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

<div>
  [fred]: /fred
</div>

[fred]

#### Heading
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[html-block(3,1)]",
        "[text(3,1):<div>\n  [fred]: /fred\n</div>:]",
        "[end-html-block:::False]",
        "[BLANK(6,1):]",
        "[para(7,1):]",
        "[text(7,1):[fred]:]",
        "[end-para:::True]",
        "[BLANK(8,1):]",
        "[atx(9,1):4:0:]",
        "[text(9,6):Heading: ]",
        "[end-atx::]",
        "[BLANK(10,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<div>
  [fred]: /fred
</div>
<p>[fred]</p>
<h4>Heading</h4>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1769_fix_a(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

<div>
  [fred]: /fred
</div>

[fred]

#### Heading
"""
    expected_fixed_document_source = """# Title

<div>
  [fred]: /fred
</div>

[fred]

## Heading
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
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


def test_extra_issue_1769_parse_b() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

```text
  [fred]: /fred
```

[fred]

#### Heading
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[fcode-block(3,1):`:3:text:::::]",
        "[text(4,3):[fred]: /fred:  ]",
        "[end-fcode-block:::3:False]",
        "[BLANK(6,1):]",
        "[para(7,1):]",
        "[text(7,1):[fred]:]",
        "[end-para:::True]",
        "[BLANK(8,1):]",
        "[atx(9,1):4:0:]",
        "[text(9,6):Heading: ]",
        "[end-atx::]",
        "[BLANK(10,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<pre><code class="language-text">  [fred]: /fred
</code></pre>
<p>[fred]</p>
<h4>Heading</h4>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1769_fix_b(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

```text
  [fred]: /fred
```

[fred]

#### Heading
"""
    expected_fixed_document_source = """# Title

```text
  [fred]: /fred
```

[fred]

## Heading
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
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


def test_extra_issue_1769_parse_c() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

```text
  abc | def
```

[fred]

#### Heading
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[fcode-block(3,1):`:3:text:::::]",
        "[text(4,3):abc | def:  ]",
        "[end-fcode-block:::3:False]",
        "[BLANK(6,1):]",
        "[para(7,1):]",
        "[text(7,1):[fred]:]",
        "[end-para:::True]",
        "[BLANK(8,1):]",
        "[atx(9,1):4:0:]",
        "[text(9,6):Heading: ]",
        "[end-atx::]",
        "[BLANK(10,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<pre><code class="language-text">  abc | def
</code></pre>
<p>[fred]</p>
<h4>Heading</h4>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1769_fix_c(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

```text
  abc | def
```

[fred]

#### Heading
"""
    expected_fixed_document_source = """# Title

```text
  abc | def
```

[fred]

## Heading
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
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


def test_extra_issue_1769_parse_d() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

```text
  | abc | def |
```

[fred]

#### Heading
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[fcode-block(3,1):`:3:text:::::]",
        "[text(4,3):| abc | def |:  ]",
        "[end-fcode-block:::3:False]",
        "[BLANK(6,1):]",
        "[para(7,1):]",
        "[text(7,1):[fred]:]",
        "[end-para:::True]",
        "[BLANK(8,1):]",
        "[atx(9,1):4:0:]",
        "[text(9,6):Heading: ]",
        "[end-atx::]",
        "[BLANK(10,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<pre><code class="language-text">  | abc | def |
</code></pre>
<p>[fred]</p>
<h4>Heading</h4>"""

    # Act & Assert
    act_and_assert(
        source_markdown, expected_gfm, expected_tokens, config_map=TABLES_CONFIG_MAP
    )


def test_extra_issue_1769_fix_d(
    scanner_default: MarkdownScanner,
) -> None:
    """
    TBD
    """

    # Arrange
    original_document_source = """# Title

```text
  | abc | def |
```

[fred]

#### Heading
"""
    expected_fixed_document_source = """# Title

```text
  | abc | def |
```

[fred]

## Heading
"""
    with create_temporary_markdown_file(original_document_source) as source_path:
        supplied_arguments: List[str] = [
            "--enable-extensions",
            "markdown-tables",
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
