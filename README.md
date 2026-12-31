# Target Costing Workbench

[![tests](https://github.com/iramadhanil/target-costing-workbench/actions/workflows/tests.yml/badge.svg)](https://github.com/iramadhanil/target-costing-workbench/actions/workflows/tests.yml)

What should a part cost, how far is that from what we pay, and where do we start? A small target-costing model for a 26-part electric coolant pump, written in Python and mirrored in an Excel workbook with live formulas.

**The data is synthetic.** Part names, suppliers, weights and prices are invented by [`generate_bom.py`](generate_bom.py) with a fixed seed, because real part-level cost data is confidential. The method is the point, not the numbers.

## Result for the sample product

| Per unit | JPY |
|---|---|
| Current cost | 5,727 |
| Target cost (8% below current) | 5,269 |
| Should-cost from the model | 5,085 |

Reaching the should-cost would cover 140% of the reduction the target asks for. At 120,000 units a year the gap is worth ¥77.0M. The largest single item is the stator core, at ¥178 a unit.

## How it works

1. **Estimate each part.**
   - *Drawing parts* (castings, mouldings, windings, stampings): material by weight, plus process cost, overhead and supplier margin.
   - *Catalogue parts* (chips, passives, connectors): distributor market price plus handling. Weight says nothing about the price of silicon.
2. **Set the target** as a percentage below today's cost.
3. **Measure the gap** by part and commodity.
4. **Rank the gaps** and suggest a first step for each: a new quote based on the should-cost, a market quote, a design workshop (VA/VE) or bundled volume.

## Two versions that check each other

The same calculation exists as Python code and as Excel formulas. Both start from the rates in `should_cost.py`, so an engineer can change a material rate in the workbook and see the target move, and a mistake in one version shows up against the other. The tests recalculate the workbook in LibreOffice and compare it with Python: every part's gap agrees within ¥0.10, and the unit totals agree to the yen. The yearly value differs by about ¥24,000 in ¥77M because Python rounds each part first.

## Files

| File | Purpose |
|---|---|
| `should_cost.py` | The model. Writes everything in `results/` |
| `build_tracker.py` | Builds the Excel workbook with formulas, not pasted values |
| `target_cost_tracker.xlsx` | The workbook. Blue cells are inputs |
| `generate_bom.py`, `data/bom.csv` | The synthetic parts list and its generator |
| `results/` | Should-cost by part, gap by commodity, ranked gaps, summary |

## Run it

Needs Python 3.10+. The model uses the standard library only; the workbook needs `openpyxl`.

```bash
pip install -r requirements.txt
python generate_bom.py
python should_cost.py
python build_tracker.py
pytest          # the Excel comparison is skipped if LibreOffice is not installed
```

## Limits

- Process cost is a rate per gram plus a fixed amount per commodity. A real model would use machine rates and cycle times.
- The rates are rough orders of magnitude, not market quotes.
- The suggested first step comes from simple rules, not from supplier knowledge.

MIT licence. By [Ichwan Ramadhanil](https://www.linkedin.com/in/iramadhanil), Forward Deployed Engineer in manufacturing, Tokyo.
