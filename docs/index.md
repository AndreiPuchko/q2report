# Q2Report documentation

Q2Report is a lightweight Python library for generating consistent, presentation-ready documents from structured data.

Report layouts are described once and can be rendered as HTML, PDF, XLSX, or DOCX. The resulting documents retain the same structure, styles, tables, images, headers, and footers across output formats.

## Who is it for

### Application developers

Use Q2Report to add hard-copy document generation to desktop and server applications, including:

- invoices and estimates;
- contracts and statements;
- reports and catalogues;
- labels and other printable documents;
- document previews and downloadable exports.
- structured registers and ledgers, including inventory and accounts receivable;
- documents with totals, subtotals, and any number of nested group headers and footers.

Applications can build layouts in Python or load reusable JSON templates created by a report editor.

### AI platforms

Use Q2Report as a deterministic rendering layer when an AI platform needs to generate requested documents.

The platform can focus on producing structured data and a report description, while Q2Report applies layout rules, formatting, grouping, totals, and page structure. This reduces the need to generate separate HTML, spreadsheet, Word, or print implementations for every requested document.

## Key features

- **Four output formats from one report definition:** HTML, PDF, XLSX, and DOCX.
- **Consistent document structure:** one layout controls repeated sections, tables, headers, footers, grouping, and styles.
- **Structured data binding:** named datasets and formulas are available in cells.
- **Rich formatting:** styles, cell merging, images, rich text, number formats, and aggregation.
- **Hierarchical totals:** aggregate functions and arbitrarily nested group headers and footers for registers, inventories, liabilities, and other structured ledgers.
- **JSON reports:** complete report definitions can be stored, edited, exchanged, or generated programmatically.
- **Python integration:** Q2Report can be added to any Python application.
- **PyPI installation:** no custom framework or application host is required.

## Installation

Python 3.8.1 or newer is required.

```bash
pip install q2report
```

PDF generation also requires an installed PySide or PyQt binding. If no supported binding is available, attempting to render a PDF raises an `ImportError`. Q2Report automatically detects an installed binding.

For example, install the package with PySide6:

```bash
pip install q2report pyside6
```

PySide/PyQt is required only for PDF output; HTML, XLSX, and DOCX do not need it.

After installation, import the report classes:

```python
from q2report import Q2Report, Q2Report_rows
```

## Report editors

Report layouts can be created in Python, loaded from JSON, or designed with a visual editor.

- **Desktop/offline:** Q2Report has a visual report editor as part of [q2rad](https://github.com/andreipuchko/q2rad), a platform for developing desktop applications in Python. It works offline and produces report layouts compatible with Q2Report.
- **Browser/SaaS:** a browser-based editor is planned and will be available soon at [q2report.com](https://q2report.com).

![Desktop and browser report editors](editors.png)

## Contents

- [How-to guide](howto.md): page setup, styles, data binding, tables, groups, formulas, images, JSON reports, and exports
- [Report JSON format](json-format.md): JSON structure, examples, tables, groups, style inheritance, and editors
- [API reference](api.md): public classes and methods
- [Demos](../demo/)
- [JSON report examples](../test_data/)

## Basic workflow

1. Create `Q2Report`.
2. Add a page.
3. Add one or more column sections.
4. Add rows and cells.
5. Supply named data sets.
6. Call `run()` with an output file.

The output format is selected by the file extension:

- `.html`
- `.pdf`
- `.xlsx`
- `.docx`

```python
from q2report import Q2Report

report = Q2Report()
report.add_page()
report.add_column(width="50%")
report.add_column(width="50%")
report.add_rows(heights=[0])
report.set_cell(0, 0, "Customer")
report.set_cell(0, 1, "{rep.d.customers.name}")
report.run(
    "temp/report.html",
    data={"customers": [{"name": "Example Company"}]},
)
```
