# Arabic text analyser (Python)

A small command line tool that reads Arabic text, splits it into words, counts how often each word appears, removes common stop words, and prints the most frequent words.

I wrote it to practise the two data structures that come up most in text processing: a **dict** for counting and a **heap** for keeping the top N.

## What it does

1. **Normalises** the text: removes Arabic diacritics (harakat) and the tatweel stretch mark, and folds the three alef forms (أ إ آ) into a plain alef. So `كِتَاب` and `كتاب` are counted as the same word.
2. **Tokenises** by splitting on anything that is not an Arabic letter, so spaces, punctuation and Latin words are dropped.
3. **Counts** every word in a dict, skipping stop words read from `stopwords_ar.txt`.
4. **Prints** the top N words using a heap.

## How to run

Needs Python 3.8 or newer. Nothing to install: standard library only.

```bash
python3 analyser.py samples/sample.txt
python3 analyser.py samples/sample.txt --top 5
python3 analyser.py samples/sample.txt --keep-stop-words
cat samples/sample.txt | python3 analyser.py --top 3
```

| Option | What it does |
| --- | --- |
| `file` | text file to read (if omitted, reads standard input) |
| `--top N` | how many words to print (default 10) |
| `--stop-words PATH` | stop-word file to use (default `stopwords_ar.txt`) |
| `--min-length N` | ignore words shorter than N letters |
| `--keep-stop-words` | do not remove stop words |

## Data structures and why

**dict (word -> count).** One lookup and one update per word, O(1) on average, so counting a whole file costs O(number of words). The cost grows with how much text there is, not with how many *different* words there are.

**heap.** `heapq.nsmallest(n, counts.items(), key=...)` keeps a small max-heap of size N and throws away everything that cannot be in the answer. That is O(V log N) where V is the number of different words. Sorting the whole vocabulary would be O(V log V), and it would also sort the hundreds of words that never appear in the output.

I could have used `collections.Counter.most_common()`, which does the counting and the top-N in one line. I did not, because the point of the exercise is that I can write the counting and the selection myself.

## Real output

This is the actual run on `samples/sample.txt` (a short text about a student's day):

```
$ python3 analyser.py samples/sample.txt --top 10
Arabic text analyser
source: samples/sample.txt
words: 101   kept: 76   different words: 42   stop words removed: 25

Top 10 words:
 1. الطالب          8
 2. الحاسب          4
 3. الكتاب          4
 4. المكتبة         4
 5. الجامعة         3
 6. الواجب          3
 7. والطالب         3
 8. يكتب            3
 9. الامتحان        2
10. البيت           2
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

12 tests, covering: diacritics removed, alef forms folded, tatweel removed, tokenising on punctuation, Latin words ignored, counting repeated words, stop words skipped, short words skipped, top-N order and ties, and the whole pipeline on a short text.

## Limitations

- **Prefixes are not stripped.** `والطالب` and `الطالب` are counted as two different words, even though the leading و just means "and". A full analyser would strip the prefixes و, ال, ب, ل, ك. I left that out so the tokeniser stays readable.
- Only Arabic letters are counted as words, so Latin words in a mixed text are dropped.
- The stop-word list is 73 hand-picked words, not a corpus-based list.
- Ties in the top N are broken alphabetically so the output is the same on every run.

## Files

```
analyser.py          the tool
stopwords_ar.txt     stop-word list (one word per line, # for comments)
samples/sample.txt   the sample text used above
tests/test_analyser.py
```
