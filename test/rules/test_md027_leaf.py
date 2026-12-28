"""
Module to provide tests related to the MD027 rule.
"""

import os
from test.markdown_scanner import MarkdownScanner
from test.rules.utils import (
    calculate_fix_tests,
    execute_fix_test,
    execute_scan_test,
    id_test_plug_rule_fn,
    pluginRuleTest,
)
from test.utils import assert_file_is_as_expected, write_temporary_configuration
from typing import List, Tuple

import pytest

source_path = os.path.join("test", "resources", "rules", "md027") + os.sep

__plugin_disable_md009 = "md009"
__plugin_disable_md022 = "md022"
__plugin_disable_md022_md023 = "md022,md023"
__plugin_disable_md023 = "md023"
__plugin_disable_md031 = "md031"

scanTests = [
    pluginRuleTest(
        "good_block_quote_atx_heading",
        source_file_name=f"{source_path}good_block_quote_atx_heading.md",
        disable_rules=__plugin_disable_md022,
    ),
    pluginRuleTest(
        "bad_block_quote_atx_heading",
        source_file_name=f"{source_path}bad_block_quote_atx_heading.md",
        disable_rules=__plugin_disable_md022_md023,
        source_file_contents="""> this is text
>  # New Heading
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
> # New Heading
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_atx_heading",
        disable_rules=__plugin_disable_md022_md023,
        source_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  # New Heading
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  # New Heading
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_atx_heading",
        disable_rules=__plugin_disable_md022_md023,
        source_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  # New Heading
>
>  ## Another New Heading
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:5:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  # New Heading
>
> ## Another New Heading
""",
    ),
    pluginRuleTest(
        "good_block_quote_setext_heading",
        source_file_name=f"{source_path}good_block_quote_setext_heading.md",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_heading_first_line",
        source_file_name=f"{source_path}bad_block_quote_setext_heading_first_line.md",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
>  a setext heading
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
> ---
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_setext_heading_first_line",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> ---
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> ---
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_setext_heading_first_line",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> ---
>
>  another setext heading
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:7:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
    """,
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> ---
>
> another setext heading
> ---
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_heading_second_line",
        source_file_name=f"{source_path}bad_block_quote_setext_heading_second_line.md",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
>  ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:4:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
> ---
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_setext_heading_second_line",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ---
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ---
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_setext_heading_second_line",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ---
>
> another setext heading
>  ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:8:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
    """,
        fix_expected_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ---
>
> another setext heading
> ---
""",
    ),
    pluginRuleTest(
        "good_block_quote_setext_heading_multiples",
        source_file_name=f"{source_path}good_block_quote_setext_heading_multiples.md",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_heading_multiples_first",
        source_file_name=f"{source_path}bad_block_quote_setext_heading_multiples_first.md",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
>  a setext heading
> that is not properly
> indented
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_setext_heading_multiples_first",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> that is not properly
> indented
> ---
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_setext_heading_multiples_first",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> that is not properly
> indented
> ---
>
> **********
>
>  another setext heading
> that is not properly
> indented
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:11:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  a setext heading
> that is not properly
> indented
> ---
>
> **********
>
> another setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_heading_multiples_middle",
        source_file_name=f"{source_path}bad_block_quote_setext_heading_multiples_middle.md",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
>  that is not properly
> indented
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:4:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_setext_heading_multiples_middle",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  that is not properly
> indented
> ---
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_setext_heading_multiples_middle",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  that is not properly
> indented
> ---
>
> *******
>
> another setext heading
>  that is not properly
> indented
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:12:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  that is not properly
> indented
> ---
>
> *******
>
> another setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "good_block_quote_setext_heading_multiples_middle___X",
        disable_rules=__plugin_disable_md009,
        source_file_contents="""> this is text
>
> a setext heading\a
> that is not properly\a
> indented
> ---
""".replace("\a", " "),
    ),
    pluginRuleTest(
        "bad_block_quote_setext_heading_multiples_last",
        source_file_name=f"{source_path}bad_block_quote_setext_heading_multiples_last.md",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
> that is not properly
>  indented
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:5:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_setext_heading_multiples_last",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
> that is not properly
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  indented
> ---
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
> a setext heading
> that is not properly
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  indented
> ---
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_setext_heading_multiples_last",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
> that is not properly
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  indented
> ---
>
> ********
>
> this is text
>
> another setext heading
> that is not properly
>  indented
> ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:15:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
> that is not properly
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  indented
> ---
>
> ********
>
> this is text
>
> another setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_heading_multiples_last_x",
        disable_rules=__plugin_disable_md023,
        source_file_contents="""> this is text
>
> a setext heading
> that is not properly
> indented
>  ---
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:6:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> a setext heading
> that is not properly
> indented
> ---
""",
    ),
    pluginRuleTest(
        "good_block_quote_thematic",
        source_file_name=f"{source_path}good_block_quote_thematic.md",
    ),
    pluginRuleTest(
        "bad_block_quote_thematic",
        source_file_contents="""> this is text
>
>  ------
>
> a real test
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> ------
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_thematic",
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ------
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ------
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_thematic",
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ------
>
>  ------
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:6:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
    """,
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ------
>
> ------
""",
    ),
    pluginRuleTest(
        "good_block_quote_html",
        source_file_name=f"{source_path}good_block_quote_html.md",
    ),
    pluginRuleTest(
        "good_block_quote_html_first",
        source_file_name=f"{source_path}good_block_quote_html_first.md",
    ),
    pluginRuleTest(
        "good_block_quote_html_middle",
        source_file_name=f"{source_path}good_block_quote_html_middle.md",
    ),
    pluginRuleTest(
        "good_block_quote_html_last",
        source_file_name=f"{source_path}good_block_quote_html_last.md",
        source_file_contents="""> this is text
> <!--
> this is a comment
>  -->
> a real test
""",
    ),
    pluginRuleTest(
        "good_block_quote_fenced",
        source_file_name=f"{source_path}good_block_quote_fenced.md",
        source_file_contents="""> this is text
> ```code
> this is a fenced block
> ```
> a real test
""",
        disable_rules=__plugin_disable_md031,
    ),
    pluginRuleTest(
        "good_block_quote_fenced_middle",
        source_file_name=f"{source_path}good_block_quote_fenced_middle.md",
        source_file_contents="""> this is text
> ```code
>  this is a fenced block
> ```
> a real test
""",
        disable_rules=__plugin_disable_md031,
    ),
    pluginRuleTest(
        "bad_block_quote_fenced_first",
        source_file_name=f"{source_path}bad_block_quote_fenced_first.md",
        disable_rules=__plugin_disable_md031,
        source_file_contents="""> this is text
>  ```code
> this is a fenced block
> ```
> a real test
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
> ```code
> this is a fenced block
> ```
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_fenced_first",
        disable_rules=__plugin_disable_md031,
        source_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ```code
> this is a fenced block
> ```
> a real test
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ```code
> this is a fenced block
> ```
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_fenced_first",
        disable_rules=__plugin_disable_md031,
        source_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ```code
> this is a fenced block
> ```
> a real test
>  ```code
> this is a fenced block
> ```
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:7:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  ```code
> this is a fenced block
> ```
> a real test
> ```code
> this is a fenced block
> ```
""",
    ),
    pluginRuleTest(
        "bad_block_quote_fenced_last",
        source_file_name=f"{source_path}bad_block_quote_fenced_last.md",
        disable_rules=__plugin_disable_md031,
        source_file_contents="""> this is text
> ```code
> this is a fenced block
>   ```
> a real test
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:4:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
> ```code
> this is a fenced block
> ```
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_fenced_last",
        disable_rules=__plugin_disable_md031,
        source_file_contents="""> this is text
> ```code
> this is a fenced block
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>   ```
> a real test
""",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
> ```code
> this is a fenced block
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>   ```
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_fenced_last",
        disable_rules=__plugin_disable_md031,
        source_file_contents="""> this is text
> ```code
> this is a fenced block
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>   ```
> a real test
> ```code
> this is a fenced block
>   ```
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:9:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
> ```code
> this is a fenced block
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>   ```
> a real test
> ```code
> this is a fenced block
> ```
""",
    ),
    pluginRuleTest(
        "good_block_quote_indented",
        source_file_name=f"{source_path}good_block_quote_indented.md",
    ),
    pluginRuleTest(
        "good_block_quote_indented_first",
        source_file_name=f"{source_path}good_block_quote_indented_first.md",
    ),
    pluginRuleTest(
        "good_block_quote_indented_middle",
        source_file_name=f"{source_path}good_block_quote_indented_middle.md",
    ),
    pluginRuleTest(
        "good_block_quote_indented_last",
        source_file_name=f"{source_path}good_block_quote_indented_last.md",
        source_file_contents="""> this is text
>
>     this is
>     an
>      indented block
>
> a real test
""",
    ),
    pluginRuleTest(
        "good_block_quote_lrd",
        source_file_name=f"{source_path}good_block_quote_lrd.md",
        disable_rules="md053",
    ),
    pluginRuleTest(
        "bad_block_quote_lrd",
        source_file_contents="""> this is text
>
>  [label]: /url "title"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
    """,
        fix_expected_file_contents="""> this is text
>
> [label]: /url "title"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_lrd",
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [label]: /url "title"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [label]: /url "title"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_lrd",
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [label]: /url "title"
>
>  [label]: /url "title"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:6:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [label]: /url "title"
>
> [label]: /url "title"
>
> a real test
""",
    ),
    pluginRuleTest(
        "good_block_quote_lrd_multiple",
        source_file_name=f"{source_path}good_block_quote_lrd_multiple.md",
        disable_rules="md053",
    ),
    pluginRuleTest(
        "bad_block_quote_lrd_multiple_one",
        source_file_name=f"{source_path}bad_block_quote_lrd_multiple_one.md",
        source_file_contents="""> this is text
>
>  [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_lrd_multiple_one",
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_lrd_multiple_one",
        source_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [lab
> el]:
> /url
> "tit
> le"
>
>  [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:10:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  [lab
> el]:
> /url
> "tit
> le"
>
> [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "bad_block_quote_lrd_no_title",
        source_file_contents="""> this is text
>
>  [lab
> el]:
> /url
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
> /url
>
> a real test
""",
    ),
    pluginRuleTest(
        "good_block_quote_lrd_multiple_two",
        source_file_contents="""> this is text
>
> [lab
>  el]:
> /url
> "tit
> le"
>
> a real test
""",
        disable_rules="md053",
    ),
    pluginRuleTest(
        "bad_block_quote_lrd_multiple_three",
        # source_file_name=f"{source_path}bad_block_quote_lrd_multiple_three.md",
        source_file_contents="""> this is text
>
> [lab
> el]:
>  /url
> "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:5:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_lrd_multiple_three",
        source_file_contents="""> this is text
>
> [lab
> el]:
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  /url
> "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_lrd_multiple_three",
        source_file_contents="""> this is text
>
> [lab
> el]:
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  /url
> "tit
> le"
>
> [lab
> el]:
>  /url
> "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:12:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
    """,
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  /url
> "tit
> le"
>
> [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "bad_block_quote_lrd_multiple_four",
        source_file_name=f"{source_path}bad_block_quote_lrd_multiple_four.md",
        source_file_contents="""> this is text
>
> [lab
> el]:
> /url
>  "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:6:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_lrd_multiple_four",
        source_file_contents="""> this is text
>
> [lab
> el]:
> /url
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=0,
        fix_expected_output="",  # Nothing got fixed
        fix_expected_return_code=0,  # Nothing got fixed
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
> /url
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "disabled_and_enabled_bad_block_quote_lrd_multiple_four",
        source_file_contents="""> this is text
>
> [lab
> el]:
> /url
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  "tit
> le"
>
> [lab
> el]:
> /url
>  "tit
> le"
>
> a real test
""",
        disable_rules="md053",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:13:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
    """,
        fix_expected_file_contents="""> this is text
>
> [lab
> el]:
> /url
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  "tit
> le"
>
> [lab
> el]:
> /url
> "tit
> le"
>
> a real test
""",
    ),
    pluginRuleTest(
        "good_block_quote_lrd_multiple_five",
        source_file_name=f"{source_path}good_block_quote_lrd_multiple_five.md",
        disable_rules="md053",
    ),
    pluginRuleTest(
        "bad_block_quote_link_multiple_extra",
        source_file_name=f"{source_path}bad_block_quote_link_multiple_extra.md",
        source_file_contents="""> this is text
> [a not
>  so
>  simple](/link
> "a
>  title"
>  )
> a real test
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:4:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:6:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:7:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> this is text
> [a not
> so
> simple](/link
> "a
> title"
> )
> a real test
""",
    ),
    pluginRuleTest(
        "good_block_quote_setext_h2_backslash_hard_break",
        source_file_contents="""> a\\
> b
> -
""",
        fix_expected_output="",
        fix_expected_return_code=0,
        fix_expected_file_contents="""> a\\
> b
> -
""",
    ),
    pluginRuleTest(
        "good_block_quote_setext_h1_backslash_hard_break",
        source_file_contents="""> a\\
> b
> =
""",
        fix_expected_output="",
        fix_expected_return_code=0,
        fix_expected_file_contents="""> a\\
> b
> =
""",
    ),
    pluginRuleTest(
        "good_block_quote_setext_h2_two_space_hard_break",
        source_file_contents="""> a\a\a
> b
> -
""".replace("\a", " "),
        fix_expected_output="",
        fix_expected_return_code=0,
        fix_expected_file_contents="""> a\a\a
> b
> -
""".replace("\a", " "),
    ),
    pluginRuleTest(
        "good_block_quote_setext_h1_two_space_hard_break",
        source_file_contents="""> a\a\a
> b
> =
""".replace("\a", " "),
        fix_expected_output="",
        fix_expected_return_code=0,
        fix_expected_file_contents="""> a\a\a
> b
> =
""".replace("\a", " "),
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_indent_all",
        disable_rules=__plugin_disable_md023,
        source_file_contents=""">  a\\
>  b
>  -
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:1:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\\
> b
> -
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h1_two_space_hard_break_indent_all",
        disable_rules=__plugin_disable_md023,
        source_file_contents=""">  a\a\a
>  b
>  =
""".replace("\a", " "),
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:1:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\a\a
> b
> =
""".replace("\a", " "),
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_indent_second_line",
        source_file_contents="""> a\\
>  b
> -
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\\
> b
> -
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h1_two_space_hard_break_indent_second_line",
        source_file_contents="""> a\a\a
>  b
> =
""".replace("\a", " "),
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\a\a
> b
> =
""".replace("\a", " "),
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_misaligned",
        source_file_contents=""" > a\\
>  b
 > -
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents=""" > a\\
> b
 > -
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_plus_one_misaligned",
        source_file_contents=""" > a\\
 >  b
> -
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:4: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents=""" > a\\
 > b
> -
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_multiple_backslash_hard_breaks",
        source_file_contents="""> a\\
>  b\\
>  c
> -
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\\
> b\\
> c
> -
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h1_multiple_two_space_hard_breaks",
        source_file_contents="""> a\a\a
>  b\a\a
>  c
> =
""".replace("\a", " "),
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
{temp_source_path}:3:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\a\a
> b\a\a
> c
> =
""".replace("\a", " "),
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_followed_by_paragraph",
        source_file_contents="""> a\\
> b
> -
>
>  after
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:5:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\\
> b
> -
>
> after
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_nested",
        source_file_contents="""> > a\\
> >  b
> > -
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:5: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> > a\\
> > b
> > -
""",
    ),
    pluginRuleTest(
        "disabled_bad_block_quote_setext_h2_backslash_hard_break_second_line",
        source_file_contents="""> a\\
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  b
> -
""",
        scan_expected_return_code=0,
        fix_expected_output="",
        fix_expected_return_code=0,
        fix_expected_file_contents="""> a\\
<!-- pyml disable-next-line no-multiple-space-blockquote-->
>  b
> -
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_in_list",
        disable_rules=__plugin_disable_md022,
        source_file_contents="""> 1. a\\
>    b
>    ---
>
>  after
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:5:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> 1. a\\
>    b
>    ---
>
> after
""",
    ),
    pluginRuleTest(
        "bad_block_quote_setext_h2_backslash_hard_break_then_emphasis",
        source_file_contents="""> a\\
>  *b*
> -
""",
        scan_expected_return_code=1,
        scan_expected_output="""{temp_source_path}:2:3: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)
""",
        fix_expected_file_contents="""> a\\
> *b*
> -
""",
    ),
    pluginRuleTest(
        "good_block_quote_setext_h2_backslash_hard_break_in_link",
        source_file_contents="""> [a\\
> b](/url)
> -
""",
        fix_expected_output="",
        fix_expected_return_code=0,
        fix_expected_file_contents="""> [a\\
> b](/url)
> -
""",
    ),
    #
    # add table
    #
]


@pytest.mark.rules
@pytest.mark.parametrize("test", scanTests, ids=id_test_plug_rule_fn)
def test_md027_scan(test: pluginRuleTest) -> None:
    """
    Execute a parameterized scan test for plugin md001.
    """
    execute_scan_test(test, "md027")


@pytest.mark.rules
@pytest.mark.parametrize(
    "test", calculate_fix_tests(scanTests), ids=id_test_plug_rule_fn
)
def test_md027_fix(test: pluginRuleTest) -> None:
    """
    Execute a parameterized fix test for plugin md001.
    """
    execute_fix_test(test)


@pytest.mark.rules
@pytest.mark.parametrize(
    "source_contents,expected_contents,expect_first_fix",
    [
        ("> a\\\n> b\n> -\n", "> a\\\n> b\n> -\n", False),
        ("> a\\\n> b\n> =\n", "> a\\\n> b\n> =\n", False),
        ("> a  \n> b\n> -\n", "> a  \n> b\n> -\n", False),
        ("> a  \n> b\n> =\n", "> a  \n> b\n> =\n", False),
        (">  a\\\n>  b\n>  -\n", "> a\\\n> b\n> -\n", True),
        (">  a  \n>  b\n>  =\n", "> a  \n> b\n> =\n", True),
        ("> a\\\n>  b\\\n>  c\n> -\n", "> a\\\n> b\\\n> c\n> -\n", True),
        ("> a  \n>  b  \n>  c\n> =\n", "> a  \n> b  \n> c\n> =\n", True),
    ],
)
def test_md027_setext_hard_break_fix_idempotent(
    source_contents: str, expected_contents: str, expect_first_fix: bool
) -> None:
    """
    Verify hard breaks in quoted Setext headings are preserved and fixing is idempotent.
    """
    scanner = MarkdownScanner()
    temp_source_path = write_temporary_configuration(
        source_contents, file_name_suffix=".md"
    )
    try:
        first_fix = scanner.invoke_main(
            arguments=["-d", "md041,md023", "fix", temp_source_path]
        )
        if expect_first_fix:
            first_fix.assert_results(f"Fixed: {temp_source_path}", "", 3)
        else:
            first_fix.assert_results("", "", 0)
        assert_file_is_as_expected(temp_source_path, expected_contents)

        second_fix = scanner.invoke_main(
            arguments=["-d", "md041,md023", "fix", temp_source_path]
        )
        second_fix.assert_results("", "", 0)
        assert_file_is_as_expected(temp_source_path, expected_contents)

        post_scan = scanner.invoke_main(
            arguments=["-d", "md041,md023", "scan", temp_source_path]
        )
        post_scan.assert_results("", "", 0)
    finally:
        if os.path.exists(temp_source_path):
            os.remove(temp_source_path)


@pytest.mark.rules
@pytest.mark.parametrize(
    "source_contents,expected_diagnostics,expected_contents,disabled_rules",
    [
        pytest.param(
            "> a\\\n>  b\n>  c\n> -\n",
            [(2, 3), (3, 3)],
            "> a\\\n> b\n> c\n> -\n",
            "md041,md023",
            id="multi_indented_backslash_hard_break",
        ),
        pytest.param(
            "> a  \n>  b\n>  c\n> -\n",
            [(2, 3), (3, 3)],
            "> a  \n> b\n> c\n> -\n",
            "md041,md023",
            id="multi_indented_two_space_hard_break",
        ),
        pytest.param(
            "> a\\\n<!-- pyml disable-next-line no-multiple-space-blockquote-->\n>  b\n>  c\n> -\n",
            [(4, 3)],
            "> a\\\n<!-- pyml disable-next-line no-multiple-space-blockquote-->\n>  b\n> c\n> -\n",
            "md041,md023",
            id="multi_indented_pragma_second_line",
        ),
        pytest.param(
            "> *a\\\n>  b\n>  c*\n> -\n",
            [(2, 3), (3, 3)],
            "> *a\\\n> b\n> c*\n> -\n",
            "md041,md023",
            id="multi_indented_emphasis_hard_break",
        ),
        pytest.param(
            "> a\n>  b\n>  c\n> -\n",
            [(2, 3), (3, 3)],
            "> a\n> b\n> c\n> -\n",
            "md041,md023",
            id="multi_indented_soft_wrap",
        ),
        pytest.param(
            "> `a`\\\n> b\n> -\n",
            [],
            "> `a`\\\n> b\n> -\n",
            "md041,md023",
            id="codespan_backslash_clean",
        ),
        pytest.param(
            "> `a`\\\n>  b\n> -\n",
            [(2, 3)],
            "> `a`\\\n> b\n> -\n",
            "md041,md023",
            id="codespan_backslash_indented",
        ),
        pytest.param(
            "> `a`  \n>  b\n> -\n",
            [(2, 3)],
            "> `a`  \n> b\n> -\n",
            "md041,md023",
            id="codespan_two_space_indented",
        ),
        pytest.param(
            "> <https://example.com>\\\n> b\n> -\n",
            [],
            "> <https://example.com>\\\n> b\n> -\n",
            "md041,md023",
            id="uri_autolink_backslash_clean",
        ),
        pytest.param(
            "> <https://example.com>\\\n>  b\n> -\n",
            [(2, 3)],
            "> <https://example.com>\\\n> b\n> -\n",
            "md041,md023",
            id="uri_autolink_backslash_indented",
        ),
        pytest.param(
            "> <a@b.com>  \n>  b\n> -\n",
            [(2, 3)],
            "> <a@b.com>  \n> b\n> -\n",
            "md041,md023",
            id="email_autolink_two_space_indented",
        ),
        pytest.param(
            "> <br>\\\n>  b\n> -\n",
            [(2, 3)],
            "> <br>\\\n> b\n> -\n",
            "md041,md023,md033",
            id="void_html_backslash_indented",
        ),
        pytest.param(
            "> `a`\\\n>  b\\\n>  c\n> -\n",
            [(2, 3), (3, 3)],
            "> `a`\\\n> b\\\n> c\n> -\n",
            "md041,md023",
            id="codespan_multiple_hard_breaks",
        ),
        pytest.param(
            "> `a`\\\n>  *b*\n> -\n",
            [(2, 3)],
            "> `a`\\\n> *b*\n> -\n",
            "md041,md023",
            id="codespan_backslash_then_emphasis",
        ),
        pytest.param(
            "> `a`\\\n<!-- pyml disable-next-line no-multiple-space-blockquote-->\n>  b\n> -\n",
            [],
            "> `a`\\\n<!-- pyml disable-next-line no-multiple-space-blockquote-->\n>  b\n> -\n",
            "md041,md023",
            id="codespan_backslash_pragma_suppressed",
        ),
        pytest.param(
            ' > [a](/url\n> "t")\\\n >  c\n> -\n',
            [(3, 4)],
            ' > [a](/url\n> "t")\\\n > c\n> -\n',
            "md041,md023",
            id="multiline_link_hard_break_misaligned",
        ),
        pytest.param(
            ' > [a](/url\n> "t")\n >  c\n> -\n',
            [(3, 4)],
            ' > [a](/url\n> "t")\n > c\n> -\n',
            "md041,md023",
            id="multiline_link_soft_break_misaligned",
        ),
        pytest.param(
            " > ![a\n> b](img.png)\\\n >  c\n> -\n",
            [(3, 4)],
            " > ![a\n> b](img.png)\\\n > c\n> -\n",
            "md041,md023",
            id="multiline_image_hard_break_misaligned",
        ),
        pytest.param(
            ' > <span\n> id="x">a</span>\\\n >  b\n> -\n',
            [(3, 4)],
            ' > <span\n> id="x">a</span>\\\n > b\n> -\n',
            "md041,md023,md033",
            id="multiline_raw_html_hard_break_misaligned",
        ),
        pytest.param(
            " > `a\n> b`\\\n >  c\n> -\n",
            [(3, 4)],
            " > `a\n> b`\\\n > c\n> -\n",
            "md041,md023",
            id="multiline_codespan_hard_break_misaligned",
        ),
        pytest.param(
            ' > [a](/url\n<!-- pyml disable-next-line md041 -->\n> "t")\\\n >  c\n> -\n',
            [(4, 4)],
            ' > [a](/url\n<!-- pyml disable-next-line md041 -->\n> "t")\\\n > c\n> -\n',
            "md041,md023",
            id="multiline_link_pragma_hard_break_misaligned",
        ),
    ],
)
def test_md027_setext_hard_break_review_cases(
    source_contents: str,
    expected_diagnostics: List[Tuple[int, int]],
    expected_contents: str,
    disabled_rules: str,
) -> None:
    """
    Verify scan columns, single-pass fix, pragma preservation, and idempotence
    for multi-line, empty end_whitespace, and multi-line inline Setext cases.
    """
    scanner = MarkdownScanner()
    temp_source_path = write_temporary_configuration(
        source_contents, file_name_suffix=".md"
    )
    try:
        expected_scan_output = "".join(
            f"{temp_source_path}:{line}:{col}: MD027: Multiple spaces after blockquote symbol (no-multiple-space-blockquote)\n"
            for line, col in expected_diagnostics
        )
        scan_result = scanner.invoke_main(
            arguments=["-d", disabled_rules, "scan", temp_source_path]
        )
        scan_result.assert_results(
            expected_scan_output, "", 1 if expected_diagnostics else 0
        )

        first_fix = scanner.invoke_main(
            arguments=["-d", disabled_rules, "fix", temp_source_path]
        )
        if expected_diagnostics:
            first_fix.assert_results(f"Fixed: {temp_source_path}", "", 3)
        else:
            first_fix.assert_results("", "", 0)
        assert_file_is_as_expected(temp_source_path, expected_contents)

        second_fix = scanner.invoke_main(
            arguments=["-d", disabled_rules, "fix", temp_source_path]
        )
        second_fix.assert_results("", "", 0)
        assert_file_is_as_expected(temp_source_path, expected_contents)

        post_scan = scanner.invoke_main(
            arguments=["-d", disabled_rules, "scan", temp_source_path]
        )
        post_scan.assert_results("", "", 0)
    finally:
        if os.path.exists(temp_source_path):
            os.remove(temp_source_path)
