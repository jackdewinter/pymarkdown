"""
Module to provide for an element that can be added to markdown parsing stream.
"""

from enum import Enum
from typing import List, Optional, Union

from typing_extensions import override

from pymarkdown.general.parser_helper import ParserHelper
from pymarkdown.general.position_marker import PositionMarker
from pymarkdown.plugin_manager.bad_plugin_fix_error import BadPluginFixError
from pymarkdown.plugin_manager.plugin_modify_context import PluginModifyContext

# pylint: disable=too-many-lines


class MarkdownTokenClass(Enum):
    """
    Enumeration to provide guidance on what class of token the token is.
    """

    CONTAINER_BLOCK = 0
    LEAF_BLOCK = 1
    INLINE_BLOCK = 2
    SPECIAL = 3


# pylint: disable=too-many-public-methods,too-many-instance-attributes
class MarkdownToken:
    """
    Class to provide for a base encapsulation of the markdown tokens.
    """

    extra_data_separator = ":"

    _end_token_prefix = "end-"
    _end_token_type_id_modifier = 128

    _token_pragma = "pragma"
    _token_pragma_type_id = 1
    _token_end_of_stream = "end-of-stream"
    _token_end_of_stream_type_id = 2

    _token_block_quote = "block-quote"
    _token_block_quote_type_id = 16
    _token_block_quote_end_type_id = (
        _token_block_quote_type_id + _end_token_type_id_modifier
    )
    _token_unordered_list_start = "ulist"
    _token_unordered_list_start_type_id = 17
    _token_unordered_list_start_end_type_id = (
        _token_unordered_list_start_type_id + _end_token_type_id_modifier
    )
    _token_ordered_list_start = "olist"
    _token_ordered_list_start_type_id = 18
    _token_ordered_list_start_end_type_id = (
        _token_ordered_list_start_type_id + _end_token_type_id_modifier
    )
    _token_new_list_item = "li"
    _token_new_list_item_type_id = 19

    _token_blank_line = "BLANK"
    _token_blank_line_type_id = 32
    _token_paragraph = "para"
    _token_paragraph_type_id = 33
    _token_paragraph_end_type_id = (
        _token_paragraph_type_id + _end_token_type_id_modifier
    )
    _token_atx_heading = "atx"
    _token_atx_heading_type_id = 34
    _token_atx_heading_end_type_id = (
        _token_atx_heading_type_id + _end_token_type_id_modifier
    )
    _token_setext_heading = "setext"
    _token_setext_heading_type_id = 35
    _token_setext_heading_end_type_id = (
        _token_setext_heading_type_id + _end_token_type_id_modifier
    )
    _token_thematic_break = "tbreak"
    _token_thematic_break_type_id = 36
    _token_link_reference_definition = "link-ref-def"
    _token_link_reference_definition_type_id = 37
    _token_html_block = "html-block"
    _token_html_block_type_id = 38
    _token_html_block_end_type_id = (
        _token_html_block_type_id + _end_token_type_id_modifier
    )
    _token_fenced_code_block = "fcode-block"
    _token_fenced_code_block_type_id = 39
    _token_fenced_code_block_end_type_id = (
        _token_fenced_code_block_type_id + _end_token_type_id_modifier
    )
    _token_indented_code_block = "icode-block"
    _token_indented_code_block_type_id = 40
    _token_indented_code_block_end_type_id = (
        _token_indented_code_block_type_id + _end_token_type_id_modifier
    )

    _token_front_matter = "front-matter"
    _token_front_matter_type_id = 48
    _token_table_main = "table"
    _token_table_main_type_id = 49
    _token_table_main_end_type_id = (
        _token_table_main_type_id + _end_token_type_id_modifier
    )
    _token_table_header = "table-header"
    _token_table_header_type_id = 50
    _token_table_header_end_type_id = (
        _token_table_header_type_id + _end_token_type_id_modifier
    )
    _token_table_header_item = "table-header-item"
    _token_table_header_item_type_id = 51
    _token_table_header_item_end_type_id = (
        _token_table_header_item_type_id + _end_token_type_id_modifier
    )
    _token_table_body = "table-body"
    _token_table_body_type_id = 52
    _token_table_row = "table-row"
    _token_table_row_type_id = 53
    _token_table_row_end_type_id = (
        _token_table_row_type_id + _end_token_type_id_modifier
    )
    _token_table_row_item = "table-row-item"
    _token_table_row_item_type_id = 54
    _token_table_row_item_end_type_id = (
        _token_table_row_item_type_id + _end_token_type_id_modifier
    )

    _token_text = "text"
    _token_text_type_id = 64
    _token_inline_code_span = "icode-span"
    _token_inline_code_span_type_id = 65
    _token_inline_hard_break = "hard-break"
    _token_inline_hard_break_type_id = 66
    _token_inline_uri_autolink = "uri-autolink"
    _token_inline_uri_autolink_type_id = 67
    _token_inline_email_autolink = "email-autolink"
    _token_inline_email_autolink_type_id = 68
    _token_inline_raw_html = "raw-html"
    _token_inline_raw_html_type_id = 69
    _token_inline_emphasis = "emphasis"
    _token_inline_emphasis_type_id = 70
    _token_inline_emphasis_end_type_id = (
        _token_inline_emphasis_type_id + _end_token_type_id_modifier
    )
    _token_inline_link = "link"
    _token_inline_link_type_id = 71
    _token_inline_link_end_type_id = (
        _token_inline_link_type_id + _end_token_type_id_modifier
    )
    _token_inline_image = "image"
    _token_inline_image_type_id = 72

    _token_task_list = "task-list"
    _token_task_list_type_id = 75

    # pylint: disable=too-many-arguments
    def __init__(
        self,
        token_name: str,
        token_class: MarkdownTokenClass,
        extra_data: Optional[str] = None,
        line_number: int = 0,
        column_number: int = 0,
        position_marker: Optional[PositionMarker] = None,
        is_extension: bool = False,
        can_force_close: bool = True,
        requires_end_token: bool = False,
        is_special: bool = False,
        type_id: int = 0,
    ):
        """
        Initialize an instance of the MarkdownToken class.
        """
        if position_marker:
            line_number, column_number = (
                position_marker.line_number,
                position_marker.index_number + position_marker.index_indent + 1,
            )
        (
            self.__token_name,
            self.__token_class,
            self.__extra_data,
            self.__line_number,
            self.__column_number,
            self.__is_extension,
            self.__requires_end_token,
            self.__can_force_close,
            self.__is_special,
            self.__type_id,
        ) = (
            token_name,
            token_class,
            extra_data,
            line_number,
            column_number,
            is_extension,
            requires_end_token,
            can_force_close,
            is_special,
            type_id,
        )

    # pylint: enable=too-many-arguments

    def __str__(self) -> str:
        return self.debug_string()

    def debug_string(self, include_column_row_info: bool = True) -> str:
        """
        More customizable version of __str__ that allows for options.
        """
        debug_parts = ["[", self.token_name]
        if include_column_row_info and (self.line_number or self.column_number):
            debug_parts.append(f"({self.line_number},{self.column_number})")
        if self.extra_data or self.is_paragraph or self.is_blank_line:
            debug_parts.append(f":{self.extra_data}")
        debug_parts.append("]")
        return "".join(debug_parts)

    def __repr__(self) -> str:
        return f"'{self.__str__()}'"

    @property
    def token_name(self) -> str:
        """
        Returns the name associated with the token.
        """
        return self.__token_name

    @property
    def type_id(self) -> int:
        """
        TBD
        """
        return self.__type_id

    @property
    def is_container(self) -> bool:
        """
        Returns whether the current token is a container block element.
        """
        return self.__token_class == MarkdownTokenClass.CONTAINER_BLOCK

    @property
    def is_leaf(self) -> bool:
        """
        Returns whether the current token is a leaf block element.
        """
        return self.__token_class == MarkdownTokenClass.LEAF_BLOCK

    @property
    def extra_data(self) -> Optional[str]:
        """
        Returns the extra data associated with the token.
        """
        return self.__extra_data

    def _set_extra_data(self, extra_data: Optional[str]) -> None:
        self.__extra_data = extra_data

    @property
    def line_number(self) -> int:
        """
        Returns the line number associated with the token.
        """
        return self.__line_number

    @property
    def column_number(self) -> int:
        """
        Returns the column number associated with the token.
        """
        return self.__column_number

    def _set_column_number(self, column_number: int) -> None:
        self.__column_number = column_number

    @property
    def is_extension(self) -> bool:
        """
        Returns whether this token is implemented as an extension.
        """
        return self.__is_extension

    @property
    def requires_end_token(self) -> bool:
        """
        Returns whether this token requires an end token to complete it.
        """
        return self.__requires_end_token

    @property
    def can_force_close(self) -> bool:
        """
        Returns whether this token can be forceably closed.
        """
        return self.__can_force_close

    @property
    def is_special(self) -> bool:
        """
        Returns whether the current token is actually a special subclass.
        """
        return bool(self.__is_special)

    @property
    def is_end_token(self) -> bool:
        """
        Returns whether the current token is an end element.
        """
        return self.type_id >= MarkdownToken._end_token_type_id_modifier
        # return bool(self.token_name.startswith(MarkdownToken._end_token_prefix))

    @property
    def is_block(self) -> bool:
        """
        Returns whether the current token is one of the block tokens.
        """
        return bool(
            self.is_block_quote_start
            or self.is_list_start
            or self.is_thematic_break
            or self.is_atx_heading
            or self.is_setext_heading
            or self.is_code_block
            or self.is_html_block
            or self.is_paragraph
        )
        # or tables

    @property
    def is_end_of_stream(self) -> bool:
        """
        Returns whether the current token is the end of stream element.
        """
        return self.type_id == MarkdownToken._token_end_of_stream_type_id
        # return self.token_name == MarkdownToken._token_end_of_stream

    @property
    def is_pragma(self) -> bool:
        """
        Returns whether the current token is the pragma element.
        """
        return self.type_id == MarkdownToken._token_pragma_type_id
        # return self.token_name == MarkdownToken._token_pragma

    @property
    def is_blank_line(self) -> bool:
        """
        Returns whether the current token is the blank line element.
        """
        return self.__type_id == MarkdownToken._token_blank_line_type_id
        # return self.token_name == MarkdownToken._token_blank_line

    @property
    def is_block_quote_start(self) -> bool:
        """
        Returns whether the current token is a block quote.
        """
        return self.__type_id == MarkdownToken._token_block_quote_type_id
        # return self.token_name == MarkdownToken._token_block_quote

    @property
    def is_block_quote_end(self) -> bool:
        """
        Returns whether the current token is a block quote.
        """
        return self.type_id == MarkdownToken._token_block_quote_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_block_quote
        # )

    @property
    def is_list_start(self) -> bool:
        """
        Returns whether the current token is a list element.
        """
        return bool(self.is_unordered_list_start or self.is_ordered_list_start)

    @property
    def is_list_end(self) -> bool:
        """
        Returns whether the current token is a list end element.
        """
        return bool(self.is_unordered_list_end or self.is_ordered_list_end)

    @property
    def is_unordered_list_start(self) -> bool:
        """
        Returns whether the current token is an unordered list element.
        """
        return self.__type_id == MarkdownToken._token_unordered_list_start_type_id
        # return self.token_name == MarkdownToken._token_unordered_list_start

    @property
    def is_ordered_list_start(self) -> bool:
        """
        Returns whether the current token is an ordered list element.
        """
        return self.__type_id == MarkdownToken._token_ordered_list_start_type_id
        # return self.token_name == MarkdownToken._token_ordered_list_start

    @property
    def is_unordered_list_end(self) -> bool:
        """
        Returns whether the current token is an unordered list end element.
        """
        return self.type_id == MarkdownToken._token_unordered_list_start_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix
        #     + MarkdownToken._token_unordered_list_start
        # )

    @property
    def is_ordered_list_end(self) -> bool:
        """
        Returns whether the current token is an ordered list end element.
        """
        return self.type_id == MarkdownToken._token_ordered_list_start_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_ordered_list_start
        # )

    @property
    def is_new_list_item(self) -> bool:
        """
        Returns whether the current token is a list item element.
        """
        return self.__type_id == MarkdownToken._token_new_list_item_type_id
        # return self.token_name == MarkdownToken._token_new_list_item

    @property
    def is_container_end_token(self) -> bool:
        """
        Returns whether the current token is an end element for a container elements.
        """
        return bool(self.is_list_end or self.is_block_quote_end)

    @property
    def is_leaf_end_token(self) -> bool:
        """
        Returns whether the current token is an end element for a leaf element.
        """
        return bool(
            (
                self.is_paragraph_end
                or self.is_atx_heading_end
                or self.is_setext_heading_end
                or self.is_thematic_break
                or self.is_html_block_end
                or self.is_fenced_code_block_end
                or self.is_indented_code_block_end
            )
        )

    @property
    def is_any_list_token(self) -> bool:
        """
        Returns whether the current token is a list item element or a list element.
        """
        return bool(self.is_new_list_item or self.is_list_start)

    @property
    def is_paragraph(self) -> bool:
        """
        Returns whether the current token is a paragraph element.
        """
        return self.type_id == MarkdownToken._token_paragraph_type_id
        # return self.token_name == MarkdownToken._token_paragraph

    @property
    def is_paragraph_end(self) -> bool:
        """
        Returns whether the current token is a paragraph end element.
        """
        return self.type_id == MarkdownToken._token_paragraph_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_paragraph
        # )

    @property
    def is_thematic_break(self) -> bool:
        """
        Returns whether the current token is a thematic break element.
        """
        return self.type_id == MarkdownToken._token_thematic_break_type_id
        # return self.token_name == MarkdownToken._token_thematic_break

    @property
    def is_setext_heading(self) -> bool:
        """
        Returns whether the current token is a setext heading element.
        """
        return self.type_id == MarkdownToken._token_setext_heading_type_id
        # return self.token_name == MarkdownToken._token_setext_heading

    @property
    def is_setext_heading_end(self) -> bool:
        """
        Returns whether the current token is a setext heading end element.
        """
        return self.type_id == MarkdownToken._token_setext_heading_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_setext_heading
        # )

    @property
    def is_atx_heading(self) -> bool:
        """
        Returns whether the current token is an atx element.
        """
        return self.type_id == MarkdownToken._token_atx_heading_type_id
        # return self.token_name == MarkdownToken._token_atx_heading

    @property
    def is_atx_heading_end(self) -> bool:
        """
        Returns whether the current token is an atx heading end element.
        """
        return self.type_id == MarkdownToken._token_atx_heading_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_atx_heading
        # )

    @property
    def is_code_block(self) -> bool:
        """
        Returns whether the current token is a code block element.
        """
        return bool(self.is_indented_code_block or self.is_fenced_code_block)

    @property
    def is_code_block_end(self) -> bool:
        """
        Returns whether the current token is a code block end element.
        """
        return bool(self.is_indented_code_block_end or self.is_fenced_code_block_end)

    @property
    def is_indented_code_block(self) -> bool:
        """
        Returns whether the current token is an indented code block element.
        """
        return self.type_id == MarkdownToken._token_indented_code_block_type_id
        # return self.token_name == MarkdownToken._token_indented_code_block

    @property
    def is_indented_code_block_end(self) -> bool:
        """
        Returns whether the current token is an indented code block end element.
        """
        return self.type_id == MarkdownToken._token_indented_code_block_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix
        #     + MarkdownToken._token_indented_code_block
        # )

    @property
    def is_fenced_code_block(self) -> bool:
        """
        Returns whether the current token is a fenced code block element.
        """
        return self.type_id == MarkdownToken._token_fenced_code_block_type_id
        # return self.token_name == MarkdownToken._token_fenced_code_block

    @property
    def is_fenced_code_block_end(self) -> bool:
        """
        Returns whether the current token is a fenced code block element.
        """
        return self.type_id == MarkdownToken._token_fenced_code_block_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_fenced_code_block
        # )

    @property
    def is_link_reference_definition(self) -> bool:
        """
        Returns whether the current token is a link reference definition element.
        """
        return self.type_id == MarkdownToken._token_link_reference_definition_type_id
        # return self.token_name == MarkdownToken._token_link_reference_definition

    @property
    def is_html_block(self) -> bool:
        """
        Returns whether the current token is a html block element.
        """
        return self.type_id == MarkdownToken._token_html_block_type_id
        # return self.token_name == MarkdownToken._token_html_block

    @property
    def is_html_block_end(self) -> bool:
        """
        Returns whether the current token is a html block element.
        """
        return self.type_id == MarkdownToken._token_html_block_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_html_block
        # )

    @property
    def is_front_matter(self) -> bool:
        """
        Returns whether the current token is the front matter element.
        """
        return self.type_id == MarkdownToken._token_front_matter_type_id
        # return self.token_name == MarkdownToken._token_front_matter

    @property
    def is_table(self) -> bool:
        """
        Returns whether the current token is a table main element.
        """
        return self.type_id == MarkdownToken._token_table_main_type_id
        # return self.token_name == MarkdownToken._token_table_main

    @property
    def is_table_end(self) -> bool:
        """
        Returns whether the current token is the end of a table element.
        """
        return self.type_id == MarkdownToken._token_table_main_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_table_main
        # )

    @property
    def is_table_header(self) -> bool:
        """
        Returns whether the current token is a header item from a table.
        """
        return self.type_id == MarkdownToken._token_table_header_type_id
        # return self.token_name == MarkdownToken._token_table_header

    @property
    def is_table_header_end(self) -> bool:
        """
        Returns whether the current token is a paragraph end element.
        """
        return self.type_id == MarkdownToken._token_table_header_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_table_header
        # )

    @property
    def is_table_header_item(self) -> bool:
        """
        Returns whether the current token is a header item from a table.
        """
        return self.type_id == MarkdownToken._token_table_header_item_type_id
        # return self.token_name == MarkdownToken._token_table_header_item

    @property
    def is_table_header_item_end(self) -> bool:
        """
        Returns whether the current token is a header item from a table.
        """
        return self.type_id == MarkdownToken._token_table_header_item_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_table_header_item
        # )

    @property
    def is_table_row(self) -> bool:
        """
        Returns whether the current token is a row item from a table.
        """
        return self.type_id == MarkdownToken._token_table_row_type_id
        # return self.token_name == MarkdownToken._token_table_row

    @property
    def is_table_row_end(self) -> bool:
        """
        Returns whether the current token is a row item from a table.
        """
        return self.type_id == MarkdownToken._token_table_row_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_table_row
        # )

    @property
    def is_table_body(self) -> bool:
        """
        Returns whether the current token is a body from a table.
        """
        return self.type_id == MarkdownToken._token_table_body_type_id
        # return self.token_name == MarkdownToken._token_table_body

    @property
    def is_table_row_item(self) -> bool:
        """
        Returns whether the current token is a row item from a table.
        """
        return self.type_id == MarkdownToken._token_table_row_item_type_id
        # return self.token_name == MarkdownToken._token_table_row_item

    @property
    def is_table_row_item_end(self) -> bool:
        """
        Returns whether the current token is a row item from a table.
        """
        return self.type_id == MarkdownToken._token_table_row_item_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_table_row_item
        # )

    @property
    def is_text(self) -> bool:
        """
        Returns whether the current token is a text element.
        """
        return self.__type_id == MarkdownToken._token_text_type_id
        # return self.token_name == MarkdownToken._token_text

    @property
    def is_special_text(self) -> bool:
        """
        Returns whether the current token is a special text element.
        """
        return bool(self.is_text and self.is_special)

    @property
    def is_inline_code_span(self) -> bool:
        """
        Returns whether the current token is a code span element.
        """
        return self.type_id == MarkdownToken._token_inline_code_span_type_id
        # return self.token_name == MarkdownToken._token_inline_code_span

    @property
    def is_inline_hard_break(self) -> bool:
        """
        Returns whether the current token is a hard break element.
        """
        return self.type_id == MarkdownToken._token_inline_hard_break_type_id
        # return self.token_name == MarkdownToken._token_inline_hard_break

    @property
    def is_inline_autolink(self) -> bool:
        """
        Returns whether the current token is an uri autolink or an email autolink element.
        """
        return bool(self.is_inline_uri_autolink or self.is_inline_email_autolink)

    @property
    def is_inline_uri_autolink(self) -> bool:
        """
        Returns whether the current token is an uri autolink element.
        """
        return self.type_id == MarkdownToken._token_inline_uri_autolink_type_id
        # return self.token_name == MarkdownToken._token_inline_uri_autolink

    @property
    def is_inline_email_autolink(self) -> bool:
        """
        Returns whether the current token is an email autolink element.
        """
        return self.type_id == MarkdownToken._token_inline_email_autolink_type_id
        # return self.token_name == MarkdownToken._token_inline_email_autolink

    @property
    def is_inline_raw_html(self) -> bool:
        """
        Returns whether the current token is an email autolink element.
        """
        return self.type_id == MarkdownToken._token_inline_raw_html_type_id
        # return self.token_name == MarkdownToken._token_inline_raw_html

    @property
    def is_inline_emphasis(self) -> bool:
        """
        Returns whether the current token is an emphasis element.
        """
        return self.type_id == MarkdownToken._token_inline_emphasis_type_id
        # return self.token_name == MarkdownToken._token_inline_emphasis

    @property
    def is_inline_emphasis_end(self) -> bool:
        """
        Returns whether the current token is an emphasis end element.
        """
        return self.type_id == MarkdownToken._token_inline_emphasis_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_inline_emphasis
        # )

    @property
    def is_inline_link(self) -> bool:
        """
        Returns whether the current token is a link element.
        """
        return self.type_id == MarkdownToken._token_inline_link_type_id
        # return self.token_name == MarkdownToken._token_inline_link

    @property
    def is_inline_link_end(self) -> bool:
        """
        Returns whether the current token is a link end element.
        """
        return self.type_id == MarkdownToken._token_inline_link_end_type_id
        # return (
        #     self.token_name
        #     == MarkdownToken._end_token_prefix + MarkdownToken._token_inline_link
        # )

    @property
    def is_inline_image(self) -> bool:
        """
        Returns whether the current token is an image element.
        """
        return self.type_id == MarkdownToken._token_inline_image_type_id
        # return self.token_name == MarkdownToken._token_inline_image

    @property
    def is_task_list(self) -> bool:
        """
        Returns whether the current token is the task list element.
        """
        return self.type_id == MarkdownToken._token_task_list_type_id
        # return self.token_name == MarkdownToken._token_task_list

    def adjust_line_number(
        self, context: PluginModifyContext, adjust_delta: int
    ) -> None:
        """
        Adjust the line number by a given amount.
        """
        # By design, tokens can only be modified in fix mode during the token pass.
        if not context.in_fix_mode:
            raise BadPluginFixError(
                f"Token '{self.__token_name}' can only be modified in fix mode."
            )
        if context.is_during_line_pass:
            raise BadPluginFixError(
                f"Token '{self.__token_name}' can only be modified during the token pass in fix mode."
            )
        if self.__line_number:
            self.__line_number += adjust_delta

    def modify_token(
        self,
        context: PluginModifyContext,
        field_name: str,
        field_value: Union[str, int],
    ) -> bool:
        """
        Within a given context, modify an existing token.
        """
        # By design, tokens can only be modified in fix mode during the token pass.
        if not context.in_fix_mode:
            raise BadPluginFixError(
                f"Token '{self.__token_name}' can only be modified in fix mode."
            )
        if context.is_during_line_pass:
            raise BadPluginFixError(
                f"Token '{self.__token_name}' can only be modified during the token pass in fix mode."
            )

        return self._modify_token(field_name, field_value)

    def _modify_token(self, field_name: str, field_value: Union[str, int]) -> bool:
        if field_name == "column_number" and isinstance(field_value, int):
            self.__column_number = field_value
            return True
        return False

    def generate_close_markdown_token_from_markdown_token(
        self,
        extracted_whitespace: str,
        extra_end_data: str,
        line_number: int = 0,
        column_number: int = 0,
    ) -> "MarkdownToken":
        """
        Generate the token emitted to close off the current stack token
        """
        return EndMarkdownToken(
            self.token_name,
            extracted_whitespace,
            extra_end_data,
            self,
            False,
            line_number=line_number,
            column_number=column_number,
        )

    @staticmethod
    def assert_tokens_are_same_except_for_line_number(
        token1: "MarkdownToken", token2: "MarkdownToken"
    ) -> None:
        """This assert function is needed as fixes to existing markdown tokens that
        have a open/close pairing may result in the open token being replaced with
        a new token that only differs by line number.
        """

        if str(token1) != str(token2):

            token1_visible = ParserHelper.make_value_visible(token1)
            token1_visible_first_index = token1_visible.index("(")
            token1_visible_second_index = token1_visible.index(
                ",", token1_visible_first_index
            )
            last_part = token1_visible[token1_visible_second_index:]
            first_part = token1_visible[: token1_visible_first_index + 1]
            fixed_token_text = f"{first_part}{token2.line_number}{last_part}"
            token2_visible = ParserHelper.make_value_visible(token2)

            assert (
                fixed_token_text == token2_visible
            ), f"{ParserHelper.make_value_visible(token1)}=={ParserHelper.make_value_visible(token2)}"


# pylint: enable=too-many-public-methods,too-many-instance-attributes


class EndMarkdownToken(MarkdownToken):
    """
    Class to provide for an encapsulation of the end element to a matching start.
    """

    # pylint: disable=too-many-arguments
    def __init__(
        self,
        type_name: str,
        extracted_whitespace: str,
        extra_end_data: Optional[str],
        start_markdown_token: MarkdownToken,
        was_forced: bool,
        line_number: int = 0,
        column_number: int = 0,
    ) -> None:
        """
        Initialize an instance of the EndMarkdownToken class.
        """
        assert isinstance(start_markdown_token, MarkdownToken)
        assert (
            start_markdown_token.requires_end_token
        ), f"Token '{start_markdown_token} does not require end token."
        if not start_markdown_token.can_force_close:
            assert (
                not was_forced
            ), f"Token '{start_markdown_token}'s end token cannot be forced."

        (
            self.__type_name,
            self.__extracted_whitespace,
            self.__extra_end_data,
            self.__start_markdown_token,
            self.__was_forced,
        ) = (
            type_name,
            extracted_whitespace,
            extra_end_data,
            start_markdown_token,
            was_forced,
        )

        MarkdownToken.__init__(
            self,
            f"{MarkdownToken._end_token_prefix}{type_name}",
            MarkdownTokenClass.INLINE_BLOCK,
            "",
            line_number=line_number,
            column_number=column_number,
            type_id=(
                MarkdownToken._end_token_type_id_modifier + start_markdown_token.type_id
            ),
        )
        self.__compose_data_field()

    # pylint: enable=too-many-arguments

    @property
    def type_name(self) -> str:
        """
        Returns the type of markdown element related to this end element.
        """
        return self.__type_name

    @property
    def extracted_whitespace(self) -> str:
        """
        Returns any whitespace that was extracted before the processing of this element occurred.
        """
        return self.__extracted_whitespace

    @property
    def extra_end_data(self) -> Optional[str]:
        """
        Returns any extra data specifically tied to the end element.
        """
        return self.__extra_end_data

    def set_extra_end_data(self, new_end_data: Optional[str]) -> None:
        """
        Sets the extra data specifically tied to the end element. Use sparingly.
        """
        self.__extra_end_data = new_end_data
        self.__compose_data_field()

    @property
    def start_markdown_token(self) -> MarkdownToken:
        """
        Returns the start markdown token that this end token is the end for.
        """
        return self.__start_markdown_token

    @property
    def was_forced(self) -> bool:
        """
        Returns a value indicating whether the end element was forced.
        """
        return self.__was_forced

    def __compose_data_field(self) -> None:
        """
        Compose the object's self.extra_data field from the local object's variables.
        """
        field_parts: List[str] = []
        if self.extra_end_data is not None:
            field_parts.extend((self.extracted_whitespace, self.extra_end_data))
        else:
            field_parts.extend(("", ""))
        if (
            isinstance(self.__start_markdown_token, MarkdownToken)
            and self.__start_markdown_token.can_force_close
        ):
            field_parts.append(str(self.was_forced))

        self._set_extra_data(MarkdownToken.extra_data_separator.join(field_parts))

    @override
    def _modify_token(self, field_name: str, field_value: Union[str, int]) -> bool:
        if field_name == "extracted_whitespace" and isinstance(field_value, str):
            self.__extracted_whitespace = field_value
            self.__compose_data_field()
            return True
        if field_name == "extra_end_data" and isinstance(field_value, str):
            self.__extra_end_data = field_value
            self.__compose_data_field()
            return True
        return False
