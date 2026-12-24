# Five-session learning plan
| Day | Focus | Deliverable |
|---|---|---|
| 1 | Source workbook, source versus invoice grain, missing values and duplicates | Data quality audit and research questions |
| 2 | Normalize to SQLite, schema, keys, SELECT, WHERE, GROUP BY | Query sample transaction lines; explain every classification |
| 3 | SQL aggregates, CTE, CASE, COUNT DISTINCT, Pandas reconciliation | Monthly, market, stock and customer tables |
| 4 | Charts, business interpretation and limitations | Eight charts; write evidence-backed recommendations |
| 5 | Testing, reproducibility, interviews, portfolio | Test output, README, original attribution and a concise report |

## Independent exercises
1. Write a SQL query for gross purchase value without copying the provided query.
2. Compare COUNT(*) to COUNT(DISTINCT invoice_no) and explain why values differ.
3. Rebuild one SQL report in Pandas, compare exact integer units and investigate discrepancies.
4. Calculate gross purchase value excluding exact duplicates; explain why deduplication is a sensitivity check, not proven correct.
5. Compare UK and non-UK markets by invoice count and gross purchase value.
6. Exclude the partial final month and identify the peak full month.
7. Choose a non-merchandise stock code and explain the importance of a domain-specific product catalog.
8. Explain the difference between value ratio and true invoice return probability and why a causal claim is inappropriate.

## Portfolio definition of done
- [ ] Rebuild SQLite and CSV from the original archive.
- [ ] Explain each business definition and denominator.
- [ ] Reproduce SQL/Pandas outputs and all checks.
- [ ] Demonstrate a CTE and GROUP BY query independently.
- [ ] Document unknown customers, excluded values, duplicate uncertainty and temporal scope.
- [ ] Credit the original source and avoid customer reidentification.
