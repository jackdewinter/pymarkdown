"""
Extra tests.
"""

from test.utils import act_and_assert


def test_extra_issue_1760_xx() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg
)](https://example.com)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[link(3,1):inline:https://example.com:::::![Badge](https://example.com/badge.svg\n):False::::]",
        "[image(3,2):inline:https://example.com/badge.svg::Badge::::Badge:False:::\n:]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com"><img src="https://example.com/badge.svg" alt="Badge" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xa() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg)](https://example.com
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[link(3,1):inline:https://example.com:::::![Badge](https://example.com/badge.svg):False:::\n:]",
        "[image(3,2):inline:https://example.com/badge.svg::Badge::::Badge:False::::]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com"><img src="https://example.com/badge.svg" alt="Badge" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xb() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg)](https://example.com "abc"
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge](https://example.com/badge.svg):False:":: :\n]',
        "[image(3,2):inline:https://example.com/badge.svg::Badge::::Badge:False::::]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xc() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg)](https://example.com
"abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge](https://example.com/badge.svg):False:"::\n:]',
        "[image(3,2):inline:https://example.com/badge.svg::Badge::::Badge:False::::]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xd() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg)](
https://example.com "abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge](https://example.com/badge.svg):False:":\n: :]',
        "[image(3,2):inline:https://example.com/badge.svg::Badge::::Badge:False::::]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xe() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg)
](https://example.com "abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge](https://example.com/badge.svg)\n:False:":: :]',
        "[image(3,2):inline:https://example.com/badge.svg::Badge::::Badge:False::::]",
        "[text(3,41):\n::\n]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge" />
</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xf() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg "def"
)](https://example.com "abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge](https://example.com/badge.svg "def"\n):False:":: :]',
        '[image(3,2):inline:https://example.com/badge.svg:def:Badge::::Badge:False:":: :\n]',
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge" title="def" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xg() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg
"def" )](https://example.com "abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge](https://example.com/badge.svg\n"def" ):False:":: :]',
        '[image(3,2):inline:https://example.com/badge.svg:def:Badge::::Badge:False:"::\n: ]',
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge" title="def" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xh() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge](
https://example.com/badge.svg "def")](https://example.com "abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge](\nhttps://example.com/badge.svg "def"):False:":: :]',
        '[image(3,2):inline:https://example.com/badge.svg:def:Badge::::Badge:False:":\n: :]',
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge" title="def" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_xi() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[![Badge
Me](https://example.com/badge.svg "def")](https://example.com "abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com:abc::::![Badge\nMe](https://example.com/badge.svg "def"):False:":: :]',
        '[image(3,2):inline:https://example.com/badge.svg:def:Badge\nMe::::Badge\nMe:False:":: :]',
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc"><img src="https://example.com/badge.svg" alt="Badge
Me" title="def" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_ax() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

![Badge](https://example.com/badge.svg
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[image(3,1):inline:https://example.com/badge.svg::Badge::::Badge:False:::\n:]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><img src="https://example.com/badge.svg" alt="Badge" /></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_aa() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

![Badge](https://example.com/badge.svg
"abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[image(3,1):inline:https://example.com/badge.svg:abc:Badge::::Badge:False:"::\n:]',
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><img src="https://example.com/badge.svg" alt="Badge" title="abc" /></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_ab() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

![Badge](https://example.com/badge.svg "abc"
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[image(3,1):inline:https://example.com/badge.svg:abc:Badge::::Badge:False:":: :\n]',
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><img src="https://example.com/badge.svg" alt="Badge" title="abc" /></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_ac() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

![Badge](
https://example.com/badge.svg)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[image(3,1):inline:https://example.com/badge.svg::Badge::::Badge:False::\n::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><img src="https://example.com/badge.svg" alt="Badge" /></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_ad() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

![Badge
Me](https://example.com/badge.svg)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[image(3,1):inline:https://example.com/badge.svg::Badge\nMe::::Badge\nMe:False::::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><img src="https://example.com/badge.svg" alt="Badge
Me" /></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_bx() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[Badge](https://example.com/badge.svg
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[link(3,1):inline:https://example.com/badge.svg:::::Badge:False:::\n:]",
        "[text(3,2):Badge:]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com/badge.svg">Badge</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_ba() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[Badge](https://example.com/badge.svg "abc"
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com/badge.svg:abc::::Badge:False:":: :\n]',
        "[text(3,2):Badge:]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com/badge.svg" title="abc">Badge</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_bb() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[Badge](https://example.com/badge.svg
"abc")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        '[link(3,1):inline:https://example.com/badge.svg:abc::::Badge:False:"::\n:]',
        "[text(3,2):Badge:]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com/badge.svg" title="abc">Badge</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_bc() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[Badge](
https://example.com/badge.svg)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[link(3,1):inline:https://example.com/badge.svg:::::Badge:False::\n::]",
        "[text(3,2):Badge:]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com/badge.svg">Badge</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_bd() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[Badge
Me](https://example.com/badge.svg)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[link(3,1):inline:https://example.com/badge.svg:::::Badge\nMe:False::::]",
        "[text(3,2):Badge\nMe::\n]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com/badge.svg">Badge
Me</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_ca() -> None:
    """
    An inline link inside of an inline link should parse as plain text for the outer "link".
    """

    # Arrange
    source_markdown = """# Title

[[Badge](https://example.com/badge.svg
)](https://example.com)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n]",
        "[text(3,1):[:]",
        "[link(3,2):inline:https://example.com/badge.svg:::::Badge:False:::\n:]",
        "[text(3,3):Badge:]",
        "[end-link::]",
        "[text(4,2):](https://example.com):]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p>[<a href="https://example.com/badge.svg">Badge</a>](https://example.com)</p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_cb() -> None:
    """
    An inline image inside of an inline link with no newlines should parse fine.
    """

    # Arrange
    source_markdown = """# Title

[![Badge](https://example.com/badge.svg)](https://example.com)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):]",
        "[link(3,1):inline:https://example.com:::::![Badge](https://example.com/badge.svg):False::::]",
        "[image(3,2):inline:https://example.com/badge.svg::Badge::::Badge:False::::]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com"><img src="https://example.com/badge.svg" alt="Badge" /></a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_cc() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[abc](https://example.com "abc"
)![Badge](
https://example.com/badge.svg "def")
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n\n]",
        '[link(3,1):inline:https://example.com:abc::::abc:False:":: :\n]',
        "[text(3,2):abc:]",
        "[end-link::]",
        '[image(4,2):inline:https://example.com/badge.svg:def:Badge::::Badge:False:":\n: :]',
        "[end-para:::True]",
        "[BLANK(6,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="abc">abc</a><img src="https://example.com/badge.svg" alt="Badge" title="def" /></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_cd() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

![Badge](https://example.com/badge.svg
)[abc](https://example.com "abc"
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n\n]",
        "[image(3,1):inline:https://example.com/badge.svg::Badge::::Badge:False:::\n:]",
        '[link(4,2):inline:https://example.com:abc::::abc:False:":: :\n]',
        "[text(4,3):abc:]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(6,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><img src="https://example.com/badge.svg" alt="Badge" /><a href="https://example.com" title="abc">abc</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )


def test_extra_issue_1760_dx() -> None:
    """
    TBD
    """

    # Arrange
    source_markdown = """# Title

[
![Badge
Me](
https://example.com/badge.svg
"an
image"
)
](
https://example.com
"a
link"
)
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[para(3,1):\n\n\n\n\n\n\n\n\n\n\n]",
        '[link(3,1):inline:https://example.com:a\nlink::::\n![Badge\nMe](\nhttps://example.com/badge.svg\n"an\nimage"\n)\n:False:":\n:\n:\n]',
        "[text(3,2):\n::\n]",
        '[image(4,1):inline:https://example.com/badge.svg:an\nimage:Badge\nMe::::Badge\nMe:False:":\n:\n:\n]',
        "[text(9,2):\n::\n]",
        "[end-link::]",
        "[end-para:::True]",
        "[BLANK(15,1):]",
    ]
    expected_gfm = """<h1>Title</h1>
<p><a href="https://example.com" title="a
link">
<img src="https://example.com/badge.svg" alt="Badge
Me" title="an
image" />
</a></p>"""

    # Act & Assert
    act_and_assert(
        source_markdown,
        expected_gfm,
        expected_tokens,
    )
