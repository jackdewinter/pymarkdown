"""
Module to implement a plugin that ensures that nested Unordered List Items
start at predictable positions.
"""

from typing import Dict, List, Tuple, cast

from pymarkdown.general.parser_helper import ParserHelper
from pymarkdown.plugin_manager.plugin_details import (
    PluginDetailsV2,
    PluginDetailsV3,
    QueryConfigItem,
)
from pymarkdown.plugin_manager.plugin_scan_context import PluginScanContext
from pymarkdown.plugin_manager.rule_plugin import RulePlugin
from pymarkdown.plugins.utils.container_token_manager import ContainerTokenManager
from pymarkdown.tokens.block_quote_markdown_token import BlockQuoteMarkdownToken
from pymarkdown.tokens.leaf_markdown_token import LeafMarkdownToken
from pymarkdown.tokens.list_start_markdown_token import ListStartMarkdownToken
from pymarkdown.tokens.markdown_token import MarkdownToken


class RuleMd007(RulePlugin):
    """
    Class to implement a plugin that ensures that nested Unordered List Items
    start at predictable positions.
    """

    __PLUGIN_ID = "MD007"

    def __init__(self) -> None:
        """
        Initialize an instance of the RuleMd007 class.
        """
        super().__init__()
        self.__indent_basis = 0
        self.__start_indented = False
        self.__container_manager = ContainerTokenManager()
        self.__pending_fixes: Dict[MarkdownToken, int] = {}
        self.__closed_list_indent = 0
        self.__unsafe_indent = False

    def get_details(self) -> PluginDetailsV2:
        """
        Get the details for the plugin.
        """
        return PluginDetailsV3(
            plugin_name="ul-indent",
            plugin_id=RuleMd007.__PLUGIN_ID,
            plugin_enabled_by_default=True,
            plugin_description="Unordered list indentation",
            plugin_version="0.6.1",
            plugin_url="https://pymarkdown.readthedocs.io/en/latest/plugins/rule_md007.md",
            plugin_configuration="indent,start_indented",
            plugin_supports_fix=True,
            plugin_fix_level=3,
        )

    @classmethod
    def __validate_configuration_indent(cls, found_value: int) -> None:
        if found_value < 2 or found_value > 4:
            raise ValueError("Allowable values are between 2 and 4.")

    def initialize_from_config(self) -> None:
        """
        Event to allow the plugin to load configuration information.
        """
        self.__indent_basis = (
            self.plugin_configuration.get_integer_property_with_default(
                "indent",
                2,
                valid_value_fn=self.__validate_configuration_indent,
            )
        )
        self.__start_indented = (
            self.plugin_configuration.get_boolean_property_with_default(
                "start_indented",
                False,
            )
        )

    def query_config(self) -> List[QueryConfigItem]:
        """
        Query to find out the configuration that the rule is using.
        """
        return [
            QueryConfigItem("indent", self.__indent_basis),
            QueryConfigItem("start_indented", self.__start_indented),
        ]

    def starting_new_file(self) -> None:
        """
        Event that the a new file to be scanned is starting.
        """
        self.__container_manager.clear()
        self.__pending_fixes.clear()
        self.__closed_list_indent = 0
        self.__unsafe_indent = False

    def next_token(self, context: PluginScanContext, token: MarkdownToken) -> None:
        """
        Event that a new token is being processed.
        """
        # print(f">>>{token}".replace(ParserHelper.newline_character, "\\n"))
        self.__container_manager.premanage_container_tokens(token)
        if context.in_fix_mode:
            self.__check_list_boundary(context, token)

        if token.is_unordered_list_start or (
            token.is_new_list_item
            and self.__container_manager.container_token_stack[
                -1
            ].is_unordered_list_start
        ):
            self.__check(context, token)

        self.__container_manager.manage_container_tokens(
            token, use_new=True, use_new_two=True
        )

    def __check_list_boundary(
        self, context: PluginScanContext, token: MarkdownToken
    ) -> None:
        if not self.__pending_fixes:
            return

        stack = self.__container_manager.container_token_stack
        if token.is_list_end:
            closed = cast(ListStartMarkdownToken, stack[-1])
            last = closed.last_new_list_token or closed
            if last in self.__pending_fixes:
                # Keep the smallest continuation indent across consecutive ends.
                indent = last.column_number + 1 - self.__pending_fixes[last]
                self.__closed_list_indent = min(
                    self.__closed_list_indent or indent, indent
                )
            return

        # Wait for the first token after the list, even at the top level.
        if self.__closed_list_indent:
            overlaps = self.__would_capture_block(token)
            self.__closed_list_indent = 0
            if overlaps:
                self.__unsafe_indent = True
                # Keep adjacent lists together when one could contain the other.
                if token.is_unordered_list_start:
                    return
        if not any(parent.is_list_start for parent in stack):
            if not self.__unsafe_indent:
                for item, delta in self.__pending_fixes.items():
                    self.__check_apply_fix(context, item, delta)
            self.__pending_fixes.clear()
            self.__unsafe_indent = False

    def __would_capture_block(self, token: MarkdownToken) -> bool:
        overlaps = token.column_number > self.__closed_list_indent
        if token.is_leaf:
            leading = cast(LeafMarkdownToken, token).extracted_whitespace
            return bool(
                leading and (overlaps or token.is_html_block or token.is_setext_heading)
            )
        return overlaps and (token.is_block_quote_start or token.is_any_list_token)

    def __calculate_base_column_ordered_list(
        self, stack_index: int, ignore_list_starts: bool, container_base_column: int
    ) -> Tuple[bool, int]:
        if not ignore_list_starts:
            list_token = cast(
                ListStartMarkdownToken,
                self.__container_manager.container_token_stack[stack_index],
            )
            current_indent_level = (
                list_token.last_new_list_token.indent_level
                if list_token.last_new_list_token is not None
                else list_token.indent_level
            )
            container_base_column += current_indent_level
        ignore_list_starts = True
        return ignore_list_starts, container_base_column

    def __calculate_base_column_block_quote(
        self, stack_index: int, container_base_column: int, block_quote_base: int
    ) -> Tuple[bool, int, int]:
        block_quote_token = cast(
            BlockQuoteMarkdownToken,
            self.__container_manager.container_token_stack[stack_index],
        )
        bq_index = self.__container_manager.bq_line_index[stack_index + 1]
        assert block_quote_token.bleading_spaces is not None
        split_leading_spaces = block_quote_token.bleading_spaces.split(
            ParserHelper.newline_character
        )
        # print(f"bq_index={bq_index},split_leading_spaces={split_leading_spaces}")
        # print(f"split_leading_spaces[bq_index]={split_leading_spaces[bq_index]}=")
        assert not block_quote_base
        block_quote_base = container_base_column + len(split_leading_spaces[bq_index])
        container_base_column += len(split_leading_spaces[bq_index])
        ignore_list_starts = False
        return ignore_list_starts, container_base_column, block_quote_base

    def __calculate_base_column(self) -> Tuple[int, int, int]:
        container_base_column = 0
        block_quote_base = 0
        list_depth = 0
        if self.__container_manager.container_token_stack:
            stack_index = len(self.__container_manager.container_token_stack) - 1
            while (
                stack_index >= 0
                and self.__container_manager.container_token_stack[
                    stack_index
                ].is_unordered_list_start
            ):
                list_depth += 1
                stack_index -= 1
            # print(f"stack_index={stack_index}")
            ignore_list_starts = False
            while stack_index >= 0:
                # print(f"stack_index>{stack_index}," + \
                #   f"token={self.__container_token_stack[stack_index]}".replace(ParserHelper.newline_character, "\\n"))
                if self.__container_manager.container_token_stack[
                    stack_index
                ].is_ordered_list_start:
                    (
                        ignore_list_starts,
                        container_base_column,
                    ) = self.__calculate_base_column_ordered_list(
                        stack_index, ignore_list_starts, container_base_column
                    )
                elif self.__container_manager.container_token_stack[
                    stack_index
                ].is_block_quote_start:
                    (
                        ignore_list_starts,
                        container_base_column,
                        block_quote_base,
                    ) = self.__calculate_base_column_block_quote(
                        stack_index, container_base_column, block_quote_base
                    )
                    break
                # print(f"container_base_column>{container_base_column}")
                stack_index -= 1
        return container_base_column, block_quote_base, list_depth

    def __check_apply_fix(
        self,
        context: PluginScanContext,
        token: MarkdownToken,
        column_delta: int,
    ) -> None:

        if context.check_for_pragma_suppression(
            token.line_number, RuleMd007.__PLUGIN_ID, False
        ):
            return

        list_token = cast(ListStartMarkdownToken, token)

        # column_delta is the space before the list start and follow_space_delta
        # is the space following the list start, before the list text commences.
        follow_space_delta = (list_token.indent_level - list_token.column_number) - 1

        assert len(list_token.extracted_whitespace) >= column_delta
        adjusted_whitespace = list_token.extracted_whitespace[:-column_delta]

        self.register_fix_token_request(
            context,
            token,
            "next_token",
            "extracted_whitespace",
            adjusted_whitespace,
        )
        self.register_fix_token_request(
            context,
            token,
            "next_token",
            "indent_level",
            list_token.indent_level - column_delta - follow_space_delta,
        )
        if not token.is_new_list_item:
            self.register_fix_token_request(
                context,
                token,
                "next_token",
                "column_number",
                list_token.column_number - column_delta,
            )
            if list_token.leading_spaces:
                new_spaces = []
                total_delta = column_delta + follow_space_delta
                for i in list_token.leading_spaces.split("\n"):
                    if len(i) >= list_token.indent_level:
                        i = i[:-total_delta]
                    new_spaces.append(i)
                self.register_fix_token_request(
                    context,
                    list_token,
                    "next_token",
                    "leading_spaces",
                    "\n".join(new_spaces),
                )

    def __check(self, context: PluginScanContext, token: MarkdownToken) -> None:
        # print(f"{token}".replace(ParserHelper.newline_character, "\\n"))
        # print(f"{self.__container_token_stack}".replace(ParserHelper.newline_character, "\\n"))
        # print(f"{self.__bq_line_index}".replace(ParserHelper.newline_character, "\\n"))

        (
            container_base_column,
            block_quote_base,
            list_depth,
        ) = self.__calculate_base_column()
        # print(f"container_base_column={container_base_column}, block_quote_base={block_quote_base}, list_depth={list_depth}")

        # print(f"list_depth={list_depth}")
        if token.is_new_list_item:
            # print(f"list_depth={list_depth}")
            list_depth -= 1

        if self.__start_indented:
            # print(f"list_depth={list_depth}")
            list_depth += 1

        adjusted_column_number = token.column_number - 1 - container_base_column
        # print(f"adjusted_column_number={adjusted_column_number} = token.column_number({token.column_number}) -1 -container_base_column={container_base_column}")
        calculated_column_number = list_depth * self.__indent_basis
        # print(f"adjusted_column_number={adjusted_column_number}, calculated_column_number=" + \
        #   f"{calculated_column_number},block_quote_base={block_quote_base}")
        if adjusted_column_number > calculated_column_number:
            self.__check_2(
                context,
                token,
                block_quote_base,
                adjusted_column_number,
                calculated_column_number,
                container_base_column,
            )

    # pylint: disable=too-many-arguments
    def __check_2(
        self,
        context: PluginScanContext,
        token: MarkdownToken,
        block_quote_base: int,
        adjusted_column_number: int,
        calculated_column_number: int,
        container_base_column: int,
    ) -> None:
        if context.in_fix_mode:
            if block_quote_base and token.is_list_start:
                # In a quote, the parser can store an under-indented parent
                # paragraph as a continuation instead of closing the list.
                quoted = cast(ListStartMarkdownToken, token)
                if quoted.leading_spaces and any(
                    calculated_column_number + 2
                    <= len(spaces)
                    < quoted.indent_level - block_quote_base
                    for spaces in quoted.leading_spaces.split(
                        ParserHelper.newline_character
                    )
                ):
                    self.__unsafe_indent = True
            self.__pending_fixes[token] = (
                adjusted_column_number - calculated_column_number
            )
        else:
            # print(f"container_base_column={container_base_column}")
            if block_quote_base:
                container_base_column -= block_quote_base
            elif container_base_column:
                container_base_column += 1
            extra_error_information = (
                f"Expected: {calculated_column_number + container_base_column}, "
                + f"Actual={adjusted_column_number + container_base_column}"
            )
            self.report_next_token_error(
                context, token, extra_error_information=extra_error_information
            )

    # pylint: enable=too-many-arguments
