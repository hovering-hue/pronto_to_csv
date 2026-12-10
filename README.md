# pronto_to_csv.py

Converts a PRONTO export invoice file (pipe-delimited, H/D/S segments) into a CSV file.

## Input File Structure

The input file is `pronto` (or `pronto.txt` if renamed). Every line is split on `|` and fields are read by position (0-based):

| Segment | Meaning |
|---------|---------|
| `H` | Invoice header (invoice number, invoice date) |
| `D` | Invoice line (one product / freight line each) |
| `S` | Summary (totals, used to cross-check the output) |

Key field positions on `D` lines:

| Pos | Field | Pos | Field |
|-----|-------|-----|-------|
| 4 | line number | 16 | line gross |
| 6 | description | 17 | RRP |
| 7 | detail | 18 | line net |
| 10 | qty | 20 | discount % |
| 13 | unit price | 21 | discount amount |
| 30 | country | 23 | notes |
| 33 | item code | 31 | barcode (kept only if 12+ digits; freight lines put a code here and it is blanked out) |
| 34 | unit of measure | | |

## Output

Produces `pronto.csv` with one record per invoice line. Columns:

`invoice_no, invoice_date, line_no, description, detail, qty, unit_price, line_gross, line_rrp, line_net, discount_pct, discount_amt, notes, country, barcode, item_code, uom`

The invoice number and date are taken from the corresponding `H` line and attached to every detail line.

## Usage

Run it from the directory containing `pronto` / `pronto.txt`:

```bash
python pronto_to_csv.py
```

It prints a verification summary:
- number of lines written
- net total declared in the `S` segment
- net total computed by summing `line_net` over the `D` lines
- `totals match!` if the two agree, otherwise `WARNING: totals do NOT match`

## Dependencies

Python standard library only (`csv`, `os`) — no third-party packages.
