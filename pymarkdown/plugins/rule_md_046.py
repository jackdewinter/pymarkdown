"""
Module to implement a plugin that ensures the code blocks maintain a consistent style.
"""

import re
from typing import Dict, List, Optional, Tuple, Union, cast

from pymarkdown.general.parser_helper import ParserHelper
from pymarkdown.general.position_marker import PositionMarker
from pymarkdown.plugin_manager.plugin_details import (
    PluginDetails,
    PluginDetailsV3,
    QueryConfigItem,
)
from pymarkdown.plugin_manager.plugin_scan_context import PluginScanContext
from pymarkdown.plugin_manager.rule_plugin import RulePlugin
from pymarkdown.plugins.utils.leading_space_index_tracker import (
    LeadingSpaceIndexTracker,
)
from pymarkdown.tokens.blank_line_markdown_token import BlankLineMarkdownToken
from pymarkdown.tokens.block_quote_markdown_token import BlockQuoteMarkdownToken
from pymarkdown.tokens.fenced_code_block_markdown_token import (
    FencedCodeBlockMarkdownToken,
)
from pymarkdown.tokens.indented_code_block_markdown_token import (
    IndentedCodeBlockMarkdownToken,
)
from pymarkdown.tokens.list_start_markdown_token import ListStartMarkdownToken
from pymarkdown.tokens.markdown_token import EndMarkdownToken, MarkdownToken
from pymarkdown.tokens.new_list_item_markdown_token import NewListItemMarkdownToken
from pymarkdown.tokens.text_markdown_token import TextMarkdownToken


# pylint: disable=too-many-instance-attributes
class RuleMd046(RulePlugin):
    """
    Class to implement a plugin that ensures the code blocks maintain a consistent style.
    """

    __PLUGIN_ID = "MD046"

    __consistent_style = "consistent"
    __fenced_style = "fenced"
    __indented_style = "indented"
    __valid_styles = [
        __consistent_style,
        __fenced_style,
        __indented_style,
    ]

    def __init__(self) -> None:
        """
        Initialize an instance of the RuleMd046 class.
        """
        super().__init__()
        self.__style_type: str = ""
        self.__actual_style_type: str = ""
        self.__start_fix_token: Optional[MarkdownToken] = None
        self.__inner_fix_token: Optional[MarkdownToken] = None
        self.__token_before_start_fix_token: Optional[MarkdownToken] = None
        self.__last_token: Optional[MarkdownToken] = None
        self.__list_item_tokens: List[MarkdownToken] = []
        self.__have_list_on_item_line = False
        self.__have_closed_container_in_list = False
        self.__leading_space_index_tracker = LeadingSpaceIndexTracker()
        self.__container_prefixes: Dict[int, List[Tuple[int, str]]] = {}

    def get_details(self) -> PluginDetails:
        """
        Get the details for the plugin.
        """
        return PluginDetailsV3(
            plugin_name="code-block-style",
            plugin_id=RuleMd046.__PLUGIN_ID,
            plugin_enabled_by_default=True,
            plugin_description="Code block style",
            plugin_version="0.7.0",
            plugin_url="https://pymarkdown.readthedocs.io/en/latest/plugins/rule_md046.md",
            plugin_configuration="style",
            plugin_supports_fix=True,
        )

    @classmethod
    def __validate_configuration_style(cls, found_value: str) -> None:
        if found_value not in RuleMd046.__valid_styles:
            raise ValueError(f"Allowable values: {RuleMd046.__valid_styles}")

    def initialize_from_config(self) -> None:
        """
        Event to allow the plugin to load configuration information.
        """
        self.__style_type = self.plugin_configuration.get_string_property_with_default(
            "style",
            RuleMd046.__consistent_style,
            valid_value_fn=self.__validate_configuration_style,
        )

    def query_config(self) -> List[QueryConfigItem]:
        """
        Query to find out the configuration that the rule is using.
        """
        return [
            QueryConfigItem("style", self.__style_type),
        ]

    def starting_new_file(self) -> None:
        """
        Event that the a new file to be scanned is starting.
        """
        self.__actual_style_type = (
            self.__style_type
            if self.__style_type != RuleMd046.__consistent_style
            else ""
        )
        self.__last_token = None
        self.__start_fix_token = None
        self.__inner_fix_token = None
        self.__list_item_tokens = []
        self.__have_list_on_item_line = False
        self.__have_closed_container_in_list = False
        self.__leading_space_index_tracker.clear()
        self.__container_prefixes = {}

    def __track_containers(
        self, context: PluginScanContext, token: MarkdownToken
    ) -> None:
        if not token.is_end_token or token.is_end_of_stream:
            while (
                self.__leading_space_index_tracker.have_any_registered_container_ends()
            ):
                self.__apply_container_prefixes(context)
                closed_token, _ = (
                    self.__leading_space_index_tracker.process_container_end(token)
                )
                if closed_token.is_list_start:
                    del self.__list_item_tokens[-1]
                self.__have_closed_container_in_list = bool(self.__list_item_tokens)
                if not self.__list_item_tokens:
                    self.__have_list_on_item_line = False

        if (
            token.is_list_start
            and self.__list_item_tokens
            and self.__list_item_tokens[-1].is_new_list_item
            and self.__list_item_tokens[-1].line_number == token.line_number
        ):
            self.__have_list_on_item_line = True
        if token.is_block_quote_start or token.is_list_start:
            self.__leading_space_index_tracker.open_container(token)
        elif token.is_block_quote_end or token.is_list_end:
            self.__leading_space_index_tracker.register_container_end(token)
        elif token.is_new_list_item:
            self.__leading_space_index_tracker.nudge_list_container(token)
            self.__list_item_tokens[-1] = token
        if token.is_list_start:
            self.__list_item_tokens.append(token)
        self.__leading_space_index_tracker.track_since_last_non_end_token(token)

    @staticmethod
    def __get_container_prefixes(container_token: MarkdownToken) -> List[str]:
        if container_token.is_block_quote_start:
            prefixes = cast(BlockQuoteMarkdownToken, container_token).bleading_spaces
        else:
            prefixes = cast(ListStartMarkdownToken, container_token).leading_spaces
        return [] if prefixes is None else prefixes.split("\n")

    def __apply_container_prefixes(self, context: PluginScanContext) -> None:
        """
        Now that the container is closed, add the prefixes for any new fence lines.
        """
        container_index = (
            self.__leading_space_index_tracker.get_container_stack_size() - 1
        )
        new_prefixes = self.__container_prefixes.pop(container_index, None)
        if not new_prefixes:
            return
        container_token = self.__leading_space_index_tracker.get_container_stack_item(
            container_index
        )
        split_prefixes = self.__get_container_prefixes(container_token)
        for insert_index, prefix in new_prefixes[::-1]:
            split_prefixes.insert(insert_index, prefix)
        self.register_fix_token_request(
            context,
            container_token,
            "next_token",
            (
                "bleading_spaces"
                if container_token.is_block_quote_start
                else "leading_spaces"
            ),
            "\n".join(split_prefixes),
        )

    def __add_fence_prefixes(self, context: PluginScanContext) -> bool:
        """
        A fenced code block has two more lines than the indented code block that it
        replaces. Each container keeps one prefix per line, so the closest list and
        the closest block quote both need a prefix for each of those two lines.

        Returns False if the prefixes of the code block cannot be found, or if a list
        starts on the line of a later item of another list, as in `- - text`. Lines
        after such a list lose their prefixes when the document is written.
        """
        assert self.__start_fix_token is not None
        if self.__have_list_on_item_line:
            return False
        tracker = self.__leading_space_index_tracker
        list_index = block_quote_index = -1
        for container_index in range(tracker.get_container_stack_size()):
            if tracker.get_container_stack_item(container_index).is_block_quote_start:
                block_quote_index = container_index
            else:
                list_index = container_index

        code_line_count = self.__count_code_lines()
        new_prefixes: List[Tuple[int, int, str]] = []
        block_quote_prefix = ""
        if block_quote_index >= 0:
            line_index = self.__find_line_index(context, block_quote_index)
            prefixes = self.__get_container_prefixes(
                tracker.get_container_stack_item(block_quote_index)
            )
            last_index = line_index + code_line_count - 1
            if (
                not 0 <= line_index <= last_index < len(prefixes)
                or ">" not in prefixes[line_index]
                or ">" not in prefixes[last_index]
            ):
                return False
            block_quote_prefix = prefixes[line_index]
            new_prefixes.append((block_quote_index, line_index, block_quote_prefix))
        if list_index >= 0:
            line_index = self.__find_line_index(context, list_index)
            prefixes = self.__get_container_prefixes(
                tracker.get_container_stack_item(list_index)
            )
            item_token = cast(
                Union[ListStartMarkdownToken, NewListItemMarkdownToken],
                self.__list_item_tokens[-1],
            )
            # A list only holds what follows the prefix of a block quote around it.
            list_prefix = ""
            if list_index > block_quote_index:
                list_prefix = " " * (item_token.indent_level - len(block_quote_prefix))
            if item_token.line_number == self.__start_fix_token.line_number:
                # The item takes the place of the prefix, so there is no prefix to check
                # the index with. Containers closed earlier in the list may change it.
                if item_token.is_new_list_item and self.__have_closed_container_in_list:
                    return False
            elif (
                not 0 <= line_index < len(prefixes)
                or prefixes[line_index] != list_prefix
            ):
                return False
            new_prefixes.append((list_index, line_index, list_prefix))

        for container_index, line_index, prefix in new_prefixes:
            self.__container_prefixes.setdefault(container_index, []).extend(
                [(line_index + 1, prefix), (line_index + code_line_count, prefix)]
            )
        return True

    def __find_line_index(
        self, context: PluginScanContext, container_index: int
    ) -> int:
        """
        Find which of the container's prefixes belongs to the first line of the code.
        """
        assert self.__start_fix_token is not None
        tracker = self.__leading_space_index_tracker
        container_token = tracker.get_container_stack_item(container_index)
        code_line_number = self.__start_fix_token.line_number
        closed_info = tracker.get_closed_container_info(container_index)
        line_index = (
            code_line_number - container_token.line_number - closed_info.adjustment
        )
        for line_number in range(container_token.line_number + 1, code_line_number):
            if context.is_pragma_on_line(line_number):
                line_index -= 1
        if container_token.is_block_quote_start:
            return line_index + closed_info.count2
        return line_index - closed_info.list_nudge_count - 1

    def next_token(self, context: PluginScanContext, token: MarkdownToken) -> None:
        """
        Event that a new token is being processed.
        """
        if context.in_fix_mode:
            self.__track_containers(context, token)
        if self.__start_fix_token:
            if token.is_end_token:
                end_token = cast(EndMarkdownToken, token)
                assert end_token.start_markdown_token == self.__start_fix_token
                self.__fix(context, end_token)
                self.__token_before_start_fix_token = None
                self.__start_fix_token = None
                self.__inner_fix_token = None
            else:
                assert (
                    token.is_text
                ), "Once into a code block, should either be a text token or an end token."
                assert self.__inner_fix_token is None
                self.__inner_fix_token = token
        elif token.is_code_block:
            current_style = (
                RuleMd046.__fenced_style
                if token.is_fenced_code_block
                else RuleMd046.__indented_style
            )
            if not self.__actual_style_type:
                self.__actual_style_type = current_style
            if self.__actual_style_type != current_style:
                if context.in_fix_mode:
                    if not context.check_for_pragma_suppression(
                        token.line_number, RuleMd046.__PLUGIN_ID, False
                    ):
                        self.__start_fix_token = token
                        self.__token_before_start_fix_token = self.__last_token
                else:
                    extra_data = (
                        f"Expected: {self.__actual_style_type}; Actual: {current_style}"
                    )
                    self.report_next_token_error(
                        context, token, extra_error_information=extra_data
                    )
        self.__last_token = token

    def __count_code_lines(self) -> int:
        if not self.__inner_fix_token:
            return 0
        return 1 + ParserHelper.count_newlines_in_text(
            cast(TextMarkdownToken, self.__inner_fix_token).token_text
        )

    def __create_new_fenced_tokens(
        self, line_number: int
    ) -> Tuple[List[MarkdownToken], EndMarkdownToken]:
        # Blank lines alone never form an indented code block.
        assert isinstance(self.__inner_fix_token, TextMarkdownToken)
        collected_count = 3
        for run in re.finditer(r"`{3,}", self.__inner_fix_token.token_text):
            collected_count = max(collected_count, len(run.group()) + 1)
        new_fenced_start_token = FencedCodeBlockMarkdownToken(
            fence_character="`",
            fence_count=collected_count,
            extracted_text="",
            pre_extracted_text="",
            text_after_extracted_text="",
            pre_text_after_extracted_text="",
            extracted_whitespace="",
            extracted_whitespace_before_info_string="",
            position_marker=PositionMarker(line_number, 0, ""),
        )
        extracted_spaces = ""
        extra_end_data = f"{extracted_spaces}:{collected_count}"
        new_end_token = EndMarkdownToken(
            new_fenced_start_token.token_name,
            extracted_whitespace="",
            extra_end_data=extra_end_data,
            start_markdown_token=new_fenced_start_token,
            was_forced=False,
            line_number=line_number + self.__count_code_lines() + 1,
        )
        replacement_tokens: List[MarkdownToken] = [new_fenced_start_token]
        return replacement_tokens, new_end_token

    def __create_new_indented_tokens(
        self, line_number: int
    ) -> Tuple[List[MarkdownToken], EndMarkdownToken]:
        new_indented_start_token = IndentedCodeBlockMarkdownToken(
            extracted_whitespace="    ", line_number=line_number, column_number=0
        )
        new_end_token = EndMarkdownToken(
            new_indented_start_token.token_name,
            extracted_whitespace="",
            extra_end_data=None,
            start_markdown_token=new_indented_start_token,
            was_forced=False,
            line_number=line_number + self.__count_code_lines() - 1,
        )

        if self.__inner_fix_token:
            inner_text_token = cast(TextMarkdownToken, self.__inner_fix_token)
            newlines_in_inner_text_token = ParserHelper.count_newlines_in_text(
                inner_text_token.token_text
            )
            for _ in range(newlines_in_inner_text_token):
                new_indented_start_token.add_indented_whitespace("    ")
        replacement_tokens = [cast(MarkdownToken, new_indented_start_token)]
        return replacement_tokens, new_end_token

    def __fix(self, context: PluginScanContext, end_fix_token: MarkdownToken) -> None:
        assert self.__start_fix_token is not None
        line_number = self.__start_fix_token.line_number
        if self.__actual_style_type == RuleMd046.__fenced_style:
            if not self.__add_fence_prefixes(context):
                return
            replacement_tokens, new_end_token = self.__create_new_fenced_tokens(
                line_number
            )
        else:
            blank_line_tokens: List[MarkdownToken] = []
            if (
                self.__token_before_start_fix_token
                and self.__token_before_start_fix_token.is_paragraph_end
            ):
                blank_line_tokens.append(
                    BlankLineMarkdownToken(
                        extracted_whitespace="",
                        position_marker=PositionMarker(line_number, 0, ""),
                    )
                )
                line_number += 1
            code_tokens, new_end_token = self.__create_new_indented_tokens(line_number)
            replacement_tokens = blank_line_tokens + code_tokens

        if self.__inner_fix_token:
            replacement_tokens.append(self.__inner_fix_token)
        replacement_tokens.append(new_end_token)

        assert not context.is_during_line_pass
        self.register_replace_tokens_request(
            context, self.__start_fix_token, end_fix_token, replacement_tokens
        )
        # assert not context.is_during_line_pass
        self.__start_fix_token = None
        self.__inner_fix_token = None


# pylint: enable=too-many-instance-attributes
