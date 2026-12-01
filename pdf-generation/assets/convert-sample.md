---
title: "PDF conversion trial"
author: "Synthetic example"
lang: en-GB
---

# Source fidelity

This is synthetic test content, not observed business data. The same source can
exercise a Markdown PDF engine and an office-export route without changing the
intended values. The phrase **café costs €12** checks representative Unicode text.

## Values and missingness

| Record | Amount (EUR) | Meaning |
|:--|--:|:--|
| A | 120 | Observed value |
| B | 0 | Observed zero |
| C | -10 | Observed adjustment |
| D | Unknown | Missing value |

Known subtotal: **€110**. Overall total: **unknown**, because record D is missing.
Do not treat the missing value as zero.

## Code as content

The listing is content for printing. Exporting this document does not require
executing it.

```python
known_values = [120, 0, -10]
known_subtotal = sum(known_values)
overall_total = None  # one source value is unknown
```

## Links and page review

[Pandoc documentation](https://pandoc.org/MANUAL.html) is a real descriptive link.
Check the link destination in the saved PDF, the table headings and all four rows,
the accented word, the euro glyph, the minus sign and the distinction between the
known subtotal and unknown total. Inspect the final page images as well as text
extraction. This fixture does not test charts, OCR, tagging or PDF/A compliance.
