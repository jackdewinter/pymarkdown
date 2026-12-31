"""
Module to implement a plugin that looks for spaces within link labels.
"""

from typing import List, Tuple, cast

from pymarkdown.general.constants import Constants
from pymarkdown.plugin_manager.plugin_details import PluginDetailsV2
from pymarkdown.plugin_manager.plugin_scan_context import PluginScanContext
from pymarkdown.plugin_manager.rule_plugin import RulePlugin
from pymarkdown.tokens.link_reference_definition_markdown_token import (
    LinkReferenceDefinitionMarkdownToken,
)
from pymarkdown.tokens.list_start_markdown_token import ListStartMarkdownToken
from pymarkdown.tokens.markdown_token import MarkdownToken
from pymarkdown.tokens.paragraph_markdown_token import ParagraphMarkdownToken
from pymarkdown.tokens.reference_markdown_token import ReferenceMarkdownToken


class RuleMd039(RulePlugin):
    """
    Class to implement a plugin that looks for spaces within link labels.
    """

    __PLUGIN_ID = "MD039"

    def __init__(self) -> None:
        """Track soft break fixes until all list indentation is known."""
        super().__init__()
        self.__soft_break_fixes: List[Tuple[MarkdownToken, str]] = []
        self.__containers: List[MarkdownToken] = []
        self.__unsafe_indent = False

    def starting_new_file(self) -> None:
        """Reset pending fixes for each document."""
        self.__soft_break_fixes.clear()
        self.__containers.clear()
        self.__unsafe_indent = False

    def completed_file(self, context: PluginScanContext) -> None:
        """A token fix rehydrates the entire file, including other labels."""
        if not self.__unsafe_indent:
            for token, text in self.__soft_break_fixes:
                self.register_fix_token_request(
                    context, token, "completed_file", "text_from_blocks", text
                )

    def get_details(self) -> PluginDetailsV2:
        """
        Get the details for the plugin.
        """
        return PluginDetailsV2(
            plugin_name="no-space-in-links",
            plugin_id=RuleMd039.__PLUGIN_ID,
            plugin_enabled_by_default=True,
            plugin_description="Spaces inside link text",
            plugin_version="0.5.2",
            plugin_url="https://pymarkdown.readthedocs.io/en/latest/plugins/rule_md039.md",
            plugin_supports_fix=True,
        )

    def __fix_label(
        self, context: PluginScanContext, token: ReferenceMarkdownToken
    ) -> None:
        """Trim label edges without removing or creating Markdown hard breaks."""
        if context.is_during_line_pass or context.check_for_pragma_suppression(
            token.line_number, RuleMd039.__PLUGIN_ID, False
        ):
            return

        text = token.text_from_blocks
        whitespace = Constants.ascii_whitespace.replace("\n", "")
        if token.label_type == Constants.link_type__inline and "\n" in text:
            # Indentation after a newline belongs to the paragraph. Spaces
            # before it belong to the label and may form a hard break.
            first_line = text.partition("\n")[0]
            if first_line.strip(whitespace) or not first_line.endswith("  "):
                text = text.lstrip(whitespace)
            text = text.rstrip(whitespace)
            if text.endswith((" \n", "\t\n")) and not text.endswith("  \n"):
                trimmed = text[:-1].rstrip(" \t")
                if not trimmed.endswith("\\"):
                    self.__soft_break_fixes.append((token, trimmed + "\n"))
                    return
        else:
            text = text.strip(whitespace)

        if text != token.text_from_blocks:
            self.register_fix_token_request(
                context, token, "next_token", "text_from_blocks", text
            )

    def __track_indentation(self, token: MarkdownToken) -> None:
        """Check the active list, since item markers have no indentation record."""
        if token.is_list_start or token.is_block_quote_start:
            self.__containers.append(token)
        elif token.is_container_end_token:
            self.__containers.pop()
        elif (
            token.is_paragraph
            and self.__containers
            and self.__containers[-1].is_list_start
        ):
            paragraph = cast(ParagraphMarkdownToken, token)
            continuation = paragraph.extracted_whitespace.partition("\n")[2]
            listing = cast(ListStartMarkdownToken, self.__containers[-1])
            # A tab consumed entirely by the list is safe. Rehydrating a quoted
            # continuation can repeat the tab or prepend spaces to it.
            if continuation.strip("\n") and (
                "\t" in (listing.leading_spaces or "")
                or (
                    "\t" in continuation
                    and any(t.is_block_quote_start for t in self.__containers)
                )
            ):
                self.__unsafe_indent = True

    def next_token(self, context: PluginScanContext, token: MarkdownToken) -> None:
        """
        Event that a new token is being processed.
        """
        if context.in_fix_mode and not context.is_during_line_pass:
            self.__track_indentation(token)
        if token.is_inline_link or token.is_inline_image:
            link_token = cast(ReferenceMarkdownToken, token)
            if context.in_fix_mode:
                self.__fix_label(context, link_token)
            elif link_token.text_from_blocks != link_token.text_from_blocks.strip(
                Constants.ascii_whitespace
            ):
                self.report_next_token_error(context, token)
        elif token.is_link_reference_definition:
            link_def_token = cast(LinkReferenceDefinitionMarkdownToken, token)
            assert link_def_token.link_name_debug is not None
            stripped_text_from_blocks = link_def_token.link_name_debug.strip(
                Constants.ascii_whitespace
            )
            if link_def_token.link_name_debug != stripped_text_from_blocks:
                if context.in_fix_mode:
                    if not context.check_for_pragma_suppression(
                        token.line_number, RuleMd039.__PLUGIN_ID, False
                    ):
                        self.register_fix_token_request(
                            context,
                            token,
                            "next_token",
                            "link_name_debug",
                            stripped_text_from_blocks,
                        )
                else:
                    self.report_next_token_error(context, token)
