"""
Extra tests.

https://github.com/jackdewinter/pymarkdown/issues/1759
"""

from test.utils import act_and_assert


def test_extra_issue_1759_issue() -> None:
    """
    The document from the issue: six spaces is not a sub-list.
    """

    # Arrange
    source_markdown = """# Title

- parent
      - not a sub-list
"""
    expected_tokens = [
        "[atx(1,1):1:0:]",
        "[text(1,3):Title: ]",
        "[end-atx::]",
        "[BLANK(2,1):]",
        "[ulist(3,1):-::2::  \n]",
        "[para(3,3):\n    ]",
        "[text(3,3):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(5,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<h1>Title</h1>
<ul>
<li>parent
- not a sub-list</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ul_6() -> None:
    """
    Six spaces under a bullet item is paragraph continuation text.
    """

    # Arrange
    source_markdown = """- parent
      - not a sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2::  \n]",
        "[para(1,3):\n    ]",
        "[text(1,3):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>parent
- not a sub-list</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ul_7() -> None:
    """
    Seven spaces under a bullet item is paragraph continuation text.
    """

    # Arrange
    source_markdown = """- parent
       - not a sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2::  \n]",
        "[para(1,3):\n     ]",
        "[text(1,3):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>parent
- not a sub-list</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ul_5() -> None:
    """
    Five spaces under a bullet item still starts a sub-list.
    """

    # Arrange
    source_markdown = """- parent
     - sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2:]",
        "[para(1,3):]",
        "[text(1,3):parent:]",
        "[end-para:::True]",
        "[ulist(2,6):-::7:     :]",
        "[para(2,8):]",
        "[text(2,8):sub-list:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>parent
<ul>
<li>sub-list</li>
</ul>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ol_7() -> None:
    """
    Seven spaces under an ordered item is paragraph continuation text.
    """

    # Arrange
    source_markdown = """1. parent
       - not a sub-list
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::   \n]",
        "[para(1,4):\n    ]",
        "[text(1,4):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>parent
- not a sub-list</li>
</ol>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ol_8() -> None:
    """
    Eight spaces under an ordered item is paragraph continuation text.
    """

    # Arrange
    source_markdown = """1. parent
        - not a sub-list
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::   \n]",
        "[para(1,4):\n     ]",
        "[text(1,4):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>parent
- not a sub-list</li>
</ol>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ol_9() -> None:
    """
    Nine spaces under an ordered item is paragraph continuation text.
    """

    # Arrange
    source_markdown = """1. parent
         - not a sub-list
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::   \n]",
        "[para(1,4):\n      ]",
        "[text(1,4):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>parent
- not a sub-list</li>
</ol>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ol_6() -> None:
    """
    Six spaces under an ordered item still starts a sub-list.
    """

    # Arrange
    source_markdown = """1. parent
      - sub-list
"""
    expected_tokens = [
        "[olist(1,1):.:1:3:]",
        "[para(1,4):]",
        "[text(1,4):parent:]",
        "[end-para:::True]",
        "[ulist(2,7):-::8:      :]",
        "[para(2,9):]",
        "[text(2,9):sub-list:]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>parent
<ul>
<li>sub-list</li>
</ul>
</li>
</ol>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ul_ol_child() -> None:
    """
    An ordered marker six spaces under a bullet item is not a sub-list.
    """

    # Arrange
    source_markdown = """- parent
      1. not a sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2::  \n]",
        "[para(1,3):\n    ]",
        "[text(1,3):parent\n1. not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>parent
1. not a sub-list</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_nested() -> None:
    """
    Four columns past the content of a nested item is not a sub-list.
    """

    # Arrange
    source_markdown = """- a
  - b
        - not a sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2:]",
        "[para(1,3):]",
        "[text(1,3):a:]",
        "[end-para:::True]",
        "[ulist(2,3):-::4:  :    \n]",
        "[para(2,5):\n    ]",
        "[text(2,5):b\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-ulist:::True]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>a
<ul>
<li>b
- not a sub-list</li>
</ul>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_nested_ok() -> None:
    """
    Three columns past the content of a nested item starts a sub-list.
    """

    # Arrange
    source_markdown = """- a
  - b
       - sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2:]",
        "[para(1,3):]",
        "[text(1,3):a:]",
        "[end-para:::True]",
        "[ulist(2,3):-::4:  ]",
        "[para(2,5):]",
        "[text(2,5):b:]",
        "[end-para:::True]",
        "[ulist(3,8):-::9:       :]",
        "[para(3,10):]",
        "[text(3,10):sub-list:]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-ulist:::True]",
        "[end-ulist:::True]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>a
<ul>
<li>b
<ul>
<li>sub-list</li>
</ul>
</li>
</ul>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_latest_item() -> None:
    """
    The indent is measured from the content of the latest list item.
    """

    # Arrange
    source_markdown = """-   a
- b
      - c
"""
    expected_tokens = [
        "[ulist(1,1):-::4::  \n]",
        "[para(1,5):]",
        "[text(1,5):a:]",
        "[end-para:::True]",
        "[li(2,1):2::]",
        "[para(2,3):\n    ]",
        "[text(2,3):b\n- c::\n]",
        "[end-para:::True]",
        "[BLANK(4,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>a</li>
<li>b
- c</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_tab() -> None:
    """
    A tab counts to the next tab stop when measuring the indent.
    """

    # Arrange
    source_markdown = """- parent
\t  - not a sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2::\n]",
        "[para(1,3):\n\t  ]",
        "[text(1,3):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>parent
- not a sub-list</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_two_tabs() -> None:
    """
    Each tab before the marker counts to its tab stop, not as one column.
    """

    # Arrange
    source_markdown = """- parent
\t\t- not a sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2::\n]",
        "[para(1,3):\n\t\t]",
        "[text(1,3):parent\n- not a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>parent
- not a sub-list</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_two_tabs_blank() -> None:
    """
    After a blank line, two tabs before the marker make it indented code in the item.
    """

    # Arrange
    source_markdown = """- parent

\t\t- code
"""
    expected_tokens = [
        "[ulist(1,1):-::2::\n\n]",
        "[para(1,3):]",
        "[text(1,3):parent:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[icode-block(3,7):\t\t:]",
        "[text(3,7):\a\x03\a  \a- code:]",
        "[end-icode-block:::True]",
        "[BLANK(4,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>
<p>parent</p>
<pre><code>  - code
</code></pre>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ul_tab_after_marker() -> None:
    """
    A marker followed by a tab is paragraph continuation text as well.
    """

    # Arrange
    source_markdown = """- parent
      -\tnot a sub-list
"""
    expected_tokens = [
        "[ulist(1,1):-::2::  \n]",
        "[para(1,3):\n    ]",
        "[text(1,3):parent\n-\tnot a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>parent
-\tnot a sub-list</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_ol_tab_after_marker() -> None:
    """
    An ordered marker followed by a tab is paragraph continuation text as well.
    """

    # Arrange
    source_markdown = """1. parent
       1.\tnot a sub-list
"""
    expected_tokens = [
        "[olist(1,1):.:1:3::   \n]",
        "[para(1,4):\n    ]",
        "[text(1,4):parent\n1.\tnot a sub-list::\n]",
        "[end-para:::True]",
        "[BLANK(3,1):]",
        "[end-olist:::True]",
    ]
    expected_gfm = """<ol>
<li>parent
1.\tnot a sub-list</li>
</ol>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_blank() -> None:
    """
    After a blank line, the marker is an indented code block in the item.
    """

    # Arrange
    source_markdown = """- parent

      - code
"""
    expected_tokens = [
        "[ulist(1,1):-::2::\n  \n]",
        "[para(1,3):]",
        "[text(1,3):parent:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[icode-block(3,7):    :]",
        "[text(3,7):- code:]",
        "[end-icode-block:::True]",
        "[BLANK(4,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>
<p>parent</p>
<pre><code>- code
</code></pre>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_blank_tabs_wide_item() -> None:
    """
    The same with tabs in front, when the item's content starts at a tab stop.
    """

    # Arrange
    source_markdown = """-   parent

\t\t- code
"""
    expected_tokens = [
        "[ulist(1,1):-::4::\n\t\n]",
        "[para(1,5):]",
        "[text(1,5):parent:]",
        "[end-para:::True]",
        "[BLANK(2,1):]",
        "[icode-block(3,9):\t:]",
        "[text(3,9):- code:]",
        "[end-icode-block:::True]",
        "[BLANK(4,1):]",
        "[end-ulist:::True]",
    ]
    expected_gfm = """<ul>
<li>
<p>parent</p>
<pre><code>- code
</code></pre>
</li>
</ul>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)


def test_extra_issue_1759_bq_shifted_prefix() -> None:
    """
    A block quote prefix that moves right on the next line still allows a sub-list.
    """

    # Arrange
    source_markdown = """> 1. a
   >       - b
"""
    expected_tokens = [
        "[block-quote(1,1)::> \n   > ]",
        "[olist(1,3):.:1:5:]",
        "[para(1,6):]",
        "[text(1,6):a:]",
        "[end-para:::True]",
        "[ulist(2,12):-::13:      ]",
        "[para(2,14):]",
        "[text(2,14):b:]",
        "[end-para:::True]",
        "[end-ulist:::True]",
        "[end-olist:::True]",
        "[end-block-quote:::True]",
        "[BLANK(3,1):]",
    ]
    expected_gfm = """<blockquote>
<ol>
<li>a
<ul>
<li>b</li>
</ul>
</li>
</ol>
</blockquote>"""

    # Act & Assert
    act_and_assert(source_markdown, expected_gfm, expected_tokens)
