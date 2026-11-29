# Q2Report

Q2Report is a lightweight Python report builder for creating formatted reports in PDF, XLSX, DOCX, and HTML.

It combines a report layout (pages, columns, rows, and cells) with named data sets, expressions, styles, images, tables, grouping, headers, and footers.

## Installation

Python 3.8.1 or newer is required.

```bash
pip install q2report
```

## Quick start

```python
from q2report import Q2Report

report = Q2Report()
report.set_style(report.make_style(border_width="1"))
report.add_page(page_width=21, page_height=29.7)
report.add_column(width="40%")
report.add_column(width="60%")
report.add_rows(heights=[0, 0])

report.set_cell(0, 0, "Name")
report.set_cell(0, 1, "{rep.d.people.name}")

report.run(
    "temp/report.pdf",
    data={
        "people": [
            {"name": "Ada"},
            {"name": "Grace"},
        ]
    },
)
```

This example opens the PDF automatically after rendering. Set `open_output_file=False` to suppress that behavior.

## A data-driven table

```python
from q2report import Q2Report, Q2Report_rows

report = Q2Report()
report.add_page()
report.add_column(width=3)
report.add_column(width=3)

table = Q2Report_rows(
    role="table",
    data_source="items",
    style=report.make_style(border_width="0 0 1 0"),
)
table.set_cell(0, 0, "{name}")
table.set_cell(0, 1, "{num(price)*num(qt)}", format="F2", name="line_total")

header = Q2Report_rows()
header.set_cell(0, 0, "Item")
header.set_cell(0, 1, "Total")
table.set_table_header(header)

footer = Q2Report_rows()
footer.set_cell(0, 0, "Grand total")
footer.set_cell(0, 1, "{sum:num(line_total)}", format="F2")
table.set_table_footer(footer)

report.add_rows(rows=table)
report.run(
    "temp/report.xlsx",
    data={
        "items": [
            {"name": "Pen", "price": "2.50", "qt": 10},
            {"name": "Notebook", "price": "4.00", "qt": 3},
        ]
    },
)
```

## Supported output

The output format is inferred from the file extension:

- `.html`
- `.pdf`
- `.xlsx`
- `.docx`

You can pass `output_type` explicitly if needed.

## Documentation

- [Documentation index](docs/index.md)
- [How-to guide](docs/howto.md)
- [Report JSON format](docs/json-format.md)
- [API reference](docs/api.md)
- [Demos](demo/)
- [JSON examples](test_data/)

## Running the demos

```bash
python demo/demo.py
```

Most individual demo modules expose a `demo(type="pdf", open_output_file=True)` function.
