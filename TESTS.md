# Tests — promptforge

Every test case in this repository, listed so anyone can see exactly what is verified. No test uses personal data: fixtures are synthetic or generated locally.

Run them yourself:

```bash
python3 -m unittest discover -s tests
```

**36 tests total.**

## test_cli.TestDedupeAndTemplate

- `test_dedupe_bad_json_is_friendly_error`
- `test_dedupe_reports_count_on_stderr`
- `test_template_bad_pair_is_usage_error`
- `test_template_missing_variable_is_usage_error`
- `test_template_render`

## test_cli.TestHelpAndVersion

- `test_no_args_prints_help_and_exits_zero`
- `test_subcommand_help_has_examples`
- `test_unknown_command_is_usage_error`

## test_cli.TestTextCommands

- `test_keywords_json`
- `test_sentiment_table`
- `test_summarize_validation`
- `test_table_from_stdin`

## test_cli.TestTokensCommand

- `test_human_output`
- `test_json_output`
- `test_missing_file_is_friendly_error`
- `test_negative_price_is_usage_error`

## test_data_tools.ChatlogTests

- `test_anonymize`
- `test_parse_and_clean`

## test_data_tools.DedupeTests

- `test_csv`
- `test_jsonl`
- `test_records_normalised`

## test_data_tools.TableTests

- `test_markdown_table_escapes_pipes`
- `test_ragged_row_rejected`
- `test_table_from_csv`

## test_templates_tokens.TemplateTests

- `test_missing_variable_raises`
- `test_render_and_variables`
- `test_store_round_trip`

## test_templates_tokens.TokenTests

- `test_chunking_respects_budget`
- `test_empty_is_zero`
- `test_estimate_in_sane_range`

## test_text_tools.KeywordTests

- `test_top_keyword`

## test_text_tools.SentimentTests

- `test_negative_with_negation`
- `test_neutral`
- `test_positive`

## test_text_tools.SummarizeTests

- `test_short_text_returned_whole`
- `test_summary_keeps_core_topic`
