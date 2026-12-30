"""expense.py - the bigger job for steps 5 and 6: a program of four functions that must fit together."""

SPECS = {
    "parse_line": "parse_line(line) parses '2026-01-05; food; 12.50' into {'category': 'food', 'cents': 1250}. Fields are separated by ';' "
                  "with optional spaces. A blank line or a line starting with '#' returns None.",
    "total_by_category": "total_by_category(rows) gets a list of dicts {'category': str, 'cents': int} that may also contain None. It skips None "
                         "and returns a dict: category -> total cents.",
    "format_report": "format_report(totals) gets a dict category -> cents and returns a string: one line per category like 'food: 12.50', "
                     "biggest amount first, ties alphabetical. The last line is 'TOTAL: ' and the sum in the same format.",
    "build_report": "build_report(text) splits text into lines, calls parse_line on each, passes the list to total_by_category and returns "
                    "format_report of the result. The three functions already exist in the same file: call them, do not rewrite them.",
}
JOB = "Build a small expense report program with exactly these four Python functions:\n" + "\n".join(f"- {s}" for s in SPECS.values())

TESTS = {
    "parse_line": [["parse_line('2026-01-05; food; 12.50')", "{'category': 'food', 'cents': 1250}"], ["parse_line('')", "None"],
                   ["parse_line('# note')", "None"], ["parse_line('2026-01-05;gas;0.29')", "{'category': 'gas', 'cents': 29}"]],
    "total_by_category": [["total_by_category([{'category':'a','cents':1},None,{'category':'a','cents':2}])", "{'a': 3}"],
                          ["total_by_category([])", "{}"]],
    "format_report": [["format_report({'gas': 500, 'food': 1250})", "'food: 12.50\\ngas: 5.00\\nTOTAL: 17.50'"],
                      ["format_report({'b': 5, 'a': 5})", "'a: 0.05\\nb: 0.05\\nTOTAL: 0.10'"]],
}
WHOLE = [["build_report('2026-01-05; food; 12.50\\n# note\\n\\n2026-01-06; gas; 5.00\\n2026-01-07; food; 1.00').strip()",
          "'food: 13.50\\ngas: 5.00\\nTOTAL: 18.50'"]]
