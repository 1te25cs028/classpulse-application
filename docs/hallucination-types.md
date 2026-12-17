# Hallucinations Worth Teaching

Use these for the Hallucination Hunt game. Teams mark each AI snippet as real, fake or buggy, then verify by running it.

1. **Fake libraries:** the AI imports a package that does not exist, and `pip install` fails.
2. **Fake parameters:** for example `csv.reader(f, skip_header=True)` looks plausible but is not a real option.
3. **Outdated APIs:** `df.append()` was removed in pandas 2.0, but older code still suggests it.
4. **Wrong explanations:** ask it to explain a snippet, then run the code and compare.
5. **Wrong output claims:** "this prints 5". Students run it and see 4.
6. **Silently wrong logic:** sorting numbers as strings ("100" before "20"), mean where median is needed, integer division.
7. **Missed edge cases:** blank cells, an empty file, a header row counted as data.
8. **Fake tests:** tests that pass without checking anything, or that copy the implementation.
9. **Ignored instructions:** renames variables or drops a requirement given earlier.
10. **Insecure suggestions:** hardcoded passwords or API keys. This sets up Day 2.

## Game format
Show 8 to 10 snippets, a mix of real, fake and buggy. Generate them with an AI and plant a few fakes before class. Points per correct catch.

## TODO
- [ ] Write the 10 snippets (see `day1/02-hallucination-hunt/` once added)
