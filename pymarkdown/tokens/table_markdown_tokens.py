"""
Module to provide for an encapsulation of the table header markdown token.
"""

from typing import Dict, List, Optional, Union, cast

from typing_extensions import override

from pymarkdown.general.parser_helper import ParserHelper
from pymarkdown.general.position_marker import PositionMarker
from pymarkdown.leaf_blocks.table_block_tuple import TableRow
from pymarkdown.tokens.html_items import (
    FormatOnlyNewLineHtmlItem,
    HtmlCloseTagItem,
    HtmlItems,
    HtmlOpenTagItem,
)
from pymarkdown.tokens.leaf_markdown_token import LeafMarkdownToken
from pymarkdown.tokens.markdown_token import EndMarkdownToken, MarkdownToken
from pymarkdown.transform_gfm.transform_state import TransformState
from pymarkdown.transform_markdown.markdown_transform_context import (
    MarkdownTransformContext,
    RegisterHtmlTransformHandlersProtocol,
    RegisterMarkdownTransformHandlersProtocol,
)

# pylint: disable=too-many-lines


class TableMarkdownToken(LeafMarkdownToken):
    """
    Class to provide for an encapsulation of the main table markdown token.
    """

    def __init__(
        self,
        position_marker: PositionMarker,
    ) -> None:
        """
        Initialize an instance of the TableMarkdownToken class.
        """
        LeafMarkdownToken.__init__(
            self,
            MarkdownToken._token_table_main,
            extra_data=None,
            position_marker=position_marker,
            extracted_whitespace="",
            requires_end_token=True,
            type_id=MarkdownToken._token_table_main_type_id,
        )

    # pylint: disable=protected-access
    @staticmethod
    def get_markdown_token_type() -> str:
        """
        Get the type of markdown token for rehydration purposes.
        """
        return MarkdownToken._token_table_main

    # pylint: enable=protected-access

    def register_for_markdown_transform(
        self, registration_function: RegisterMarkdownTransformHandlersProtocol
    ) -> None:
        """
        Register any rehydration handlers for leaf markdown tokens.
        """
        registration_function(
            TableMarkdownToken,
            TableMarkdownToken.__rehydrate_table_start,
            TableMarkdownToken.__rehydrate_table_end,
        )

    @staticmethod
    def __rehydrate_table_start(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, current_token, context)
        return ""

    @staticmethod
    def __rehydrate_table_end(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
        next_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, current_token, next_token, context)
        return ""

    @staticmethod
    def register_for_html_transform(
        register_handlers: RegisterHtmlTransformHandlersProtocol,
    ) -> None:
        """
        Register any functions required to generate HTML from the tokens.
        """
        register_handlers(
            TableMarkdownToken,
            TableMarkdownToken.__handle_start_table_token,
            TableMarkdownToken.__handle_end_table_token,
        )

    @staticmethod
    def __handle_start_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = next_token

        if (
            not output_parts
            and transform_state.transform_stack_two
            and transform_state.transform_stack_two[-1][-1].get_raw_html_text()
            == "<li>"
        ):
            output_parts.append(FormatOnlyNewLineHtmlItem())
        output_parts.append(HtmlOpenTagItem("table"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownToken.__handle_start_table_token_old(
            output_html, transform_state
        )

    @staticmethod
    def __handle_end_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (next_token, transform_state)

        output_parts.append(HtmlCloseTagItem("table"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownToken.__handle_end_table_token_old(output_html)

    @staticmethod
    def __handle_start_table_token_old(
        output_html: str, transform_state: TransformState
    ) -> str:
        token_parts: List[str] = []
        if (
            not output_html
            and transform_state.transform_stack
            and transform_state.transform_stack[-1].endswith("<li>")
        ):
            token_parts.append(ParserHelper.newline_character)
        token_parts.extend([output_html, "<table>", ParserHelper.newline_character])
        return "".join(token_parts)

    @staticmethod
    def __handle_end_table_token_old(
        output_html: str,
    ) -> str:
        return "".join([output_html, "</table>", ParserHelper.newline_character])


class TableMarkdownHeaderToken(LeafMarkdownToken):
    """
    Class to provide for an encapsulation of the table header markdown token.
    """

    def __init__(
        self,
        header_table_row: TableRow,
        separator_table_row: TableRow,
        position_marker: PositionMarker,
    ) -> None:
        """
        Initialize an instance of the TableMarkdownHeaderToken class.
        """
        self.__header_row_leading_whitespace: Optional[str] = None
        self.__header_row_trailing_whitespace: Optional[str] = None
        self.__did_header_row_start_with_separator = False
        self.__separator_line: Optional[str] = None
        if header_table_row:
            self.__header_row_leading_whitespace = header_table_row.extracted_whitespace
            self.__header_row_trailing_whitespace = header_table_row.trailing_whitespace
            self.__did_header_row_start_with_separator = (
                header_table_row.did_start_with_separator
            )
            self.__separator_line = TableMarkdownHeaderToken.__xx(separator_table_row)

        LeafMarkdownToken.__init__(
            self,
            MarkdownToken._token_table_header,
            extra_data=self.__compose_extra_data_field(),
            position_marker=position_marker,
            extracted_whitespace="",
            requires_end_token=True,
            type_id=MarkdownToken._token_table_header_type_id,
        )

    def __compose_extra_data_field(self) -> Optional[str]:
        """
        Compose the object's self.extra_data field from the local object's variables.
        """
        if self.__header_row_leading_whitespace is None:
            self._set_extra_data(None)
            return None

        assert self.__header_row_trailing_whitespace is not None
        assert self.__header_row_trailing_whitespace is not None
        assert self.__separator_line is not None
        composed_field = MarkdownToken.extra_data_separator.join(
            [
                self.__header_row_leading_whitespace,
                self.__header_row_trailing_whitespace,
                str(self.__did_header_row_start_with_separator),
                self.__separator_line,
            ]
        )
        self._set_extra_data(composed_field)
        return composed_field

    # pylint: disable=protected-access
    @staticmethod
    def get_markdown_token_type() -> str:
        """
        Get the type of markdown token for rehydration purposes.
        """
        return MarkdownToken._token_table_header

    # pylint: enable=protected-access

    @property
    def header_row_leading_whitespace(self) -> str:
        """Gets any leading whitespace for the header row."""
        assert self.__header_row_leading_whitespace is not None
        return self.__header_row_leading_whitespace

    @property
    def header_row_trailing_whitespace(self) -> str:
        """Gets any trailing whitespace for the header row."""
        assert self.__header_row_trailing_whitespace is not None
        return self.__header_row_trailing_whitespace

    @property
    def did_header_row_start_with_separator(self) -> bool:
        """Gets a value indicating whether the header row started with a separator."""
        return self.__did_header_row_start_with_separator

    @property
    def separator_line(self) -> str:
        """Gets the separator line between the header and the body of the table."""
        assert self.__separator_line is not None
        return self.__separator_line

    @override
    def _modify_token(self, field_name: str, field_value: Union[str, int]) -> bool:
        if field_name == "header_row_leading_whitespace" and isinstance(
            field_value, str
        ):
            self.__header_row_leading_whitespace = field_value
            extra_data = self.__compose_extra_data_field()
            super()._set_extra_data(extra_data)
            return True
        if field_name == "separator_line" and isinstance(field_value, str):
            self.__separator_line = field_value
            extra_data = self.__compose_extra_data_field()
            super()._set_extra_data(extra_data)
            return True
        return super()._modify_token(field_name, field_value)

    def register_for_markdown_transform(
        self, registration_function: RegisterMarkdownTransformHandlersProtocol
    ) -> None:
        """
        Register any rehydration handlers for leaf markdown tokens.
        """
        registration_function(
            TableMarkdownHeaderToken,
            TableMarkdownHeaderToken.__rehydrate_table_header_start,
            TableMarkdownHeaderToken.__rehydrate_table_header_end,
        )

    @staticmethod
    def __rehydrate_table_header_start(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = previous_token
        context.block_stack.append(current_token)

        header_start_text = cast(
            TableMarkdownHeaderToken, current_token
        ).header_row_leading_whitespace
        assert header_start_text is not None
        return header_start_text + (
            "|"
            if cast(
                TableMarkdownHeaderToken, current_token
            ).did_header_row_start_with_separator
            else ""
        )

    @staticmethod
    def __xx(separator_table_row: TableRow) -> str:
        header_end_text = separator_table_row.extracted_whitespace
        header_end_text += "|" if separator_table_row.did_start_with_separator else ""
        for i in separator_table_row.columns:
            header_end_text += i.leading_whitespace + i.text + i.trailing_whitespace
        header_end_text += separator_table_row.trailing_whitespace
        return header_end_text

    @staticmethod
    def __rehydrate_table_header_end(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
        next_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, next_token, context)
        del context.block_stack[-1]
        start_token = cast(
            TableMarkdownHeaderToken,
            cast(EndMarkdownToken, current_token).start_markdown_token,
        )

        header_end_text = start_token.separator_line
        assert start_token.header_row_trailing_whitespace is not None
        assert header_end_text is not None
        return (
            start_token.header_row_trailing_whitespace + "\n" + header_end_text + "\n"
        )

    @staticmethod
    def register_for_html_transform(
        register_handlers: RegisterHtmlTransformHandlersProtocol,
    ) -> None:
        """
        Register any functions required to generate HTML from the tokens.
        """
        register_handlers(
            TableMarkdownHeaderToken,
            TableMarkdownHeaderToken.__handle_start_table_token,
            TableMarkdownHeaderToken.__handle_end_table_token,
        )

    @staticmethod
    def __handle_start_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (transform_state, next_token)

        output_parts.append(HtmlOpenTagItem("thead"))
        output_parts.append(FormatOnlyNewLineHtmlItem())
        output_parts.append(HtmlOpenTagItem("tr"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownHeaderToken.__handle_start_table_token_old(output_html)

    @staticmethod
    def __handle_end_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (next_token, transform_state)

        output_parts.append(HtmlCloseTagItem("tr"))
        output_parts.append(FormatOnlyNewLineHtmlItem())
        output_parts.append(HtmlCloseTagItem("thead"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownHeaderToken.__handle_end_table_token_old(output_html)

    @staticmethod
    def __handle_start_table_token_old(
        output_html: str,
    ) -> str:
        token_parts = [
            "<thead>",
            ParserHelper.newline_character,
            "<tr>",
            ParserHelper.newline_character,
        ]
        token_parts.insert(0, output_html)
        return "".join(token_parts)

    @staticmethod
    def __handle_end_table_token_old(
        output_html: str,
    ) -> str:
        token_parts = [
            "</tr>",
            ParserHelper.newline_character,
            "</thead>",
            ParserHelper.newline_character,
        ]
        token_parts.insert(0, output_html)
        return "".join(token_parts)


class TableMarkdownHeaderItemToken(LeafMarkdownToken):
    """
    Class to provide for an encapsulation of the table header item markdown token.
    """

    def __init__(
        self,
        leading_whitespace: str,
        column_alignment: Optional[str],
        line_number: int,
        column_number: int,
    ) -> None:
        """
        Initialize an instance of the TableMarkdownHeaderItemToken class.
        """
        self.__leading_whitespace: str = leading_whitespace
        self.__column_alignment = column_alignment
        LeafMarkdownToken.__init__(
            self,
            MarkdownToken._token_table_header_item,
            extra_data=self.__compose_extra_data_field(),
            line_number=line_number,
            column_number=column_number,
            extracted_whitespace=leading_whitespace,
            requires_end_token=True,
            type_id=MarkdownToken._token_table_header_item_type_id,
        )

    @property
    def column_alignment(self) -> Optional[str]:
        """Gets the alignment of this header's column."""
        return self.__column_alignment

    # pylint: disable=protected-access
    @staticmethod
    def get_markdown_token_type() -> str:
        """
        Get the type of markdown token for rehydration purposes.
        """
        return MarkdownToken._token_table_header_item

    # pylint: enable=protected-access

    def __compose_extra_data_field(self) -> Optional[str]:
        """
        Compose the object's self.extra_data field from the local object's variables.
        """
        composed_field = MarkdownToken.extra_data_separator.join(
            [
                self.__leading_whitespace,
                self.__column_alignment if self.__column_alignment is not None else "",
            ]
        )
        self._set_extra_data(composed_field)
        return composed_field

    def register_for_markdown_transform(
        self, registration_function: RegisterMarkdownTransformHandlersProtocol
    ) -> None:
        """
        Register any rehydration handlers for leaf markdown tokens.
        """
        registration_function(
            TableMarkdownHeaderItemToken,
            TableMarkdownHeaderItemToken.__rehydrate_table_header_item_start,
            TableMarkdownHeaderItemToken.__rehydrate_table_header_item_end,
        )

    @staticmethod
    def __rehydrate_table_header_item_start(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, current_token, context)
        return cast(TableMarkdownHeaderItemToken, current_token).extracted_whitespace

    @staticmethod
    def __rehydrate_table_header_item_end(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
        next_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, next_token, context)
        return cast(EndMarkdownToken, current_token).extracted_whitespace

    @staticmethod
    def register_for_html_transform(
        register_handlers: RegisterHtmlTransformHandlersProtocol,
    ) -> None:
        """
        Register any functions required to generate HTML from the tokens.
        """
        register_handlers(
            TableMarkdownHeaderItemToken,
            TableMarkdownHeaderItemToken.__handle_start_table_token,
            TableMarkdownHeaderItemToken.__handle_end_table_token,
        )

    @staticmethod
    def __handle_start_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (transform_state, next_token)

        table_token = cast(TableMarkdownHeaderItemToken, next_token)

        if table_token.column_alignment:
            text_to_add = f'<th align="{table_token.column_alignment}">'
        else:
            text_to_add = "<th>"

        attributes_map: Dict[str, str] = {}
        if table_token.column_alignment:
            attributes_map["align"] = table_token.column_alignment

        output_parts.append(HtmlOpenTagItem("th", attributes_map))

        return TableMarkdownHeaderItemToken.__handle_start_table_token_old(
            output_html, text_to_add
        )

    @staticmethod
    def __handle_end_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (next_token, transform_state)

        output_parts.append(HtmlCloseTagItem("th"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownHeaderItemToken.__handle_end_table_token_old(output_html)

    @staticmethod
    def __handle_start_table_token_old(output_html: str, text_to_add: str) -> str:
        return "".join(
            [
                output_html,
                text_to_add,
            ]
        )

    @staticmethod
    def __handle_end_table_token_old(output_html: str) -> str:
        return "".join(
            [
                output_html,
                "</th>",
                ParserHelper.newline_character,
            ]
        )


class TableMarkdownBodyToken(LeafMarkdownToken):
    """
    Class to provide for an encapsulation of the table header markdown token.
    """

    def __init__(self, line_number: int, column_number: int) -> None:
        """
        Initialize an instance of the TableMarkdownBodyToken class.
        """
        LeafMarkdownToken.__init__(
            self,
            MarkdownToken._token_table_body,
            extra_data=None,
            line_number=line_number,
            column_number=column_number,
            extracted_whitespace="",
            requires_end_token=True,
            type_id=MarkdownToken._token_table_body_type_id,
        )

    # pylint: disable=protected-access
    @staticmethod
    def get_markdown_token_type() -> str:
        """
        Get the type of markdown token for rehydration purposes.
        """
        return MarkdownToken._token_table_body

    # pylint: enable=protected-access

    def register_for_markdown_transform(
        self, registration_function: RegisterMarkdownTransformHandlersProtocol
    ) -> None:
        """
        Register any rehydration handlers for leaf markdown tokens.
        """
        registration_function(
            TableMarkdownBodyToken,
            TableMarkdownBodyToken.__rehydrate_table_body_token_start,
            TableMarkdownBodyToken.__rehydrate_table_body_token_end,
        )

    @staticmethod
    def __rehydrate_table_body_token_start(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, current_token, context)
        return ""

    @staticmethod
    def __rehydrate_table_body_token_end(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
        next_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, current_token, next_token, context)
        return ""

    @staticmethod
    def register_for_html_transform(
        register_handlers: RegisterHtmlTransformHandlersProtocol,
    ) -> None:
        """
        Register any functions required to generate HTML from the tokens.
        """
        register_handlers(
            TableMarkdownBodyToken,
            TableMarkdownBodyToken.__handle_start_table_token,
            TableMarkdownBodyToken.__handle_end_table_token,
        )

    @staticmethod
    def __handle_start_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (transform_state, next_token)

        output_parts.append(HtmlOpenTagItem("tbody"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownBodyToken.__handle_start_table_token_old(output_html)

    @staticmethod
    def __handle_end_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (next_token, transform_state)

        output_parts.append(HtmlCloseTagItem("tbody"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownBodyToken.__handle_end_table_token_old(output_html)

    @staticmethod
    def __handle_start_table_token_old(
        output_html: str,
    ) -> str:
        return "".join(
            [
                output_html,
                "<tbody>",
                ParserHelper.newline_character,
            ]
        )

    @staticmethod
    def __handle_end_table_token_old(
        output_html: str,
    ) -> str:
        return "".join([output_html, "</tbody>", ParserHelper.newline_character])


class TableMarkdownRowToken(LeafMarkdownToken):
    """
    Class to provide for an encapsulation of the table header markdown token.
    """

    # pylint: disable=too-many-arguments
    def __init__(
        self,
        leading_whitespace: str,
        trailing_whitespace: str,
        did_start_with_separator: bool,
        delta: int,
        line_number: int,
        column_number: int,
    ) -> None:
        """
        Initialize an instance of the TableMarkdownRowToken class.
        """
        self.__leading_whitespace = leading_whitespace
        self.__trailing_whitespace = trailing_whitespace
        self.__did_start_with_separator = did_start_with_separator
        self.__delta = delta
        LeafMarkdownToken.__init__(
            self,
            MarkdownToken._token_table_row,
            extra_data=self.__compose_extra_data_field(),
            line_number=line_number,
            column_number=column_number,
            extracted_whitespace="",
            requires_end_token=True,
            type_id=MarkdownToken._token_table_row_type_id,
        )

    # pylint: enable=too-many-arguments

    def __compose_extra_data_field(self) -> Optional[str]:
        """
        Compose the object's self.extra_data field from the local object's variables.
        """
        composed_field = MarkdownToken.extra_data_separator.join(
            [
                self.__leading_whitespace,
                self.__trailing_whitespace,
                str(self.__did_start_with_separator),
                str(self.__delta),
            ]
        )
        self._set_extra_data(composed_field)
        return composed_field

    @property
    def leading_whitespace(self) -> str:
        """Gets any leading whitespace for this row."""
        return self.__leading_whitespace

    @property
    def trailing_whitespace(self) -> str:
        """Gets any trailing whitespace for this row."""
        return self.__trailing_whitespace

    @property
    def did_start_with_separator(self) -> bool:
        """Gets a value indicating whether the row started with a separator character."""
        return self.__did_start_with_separator

    @property
    def delta(self) -> int:
        """Gets the delta columns to add to ensure that this row has the required number of columns."""
        return self.__delta

    @override
    def _modify_token(self, field_name: str, field_value: Union[str, int]) -> bool:
        if field_name == "leading_whitespace" and isinstance(field_value, str):
            self.__leading_whitespace = field_value
            extra_data = self.__compose_extra_data_field()
            super()._set_extra_data(extra_data)
            return True
        return super()._modify_token(field_name, field_value)

    # pylint: disable=protected-access
    @staticmethod
    def get_markdown_token_type() -> str:
        """
        Get the type of markdown token for rehydration purposes.
        """
        return MarkdownToken._token_table_row

    # pylint: enable=protected-access

    def register_for_markdown_transform(
        self, registration_function: RegisterMarkdownTransformHandlersProtocol
    ) -> None:
        """
        Register any rehydration handlers for leaf markdown tokens.
        """
        registration_function(
            TableMarkdownRowToken,
            TableMarkdownRowToken.__rehydrate_table_row_start,
            TableMarkdownRowToken.__rehydrate_table_row_end,
        )

    @staticmethod
    def __rehydrate_table_row_start(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, current_token, context)
        context.block_stack.append(current_token)
        return cast(TableMarkdownRowToken, current_token).leading_whitespace + (
            "|"
            if cast(TableMarkdownRowToken, current_token).did_start_with_separator
            else ""
        )

    @staticmethod
    def __rehydrate_table_row_end(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
        next_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, next_token, context)
        del context.block_stack[-1]
        return (
            cast(EndMarkdownToken, current_token).extracted_whitespace
            + cast(
                TableMarkdownRowToken,
                cast(EndMarkdownToken, current_token).start_markdown_token,
            ).trailing_whitespace
            + "\n"
        )

    @staticmethod
    def register_for_html_transform(
        register_handlers: RegisterHtmlTransformHandlersProtocol,
    ) -> None:
        """
        Register any functions required to generate HTML from the tokens.
        """
        register_handlers(
            TableMarkdownRowToken,
            TableMarkdownRowToken.__handle_start_table_token,
            TableMarkdownRowToken.__handle_end_table_token,
        )

    @staticmethod
    def __handle_start_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (transform_state, next_token)

        output_parts.append(HtmlOpenTagItem("tr"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownRowToken.__handle_start_table_token_old(output_html)

    @staticmethod
    def __handle_end_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (transform_state, next_token)

        for _i in range(
            cast(
                TableMarkdownRowToken,
                cast(EndMarkdownToken, next_token).start_markdown_token,
            ).delta
        ):
            output_parts.append(HtmlOpenTagItem("td"))
            output_parts.append(HtmlCloseTagItem("td"))
            output_parts.append(FormatOnlyNewLineHtmlItem())
            break

        output_parts.append(HtmlCloseTagItem("tr"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownRowToken.__handle_end_table_token_old(
            output_html, next_token
        )

    @staticmethod
    def __handle_start_table_token_old(output_html: str) -> str:
        return "".join(
            [
                output_html,
                "<tr>",
                ParserHelper.newline_character,
            ]
        )

    @staticmethod
    def __handle_end_table_token_old(
        output_html: str,
        next_token: MarkdownToken,
    ) -> str:

        token_parts: List[str] = []
        for _i in range(
            cast(
                TableMarkdownRowToken,
                cast(EndMarkdownToken, next_token).start_markdown_token,
            ).delta
        ):
            token_parts.append(f"<td></td>{ParserHelper.newline_character}")
            break
        token_parts.extend(("</tr>", ParserHelper.newline_character))
        token_parts.insert(0, output_html)
        return "".join(token_parts)


class TableMarkdownRowItemToken(LeafMarkdownToken):
    """
    Class to provide for an encapsulation of the table header markdown token.
    """

    def __init__(
        self,
        leading_whitespace: str,
        column_alignment: Optional[str],
        line_number: int,
        column_number: int,
    ) -> None:
        """
        Initialize an instance of the TableMarkdownRowItemToken class.
        """
        self.__leading_whitespace: str = leading_whitespace
        self.__column_alignment = column_alignment
        LeafMarkdownToken.__init__(
            self,
            MarkdownToken._token_table_row_item,
            extra_data=self.__compose_extra_data_field(),
            line_number=line_number,
            column_number=column_number,
            extracted_whitespace=leading_whitespace,
            requires_end_token=True,
            type_id=MarkdownToken._token_table_row_item_type_id,
        )

    @property
    def leading_whitespace(self) -> str:
        """Get the leading whitespace for this row item's text."""
        return self.__leading_whitespace

    @property
    def column_alignment(self) -> Optional[str]:
        """Get the alignment of this row item's column."""
        return self.__column_alignment

    # pylint: disable=protected-access
    @staticmethod
    def get_markdown_token_type() -> str:
        """
        Get the type of markdown token for rehydration purposes.
        """
        return MarkdownToken._token_table_row_item

    # pylint: enable=protected-access

    def __compose_extra_data_field(self) -> Optional[str]:
        """
        Compose the object's self.extra_data field from the local object's variables.
        """
        composed_field = MarkdownToken.extra_data_separator.join(
            [
                self.leading_whitespace,
                self.column_alignment if self.column_alignment is not None else "",
            ]
        )
        self._set_extra_data(composed_field)
        return composed_field

    def register_for_markdown_transform(
        self, registration_function: RegisterMarkdownTransformHandlersProtocol
    ) -> None:
        """
        Register any rehydration handlers for leaf markdown tokens.
        """
        registration_function(
            TableMarkdownRowItemToken,
            TableMarkdownRowItemToken.__rehydrate_table_row_item_start,
            TableMarkdownRowItemToken.__rehydrate_table_row_item_end,
        )

    @staticmethod
    def __rehydrate_table_row_item_start(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, current_token, context)
        return cast(TableMarkdownRowItemToken, current_token).leading_whitespace

    @staticmethod
    def __rehydrate_table_row_item_end(
        context: MarkdownTransformContext,
        current_token: MarkdownToken,
        previous_token: Optional[MarkdownToken],
        next_token: Optional[MarkdownToken],
    ) -> str:
        """
        Rehydrate the link reference definition from the token.
        """
        _ = (previous_token, next_token, context)
        return cast(TableMarkdownRowItemToken, current_token).extracted_whitespace

    @staticmethod
    def register_for_html_transform(
        register_handlers: RegisterHtmlTransformHandlersProtocol,
    ) -> None:
        """
        Register any functions required to generate HTML from the tokens.
        """
        register_handlers(
            TableMarkdownRowItemToken,
            TableMarkdownRowItemToken.__handle_start_table_token,
            TableMarkdownRowItemToken.__handle_end_table_token,
        )

    @staticmethod
    def __handle_start_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (transform_state, next_token)

        table_token = cast(TableMarkdownRowItemToken, next_token)
        attributes_map: Dict[str, str] = {}
        if table_token.column_alignment:
            attributes_map["align"] = table_token.column_alignment
        output_parts.append(HtmlOpenTagItem("td", attributes_map))

        return TableMarkdownRowItemToken.__handle_start_table_token_old(
            output_html, table_token
        )

    @staticmethod
    def __handle_end_table_token(
        output_html: str,
        output_parts: List[HtmlItems],
        next_token: MarkdownToken,
        transform_state: TransformState,
    ) -> str:
        _ = (next_token, transform_state)

        output_parts.append(HtmlCloseTagItem("td"))
        output_parts.append(FormatOnlyNewLineHtmlItem())

        return TableMarkdownRowItemToken.__handle_end_table_token_old(output_html)

    @staticmethod
    def __handle_start_table_token_old(
        output_html: str, table_token: "TableMarkdownRowItemToken"
    ) -> str:
        if table_token.column_alignment:
            text_to_add = f'<td align="{table_token.column_alignment}">'
        else:
            text_to_add = "<td>"
        token_parts = [text_to_add]
        token_parts.insert(0, output_html)
        return "".join(token_parts)

    @staticmethod
    def __handle_end_table_token_old(
        output_html: str,
    ) -> str:
        return "".join([output_html, "</td>", ParserHelper.newline_character])
