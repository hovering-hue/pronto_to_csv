"""Convert the PRONTO invoice file (pipe-delimited, H/D/S segments) to CSV.

The file has three kinds of lines:
    H|...  invoice header  (invoice number, dates)
    D|...  invoice lines   (one product / freight line each)
    S|...  summary         (totals, used to cross-check the output)

Every line is split on "|" and fields are read by position (0-based):

    D line:  4=line no  6=description  7=detail  10=qty  13=unit price
             16=gross   17=RRP         18=net    20=disc %  21=disc amt
             23=notes   30=country     31=barcode  33=item code  34=uom
"""
import csv
import os

# your file is named "pronto" on disk; this also works if you rename it to pronto.txt
INPUT_FILE = "pronto.txt" if os.path.exists("pronto.txt") else "pronto"
OUTPUT_FILE = "pronto.csv"


def field(row, index):
    """row[index], or '' if the line is too short."""
    return row[index] if index < len(row) else ""


def main():
    rows = []
    header = {}
    declared_net = ""

    with open(INPUT_FILE, newline="", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            row = line.split("|")
            seg = row[0]

            if seg == "H":
                # invoice header
                header = {
                    "invoice_no": field(row, 5),
                    "invoice_date": field(row, 16),
                }

            elif seg == "D":
                # one invoice line
                barcode = field(row, 31)
                rows.append({
                    "invoice_no": header.get("invoice_no", ""),
                    "invoice_date": header.get("invoice_date", ""),
                    "line_no": field(row, 4),
                    "description": field(row, 6),
                    "detail": field(row, 7),
                    "qty": field(row, 10),
                    "unit_price": field(row, 13),
                    "line_gross": field(row, 16),
                    "line_rrp": field(row, 17),
                    "line_net": field(row, 18),
                    "discount_pct": field(row, 20),
                    "discount_amt": field(row, 21),
                    "notes": field(row, 23),
                    "country": field(row, 30),
                    # freight lines put a code here instead of a barcode
                    "barcode": barcode if barcode.isdigit() and len(barcode) >= 12 else "",
                    "item_code": field(row, 33),
                    "uom": field(row, 34),
                })

            elif seg == "S":
                # last populated field on the summary line is the net total
                declared_net = next((v for v in reversed(row) if v), "")

    # write one row per invoice line
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # sanity check: do the line nets add up to the S segment total?
    computed_net = round(sum(float(r["line_net"]) for r in rows if r["line_net"]), 2)
    print(f"wrote {len(rows)} lines to {OUTPUT_FILE}")
    print(f"net total in S segment : {declared_net}")
    print(f"net total from D lines : {computed_net}")
    if declared_net and computed_net == float(declared_net):
        print("totals match!")
    else:
        print("WARNING: totals do NOT match")


if __name__ == "__main__":
    main()