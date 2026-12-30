"""
tasks.py - the work our agents do: eight small Python functions.

visible  examples the agents may see and run
hidden   what we grade with. Agents never see these. Every hidden case follows from the spec.
"""


def task(name, spec, visible, hidden):
    return {"name": name, "spec": spec, "visible": visible, "hidden": hidden}


TASKS = [
    task("parse_duration", "parse_duration(s) turns a string like '1h30m' into seconds (int). Units are h, m, s, each at most "
         "once, in that order. Every number needs a unit. Anything else, including '', raises ValueError.",
         [["parse_duration('1h30m')", "5400"], ["parse_duration('45s')", "45"]],
         [["parse_duration('1h2m3s')", "3723"], ["parse_duration('0s')", "0"], ["parse_duration('')", "raises ValueError"],
          ["parse_duration('90')", "raises ValueError"], ["parse_duration('5m1h')", "raises ValueError"]]),
    task("merge_intervals", "merge_intervals(items) gets a list of [start, end] lists in any order and returns the merged "
         "intervals sorted by start. Intervals that touch, like [1,2] and [2,3], are merged. The input list is not changed.",
         [["merge_intervals([[1,3],[2,6],[8,10]])", "[[1,6],[8,10]]"], ["merge_intervals([])", "[]"]],
         [["merge_intervals([[5,6],[1,2],[2,3]])", "[[1,3],[5,6]]"], ["merge_intervals([[1,10],[2,3]])", "[[1,10]]"],
          ["(lambda a: (merge_intervals(a), a)[1])([[3,4],[1,3]])", "[[3,4],[1,3]]"]]),
    task("top_words", "top_words(text, n) returns the n most common words as (word, count) tuples, most common first. Words are "
         "lower-cased runs of letters; everything else separates words. Ties are sorted alphabetically.",
         [["top_words('a b a', 1)", "[('a', 2)]"], ["top_words('', 3)", "[]"]],
         [["top_words('B a. A, b! c', 2)", "[('a', 2), ('b', 2)]"], ["top_words('zoo ant zoo-ant bee', 3)", "[('ant', 2), ('zoo', 2), ('bee', 1)]"],
          ["top_words('x1y x', 5)", "[('x', 2), ('y', 1)]"]]),
    task("format_money", "format_money(cents) turns an int number of cents into dollars with thousands separators and two "
         "decimals: 123456 gives '$1,234.56'. A negative amount has the minus sign before the dollar sign.",
         [["format_money(123456)", "'$1,234.56'"], ["format_money(5)", "'$0.05'"]],
         [["format_money(0)", "'$0.00'"], ["format_money(-5)", "'-$0.05'"], ["format_money(-123456789)", "'-$1,234,567.89'"],
          ["format_money(100)", "'$1.00'"]]),
    task("balanced", "balanced(s) returns True when the brackets ()[]{} in s are correctly nested and closed. Other characters "
         "are ignored. Brackets inside double quotes are also ignored.",
         [["balanced('(a[b]{c})')", "True"], ["balanced('(]')", "False"]],
         [["balanced('')", "True"], ["balanced('((')", "False"], ["balanced(')(')", "False"],
          ["balanced('(\")\")')", "True"], ["balanced('f(\"[\")]')", "False"]]),
    task("split_csv", "split_csv(line) splits one CSV line on commas and returns a list of strings. A field in double quotes may "
         "contain commas, and \"\" inside it means one quote character. The outer quotes are removed. Spaces are kept.",
         [["split_csv('a,b,c')", "['a','b','c']"], ["split_csv('\"a,b\",c')", "['a,b','c']"]],
         [["split_csv('a,,c')", "['a','','c']"], ["split_csv('\"say \"\"hi\"\"\",x')", "['say \"hi\"','x']"],
          ["split_csv(' a , b')", "[' a ',' b']"], ["split_csv('')", "['']"]]),
    task("rotate", "rotate(items, k) returns a new list rotated k places to the right. k may be negative (rotate left) or larger "
         "than the list. The input list is not changed.",
         [["rotate([1,2,3,4], 1)", "[4,1,2,3]"], ["rotate([1,2,3], 0)", "[1,2,3]"]],
         [["rotate([], 3)", "[]"], ["rotate([1,2,3], 5)", "[2,3,1]"], ["rotate([1,2,3,4], -1)", "[2,3,4,1]"],
          ["(lambda a: (rotate(a, 1), a)[1])([1,2])", "[1,2]"]]),
    task("version_key", "newest(versions) gets a list of version strings like '1.10.0' and returns the newest one. Compare the parts "
         "as numbers. Missing parts count as 0. A version ending in '-beta' is older than the same version without it. "
         "An empty list returns None.",
         [["newest(['1.2.0', '1.10.0'])", "'1.10.0'"], ["newest(['1.0', '0.9'])", "'1.0'"]],
         [["newest([])", "None"], ["newest(['2.0-beta', '2.0'])", "'2.0'"], ["newest(['2.0-beta', '1.9'])", "'2.0-beta'"],
          ["newest(['1.2', '1.2.1'])", "'1.2.1'"]]),
]
