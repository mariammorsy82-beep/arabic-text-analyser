"""Tests for analyser.py.

Run them from the project folder with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

# Make the project folder importable when the tests run from anywhere.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import analyser


class NormaliseTests(unittest.TestCase):
    def test_diacritics_are_removed(self):
        # "كِتَاب" with harakat becomes "كتاب" without them.
        self.assertEqual(analyser.normalise("\u0643\u0650\u062a\u064e\u0627\u0628"),
                         "\u0643\u062a\u0627\u0628")

    def test_alef_forms_are_folded(self):
        # أ إ آ all become plain alef.
        for form in ("\u0623", "\u0625", "\u0622"):
            self.assertEqual(analyser.normalise(form + "\u062d\u0645\u062f"),
                             "\u0627\u062d\u0645\u062f")

    def test_tatweel_is_removed(self):
        # Tatweel (U+0640) is only a stretch mark, not a letter.
        self.assertEqual(analyser.normalise("\u0643\u0640\u062a\u0627\u0628"),
                         "\u0643\u062a\u0627\u0628")


class TokeniseTests(unittest.TestCase):
    def test_words_are_split_on_punctuation_and_spaces(self):
        text = "\u0627\u0644\u0637\u0627\u0644\u0628 \u064a\u0642\u0631\u0623\u060c \u0648\u064a\u0643\u062a\u0628."
        # Note: the hamza on the second word is folded to a plain alef,
        # because normalise() runs before the split.
        self.assertEqual(analyser.tokenise(text),
                         ["\u0627\u0644\u0637\u0627\u0644\u0628", "\u064a\u0642\u0631\u0627", "\u0648\u064a\u0643\u062a\u0628"])

    def test_latin_words_are_ignored(self):
        text = "Python \u0644\u063a\u0629 \u0628\u0631\u0645\u062c\u0629"
        self.assertEqual(analyser.tokenise(text), ["\u0644\u063a\u0629", "\u0628\u0631\u0645\u062c\u0629"])


class CountTests(unittest.TestCase):
    def test_counts_repeated_words(self):
        words = ["\u0643\u062a\u0627\u0628", "\u062f\u0641\u062a\u0631", "\u0643\u062a\u0627\u0628"]
        self.assertEqual(analyser.count_words(words),
                         {"\u0643\u062a\u0627\u0628": 2, "\u062f\u0641\u062a\u0631": 1})

    def test_stop_words_are_skipped(self):
        words = ["\u0641\u064a", "\u0643\u062a\u0627\u0628", "\u0641\u064a"]
        counts = analyser.count_words(words, stop_words={"\u0641\u064a"})
        self.assertEqual(counts, {"\u0643\u062a\u0627\u0628": 1})

    def test_short_words_are_skipped(self):
        words = ["\u0648", "\u0643\u062a\u0627\u0628"]
        self.assertEqual(analyser.count_words(words, min_length=2), {"\u0643\u062a\u0627\u0628": 1})


class TopWordsTests(unittest.TestCase):
    def test_returns_the_most_frequent_first(self):
        counts = {"\u0627": 1, "\u0628": 5, "\u062c": 3}
        self.assertEqual(analyser.top_words(counts, 2), [("\u0628", 5), ("\u062c", 3)])

    def test_asks_for_more_words_than_exist(self):
        counts = {"\u0627": 2}
        self.assertEqual(analyser.top_words(counts, 10), [("\u0627", 2)])

    def test_equal_counts_are_ordered_by_word(self):
        # Same count for both words: the alphabet decides, so output is stable.
        counts = {"\u0628": 2, "\u0627": 2}
        self.assertEqual(analyser.top_words(counts, 2), [("\u0627", 2), ("\u0628", 2)])


class AnalyseTests(unittest.TestCase):
    def test_whole_pipeline_on_a_short_text(self):
        # "a book in the house, a new book": 5 words, one of them a stop word.
        text = "\u0643\u062a\u0627\u0628 \u0641\u064a \u0627\u0644\u0628\u064a\u062a \u0643\u062a\u0627\u0628 \u062c\u062f\u064a\u062f"
        result = analyser.analyse(text, stop_words={"\u0641\u064a"}, number=1)
        self.assertEqual(result["tokens"], 5)
        self.assertEqual(result["unique"], 3)
        self.assertEqual(result["top"], [("\u0643\u062a\u0627\u0628", 2)])


if __name__ == "__main__":
    unittest.main()
