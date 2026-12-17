#!/usr/bin/env python3
"""
Tests for the fenced code block handling of the RTL/LTR Markdown linter.

Markdown inside ``` ... ``` fences is code, not content: the linter must
never report issues for those lines, while keeping its normal checks for
the Markdown that surrounds the block.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import rtl_ltr_linter as L

CFG = {
    'ltr_keywords': ['HTML'],
    'ltr_symbols': ['C#'],
    'pure_ltr_pattern': r"^[\u0000-\u007F]+$",
    'rtl_chars_pattern': r"[\u0590-\u08FF]",
    'severity': {
        'bidi_mismatch': 'error',
        'keyword': 'warning',
        'symbol': 'warning',
        'pure_ltr': 'notice',
        'author_meta': 'notice',
    },
    'ignore_meta': ['PDF', 'EPUB', 'HTML'],
    'min_ltr_length': 3,
    'rlm_entities': ['&rlm;'],
    'lrm_entities': ['&lrm;'],
}

# A list item that the linter flags: RTL author followed by LTR metadata.
FLAGGED_ITEM = "* [Book](https://example.com) - \u0645\u0624\u0644\u0641 (PDF)"


def lint(tmp_path, body, name='content-ar.md'):
    path = tmp_path / name
    path.write_text(body, encoding='utf-8')
    return L.lint_file(str(path), CFG)


def test_fenced_content_is_not_linted(tmp_path):
    issues = lint(tmp_path, "```\n" + FLAGGED_ITEM + "\n```\n")
    assert issues == []


def test_fence_with_language_tag_is_not_linted(tmp_path):
    issues = lint(tmp_path, "```markdown\n" + FLAGGED_ITEM + "\n```\n")
    assert issues == []


def test_markdown_after_closing_fence_is_linted_again(tmp_path):
    issues = lint(tmp_path, "```\n" + FLAGGED_ITEM + "\n```\n" + FLAGGED_ITEM + "\n")
    assert any('author' in issue for issue in issues)


def test_longer_fence_keeps_inner_shorter_fence_as_content(tmp_path):
    # A ```` fence may contain ``` lines without closing early.
    body = "````\n```\n" + FLAGGED_ITEM + "\n```\n````\n"
    issues = lint(tmp_path, body)
    assert issues == []


def test_unclosed_fence_skips_to_end_of_file(tmp_path):
    issues = lint(tmp_path, "```\n" + FLAGGED_ITEM + "\n")
    assert issues == []


def test_same_item_outside_fence_is_still_flagged(tmp_path):
    # Guard against a degenerate fix that disables the linter entirely.
    issues = lint(tmp_path, FLAGGED_ITEM + "\n")
    assert issues != []
