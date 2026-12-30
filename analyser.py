"""Arabic text analyser.

Reads Arabic text, splits it into words, counts how often each word appears,
removes common stop words, and prints the top N words.

Data structures used:
  * dict - maps each word to its count. One dict lookup per word, so counting
    a whole file costs O(number of words) on average.
  * heap - heapq.nsmallest keeps the top N words without sorting the whole
    vocabulary. That is O(V log N) instead of O(V log V), where V is the
    number of different words in the text.

Run it with:
    python3 analyser.py samples/sample.txt
    python3 analyser.py samples/sample.txt --top 5
"""

import argparse
import heapq
import re
import sys
import unicodedata

# Arabic letters run from U+0621 to U+064A. Anything outside that range
# (spaces, punctuation, Latin letters, digits) is treated as a word separator.
ARABIC_LETTERS = re.compile(r"[\u0621-\u064A]+")

# Diacritics (harakat) and the tatweel stretch mark are not part of the word:
# "كِتَاب" and "كتاب" are the same word.
DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")

# The letter alef can be written four ways. We fold them all to plain alef
# (U+0627) so that "أحمد", "إحمد" and "احمد" count as one word.
ALEF_FORMS = {"\u0623": "\u0627", "\u0625": "\u0627", "\u0622": "\u0627"}


def normalise(text):
    """Clean one word or a whole text: drop diacritics, fold alef forms."""
    # NFKC also turns presentation forms and full-width characters into the
    # ordinary Arabic letters, which saves us from handling them by hand.
    text = unicodedata.normalize("NFKC", text)
    text = DIACRITICS.sub("", text)
    for form, plain in ALEF_FORMS.items():
        text = text.replace(form, plain)
    return text


def tokenise(text):
    """Split a text into a list of Arabic words, in the order they appear."""
    return ARABIC_LETTERS.findall(normalise(text))


def load_stop_words(path):
    """Read a stop-word file: one word per line, blank lines and # comments skipped."""
    words = set()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            words.add(normalise(line))
    return words


def count_words(words, stop_words=None, min_length=1):
    """Count how often each word appears.

    Returns a dict of word -> count. Words in stop_words and words shorter
    than min_length are skipped.
    """
    counts = {}
    for word in words:
        if len(word) < min_length:
            continue
        if stop_words and word in stop_words:
            continue
        # dict.get returns 0 when the word is new, so one line handles both cases.
        counts[word] = counts.get(word, 0) + 1
    return counts


def top_words(counts, number):
    """Return the `number` most frequent words as a list of (word, count).

    heapq.nsmallest builds a small max-heap of size `number` and keeps only the
    best items, so we never sort the full vocabulary. The key sorts by count
    high-to-low, and by the word itself when two counts are equal, so the
    output is the same on every run.
    """
    best = heapq.nsmallest(number, counts.items(), key=lambda item: (-item[1], item[0]))
    return [(word, count) for word, count in best]


def analyse(text, stop_words, number, min_length=1):
    """Run the whole pipeline on a text and return a small result dict."""
    words = tokenise(text)
    counts = count_words(words, stop_words, min_length)
    kept = sum(counts.values())
    return {
        "tokens": len(words),
        "kept": kept,
        "unique": len(counts),
        "top": top_words(counts, number),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count the most frequent words in Arabic text.")
    parser.add_argument("file", nargs="?", help="text file to read (default: standard input)")
    parser.add_argument("--top", type=int, default=10, help="how many words to show (default: 10)")
    parser.add_argument("--stop-words", default="stopwords_ar.txt", help="stop-word file to use")
    parser.add_argument("--min-length", type=int, default=1, help="ignore words shorter than this")
    parser.add_argument("--keep-stop-words", action="store_true", help="do not remove stop words")
    args = parser.parse_args(argv)

    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read()
        source = args.file
    else:
        text = sys.stdin.read()
        source = "standard input"

    stop_words = set() if args.keep_stop_words else load_stop_words(args.stop_words)
    result = analyse(text, stop_words, args.top, args.min_length)

    print("Arabic text analyser")
    print("source: %s" % source)
    print("words: %d   kept: %d   different words: %d   stop words removed: %d"
          % (result["tokens"], result["kept"], result["unique"], result["tokens"] - result["kept"]))
    print("")
    print("Top %d words:" % args.top)
    for place, (word, count) in enumerate(result["top"], start=1):
        print("%2d. %-15s %d" % (place, word, count))

    if not result["top"]:
        print("(no words found)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
