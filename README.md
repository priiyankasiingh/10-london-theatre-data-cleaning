# London Theatre Data Cleaning

Clean messy **West End theatre event data** — parse prices, standardize dates, remove duplicates, handle missing values.

> Note: The original article incorrectly linked an Android app project. This repo implements the intended **data cleaning** portfolio project using London theatre booking data.

## Overview

| Item | Details |
|------|---------|
| **Skills** | Data cleaning, parsing, deduplication, EDA |
| **Dataset** | ~600 theatre events (London West End) |
| **Issues** | Mixed price formats, date formats, duplicates, nulls |

## Cleaning Steps

1. Remove duplicate events
2. Parse `£45.00`, `45 GBP`, `45` → numeric price
3. Standardize dates (`DD/MM/YYYY`, `YYYY-MM-DD`, etc.)
4. Normalize venue names
5. Handle missing ratings/reviews

## Run

```bash
pip install -r requirements.txt
python src/analysis.py
```

## Reference

- Inspired by London Theatre Direct API data structure
- Article: Mohammed Azarudeen Mohammed Bilal (Part 3 — Theatre Data Cleaning)
