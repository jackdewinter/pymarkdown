"""
Module to provide a tokenization of a markdown-encoded string.
"""

from abc import ABC, abstractmethod, abstractproperty
from enum import Enum
from typing import List, Optional

from pymarkdown.general.parser_helper import ParserHelper


class SourceProvider(ABC):
    """
    Class to provide for an abstract definition of an instance that provides
    information about the input source.
    """

    # pylint: disable=deprecated-decorator
    @abstractproperty
    def is_at_end_of_file(self) -> bool:
        """
        Whether the provider has reached the end of the input.
        """

    # pylint: enable=deprecated-decorator

    @abstractmethod
    def get_next_line(self) -> Optional[str]:
        """
        Get the next line from the source provider.
        """


class InMemorySourceProvider(SourceProvider):
    """
    Class to provide for a source provider that is totally within memory.
    """

    def __init__(self, source_text: str) -> None:
        """
        Initialize an instance of the InMemorySourceProvider class.
        """
        self.__next_line_tuple: List[str] = source_text.split(
            ParserHelper.newline_character, 1
        )

    @property
    def is_at_end_of_file(self) -> bool:
        """
        Whether the provider has reached the end of the input.
        """
        return not self.__next_line_tuple

    def get_next_line(self) -> Optional[str]:
        """
        Get the next line from the source provider.
        """
        token_to_use = None
        if not self.is_at_end_of_file:
            token_to_use = self.__next_line_tuple[0]
            if len(self.__next_line_tuple) == 2:
                self.__next_line_tuple = self.__next_line_tuple[1].split(
                    ParserHelper.newline_character, 1
                )
            else:
                assert self.__next_line_tuple
                self.__next_line_tuple = []
        return token_to_use


class LineEndingsReport(Enum):
    """Report on what kind of lines endings the document used."""

    CRLF = 0
    LF = 1
    MOSTLY_CRLF = 5
    MOSTLY_LF = 6
    EQUAL_LF_CRLF = 10
    NO_LF_CRLF = 11


class FileSourceProvider(SourceProvider):
    """
    Class to provide for a source provider that is on media as a file.
    """

    def __init__(self, file_to_open: str) -> None:
        """
        Initialize an instance of the FileSourceProvider class.
        """

        with open(file_to_open, encoding="utf-8", newline="") as file_to_parse:
            file_as_lines = file_to_parse.readlines()

        self.__read_lines: List[str] = []
        self.__read_index, did_line_end_in_newline = 0, True
        num_crlf = 0
        num_lf = 0
        for next_line in file_as_lines:
            ends_with_crlf = next_line.endswith("\r\n")
            ends_with_lf = next_line.endswith(ParserHelper.newline_character)
            did_line_end_in_newline = ends_with_crlf or ends_with_lf
            if ends_with_crlf:
                next_line = next_line[:-2]
                num_crlf += 1
            elif ends_with_lf:
                next_line = next_line[:-1]
                num_lf += 1
            self.__read_lines.append(next_line)

        self.__did_final_line_end_with_newline = did_line_end_in_newline
        self.__reported_line_endings = self.__calculate_line_endings(num_crlf, num_lf)
        if did_line_end_in_newline:
            self.__read_lines.append("")

    def __calculate_line_endings(self, num_crlf: int, num_lf: int) -> LineEndingsReport:
        if num_crlf == 0 and num_lf == 0:
            return LineEndingsReport.NO_LF_CRLF

        # Determine dominant ending
        if num_crlf and num_lf <= 0:
            return LineEndingsReport.CRLF
        if num_crlf <= 0 and num_lf:
            return LineEndingsReport.LF
        if num_crlf > num_lf:
            return LineEndingsReport.MOSTLY_CRLF
        if num_lf > num_crlf:
            return LineEndingsReport.MOSTLY_LF
        return LineEndingsReport.EQUAL_LF_CRLF

    @property
    def reported_line_endings(self) -> LineEndingsReport:
        """Get a report on the line endings used for the file source."""
        return self.__reported_line_endings

    @property
    def did_final_line_end_with_newline(self) -> bool:
        """
        Indicate whether the final line of the file ended with a newline.
        """
        return self.__did_final_line_end_with_newline

    @property
    def is_at_end_of_file(self) -> bool:
        """
        Whether the provider has reached the end of the input.
        """
        return self.__read_index >= len(self.__read_lines)

    def get_next_line(self) -> Optional[str]:
        """
        Get the next line from the source provider.
        """
        token_to_use = None
        if not self.is_at_end_of_file:
            token_to_use = self.__read_lines[self.__read_index]
            self.__read_index += 1
        return token_to_use

    def reset_to_start(self) -> None:
        """
        Reset the provider to the start of the stream.
        """
        self.__read_index = 0
