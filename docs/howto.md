# How-to guide

This guide demonstrates the report-building patterns used by the files in [`demo/`](../demo/) and [`test_data/`](../test_data/).

## Create a report

Import `Q2Report` and optionally `Q2Report_rows`.

```python
from q2report import Q2Report, Q2Report_rows

report = Q2Report()
```

The report is built in this hierarchy:

```text
report
  page
    column section
      rows section
        row
          cell
```

Styles are inherited in this order: report, page, column section, rows section, and cell.

## Add pages

Page dimensions and margins use centimeters.

```python
report.add_page(
    page_width=21,
    page_height=29.7,
    page_margin_left=2,
    page_margin_right=1,
    page_margin_top=1,
    page_margin_bottom=1,
)
```

Calling `add_page()` creates another page and makes it the active page for subsequent layout calls.

## Add columns

Use fixed centimeter widths, percentages, or `0` for remaining space.

```python
report.add_column(width=3)
report.add_column(width="50%")
report.add_column(width=0)
```

For several widths at once:

```python
report.add_columns(widths=[2, 3, "50%", 0])
```

A separate call to `add_columns()` creates another column section on the active page.

## Add rows and cells

Row heights also use centimeters. `0` or an empty height allows automatic sizing.

```python
rows = report.add_rows(heights=[1, 0, 2])

rows.set_cell(0, 0, "Title")
rows.set_cell(1, 0, "Description")
rows.set_cell(2, 0, "Final line")
```

The first two arguments to `set_cell()` are zero-based row and column indexes.

You can also set a cell directly on the report:

```python
report.set_cell(
    0,
    1,
    "Some value",
    page_index=0,
    columns_index=0,
    rows_index=0,
)
```

## Merge cells

Use `rowspan` and `colspan`:

```python
report.set_cell(
    0,
    0,
    "Merged cell",
    rowspan=2,
    colspan=3,
)
```

## Style cells and sections

`make_style()` is a helper that creates a style dictionary for use anywhere a `style` argument is accepted. It is convenient because it converts Python parameter names to the report's CSS-like style keys.

```python
style = report.make_style(
    font_family="Arial",
    font_size=12,
    font_weight="bold",
    text_align="center",
    vertical_align="middle",
    border_width="1",
    border_color="black",
    background="#EEEEEE",
    color="#222222",
    padding="0.10",
)

report.set_cell(0, 0, "Styled text", style=style)
```

The helper does not create a named style object or apply the style immediately. It only returns a dictionary. Apply that dictionary to the report, page, column section, rows section, or cell.

### Ways to specify style

1. **Style dictionary with hyphenated CSS names**

```python
report.set_style({
    "font-family": "Arial",
    "font-size": "10pt",
    "color": "black",
})
```

This is the base format stored by the report engine.

2. **`make_style()` helper**

```python
style = report.make_style(
    font_family="Arial",
    font_size=12,
    font_weight="bold",
    text_align="center",
)
```

Supported helper parameters are:

| Helper parameter | Style key |
|---|---|
| `font_family` | `font-family` |
| `font_size` | `font-size` |
| `font_weight` | `font-weight` |
| `text_decoration` | `text-decoration` |
| `font_style` | `font-style` |
| `color` | `color` |
| `border_color` | `border-color` |
| `background` | `background` |
| `border_width` | `border-width` |
| `padding` | `padding` |
| `text_align` | `text-align` |
| `vertical_align` | `vertical-align` |
| `alignment` | maps to `text-align` and `vertical-align` |

The helper converts numeric font sizes to strings and combines `alignment` with the corresponding horizontal and vertical alignment.

3. **Direct dictionary**

```python
report.set_cell(
    0,
    0,
    "Text",
    style={
        "font-weight": "bold",
        "font-size": "12pt",
        "text-align": "right",
    },
)
```

4. **CSS-like string**

At cell level, a style can be passed as a semicolon-separated string:

```python
report.set_cell(0, 0, "Text", style={"font-weight": "bold"})
report.set_cell(0, 1, "Text", style="{font-size:12pt; text-align:right}")
```

The optional outer braces are accepted. The string is parsed as pairs of property and value separated by `:`:

```python
"font-size:12pt; text-align:right"
"{font-weight:bold; color:#222222}"
```

Passing a CSS-like string is supported at the cell level through `Q2Report_rows.set_cell()` and `check_style()`. For report, page, and section setup, use a dictionary or the result of `make_style()`.

### Style inheritance

Styles are merged from outer to inner:

```text
report style
  -> page style
    -> column-section style
      -> rows-section style
        -> cell style
```

If a property is not set on a lower-level section or cell, it is inherited from the nearest ancestor. If it is set again at a lower level, the lower-level value overrides the ancestor value.

For example:

```python
report.set_style(report.make_style(font_family="Arial", font_size=10))

report.add_page(style=report.make_style(font_size=12))
report.add_columns(style=report.make_style(color="red"))

rows = report.add_rows(
    style=report.make_style(font_weight="bold"),
)

rows.set_cell(
    0,
    0,
    "This cell uses Arial",
)
rows.set_cell(
    0,
    1,
    "This cell is blue",
    style=report.make_style(color="blue"),
)
```

The first cell inherits:

- `font-family: Arial` from the report;
- `font-size: 12` from the page;
- `color: red` from the column section;
- `font-weight: bold` from the rows section.

The second cell replaces the inherited `color: red` with `color: blue`, while retaining the inherited font family, size, and weight.

There is no separate style lookup for a missing cell property: the engine builds the effective cell style before rendering by merging dictionaries at each level.

### Supported style keys

| Key | Example values |
|---|---|
| `font-family` | `Arial`, `Courier` |
| `font-size` | `12pt`, `10`, `14` |
| `font-weight` | `normal`, `bold` |
| `text-decoration` | `underline` |
| `font-style` | `italic` |
| `color` | `black`, `#ABC` |
| `background` | `white`, `#F00`, `gray` |
| `border-color` | `black`, `#123456` |
| `border-width` | `1`, `1 0`, `1 2 3 1` |
| `padding` | `0.10`, `0.10 0.20 0.10 0.20` |
| `text-align` | `left`, `center`, `right`, `justify` |
| `vertical-align` | `top`, `middle`, `bottom` |

`alignment` is a convenience option mapped to the numeric keypad: `7` is top-left, `5` is middle-center, and `3` is bottom-right.

## Bind data

Pass named data sets to `run()`:

```python
report.run(
    "temp/report.pdf",
    data={
        "customers": [
            {"name": "Ada", "city": "London"},
            {"name": "Grace", "city": "New York"},
        ]
    },
)
```

For a free-row form, access a named dataset with `rep.d`:

```python
report.set_cell(0, 0, "{rep.d.customers.name}")
```

For a table, bind the entire rows section to a data source:

```python
table = Q2Report_rows(
    role="table",
    data_source="customers",
)
table.set_cell(0, 0, "{name}")
table.set_cell(0, 1, "{city}")
report.add_rows(rows=table)
```

Inside table rows, fields are available directly by name. `_row_number` is the current one-based row number and `_row_count` is the total row count.

## What `Q2Report_rows` is

`Q2Report_rows` is the helper for describing a section of rows. It stores row heights, cell data, styles, the rows role, a data source, table headers and footers, and table groups.

A report is not limited to one kind of rows section. The helper is used for free text blocks, repeated table rows, table headers, table footers, group headers, group footers, page headers, and page footers.

```python
rows = Q2Report_rows(
    heights=[1, 0],
    style=report.make_style(font_size=10),
)
```

### Constructor parameters

| Parameter | Purpose |
|---|---|
| `rows` | Wrap an existing `Q2Report_rows` or a report-content dictionary. |
| `heights` | Row heights in centimeters. `0` means automatic sizing. |
| `style` | Style inherited by all cells in the section unless a cell overrides it. |
| `role` | Section role: `free`, `table`, `table_header`, `table_footer`, `group_header`, `group_footer`, `header`, or `footer`. |
| `data_source` | Name of a dataset passed to `run()`. Required for a data-bound `table` section. |
| `groupby` | Grouping fields used by group header or footer sections. |
| `table_groups` | Group definitions, usually created with `add_table_group()`. |
| `print_when` | Optional print condition stored in the report definition. |
| `print_after` | Optional post-print condition stored in the report definition. |
| `new_page_before` | Reserved page-break setting. |
| `new_page_after` | Reserved page-break setting. |
| `table_header` | Optional table-header `Q2Report_rows` section. |
| `table_footer` | Optional table-footer `Q2Report_rows` section. |

The most important parameters for a table are `role`, `data_source`, `table_header`, `table_footer`, and `table_groups`.

### Rows roles

- `free`: renders once at the current report position.
- `table`: iterates over `data_source`, rendering a copy of the rows for each record.
- `table_header`: renders before all table records.
- `table_footer`: renders after all table records.
- `group_header`: renders when a grouping field changes.
- `group_footer`: renders when a grouping field ends.
- `header`: renders as a page header.
- `footer`: renders as a page footer.

### `set_cell()`

Use `set_cell(row, column, data, ...)` to place a cell in the section:

```python
table.set_cell(
    0,
    2,
    "{num(price) * num(qt)}",
    format="F2",
    rowspan=1,
    colspan=1,
    name="line_total",
)
```

- `row` and `column` are zero-based.
- `row=-1` selects the last existing row.
- `rowspan` and `colspan` merge cells.
- `format` controls date, number, currency, or image output.
- `name` saves the cell's calculated content under a name. Subsequent cells can use it in formulas as `{name}`; this is useful for intermediate calculations such as VAT and helps avoid repeating formulas.
- `style` overrides the section style for this cell.

For example, calculate the net amount once, then reuse it to calculate VAT and the total:

```python
table.set_cell(0, 0, "{num(price) * num(qt)}", name="net_amount")
table.set_cell(0, 1, "{num(net_amount) * num(vat_rate) / 100}", name="vat_amount")
table.set_cell(0, 2, "{num(net_amount) + num(vat_amount)}", format="F2")
```

Setting a cell automatically extends the row-height list if necessary.

### `set_row_height()`

Changes or adds a height for a particular row:

```python
rows.set_row_height(0, 1)
rows.set_row_height(1, "0-0")
```

As with `add_row()`, `0` or an empty height allows automatic sizing.

## Use formulas

Cell text can contain formulas inside braces.

```python
table.set_cell(0, 0, "{name}")
table.set_cell(0, 1, "{num(price) * num(qt)}")
table.set_cell(0, 2, "{abs(-10)}")
```

The expression evaluator allows a limited set of functions:

- `abs`
- `min`
- `max`
- `len`
- `round`
- `num` converts a value to `Decimal` for numeric calculations. If the value cannot be converted, it returns `0`.
- `q2image` / `image`

`q2image(image, width=0, height=0)` (also available as `image`) accepts an image file path or Base64 data. Width and height are in centimeters. If both are omitted, the image uses the containing cell's column width and its height is calculated from the image's aspect ratio, just like `format="I"`. If only one dimension is specified, the other is calculated to preserve the aspect ratio. If both are specified, the image may be stretched.

Call a Python function stored on the report with `report.set_data()`:

```python
def delivery_status():
    return "Ready"

report.set_data(delivery_status)
report.set_cell(0, 0, "{delivery_status()}")
```

## Format values

Pass a value format in `format=`.

| Format | Behavior |
|---|---|
| `D` | Date from `YYYY-MM-DD` to `DD.MM.YYYY` |
| `F` | Thousand-separated number (for example, `1 234`) |
| `F2` | Thousand-separated number with 2 decimal places (for example, `1 234.56`) |
| `N` | Plain decimal number without thousand separators |
| `N2` | Plain decimal number with 2 decimal places |
| `$N2` | Currency symbol before the value |
| `N2$` | Currency symbol after the value |
| `I` | Image data |

Zero values are hidden unless the format contains `Z`.

In XLSX output, both `F` and `N` formats write the cell as a numeric value. This preserves formulas and calculations in the generated workbook. `F` and `F2` include thousand separators in the display, while `N` and `N2` do not.

```python
table.set_cell(0, 1, "{price}", format="F2")
table.set_cell(0, 2, "{price}", format="F2$")
```

## Add rich text

Cells support basic HTML-like tags:

- `<b>` / `<strong>`
- `<i>` / `<em>`
- `<u>`
- `<br>`
- `<font size=+1 color=#0000FF>`

```python
report.set_cell(
    0,
    0,
    "<b>Invoice</b><br><font size=-1>Tax document</font>",
)
```

## Embed images

A cell can contain raw Base64 image data, use `format="I"`, or use an image formula.

```python
report.set_cell(
    0,
    0,
    "{q2image('logo.png', 3, 1)}",
)
```

You can also use the demo style:

```python
report.set_cell(0, 0, "{'<base64-data>':I3*1}")
report.set_cell(0, 1, "<base64-data>", format="I")
```

PNG and JPEG data are detected. The optional arguments in `I` can control width and height.

Image dimensions are specified in centimeters, like page and column dimensions. In an image format, the value after `I` is the width and the value after `*` is the height:

| Format | Image size |
|---|---|
| `I` | Fit to the cell's column width; calculate height from the image's aspect ratio. |
| `I5` | Width 5 cm; calculate height from the aspect ratio. |
| `I*3` | Height 3 cm; calculate width from the aspect ratio. |
| `I5*3` | Width 5 cm and height 3 cm. Both dimensions are fixed, so the image may be stretched. |

For example, `report.set_cell(0, 0, "<base64-data>", format="I5*3")` displays the image at 5 cm by 3 cm. If both dimensions are omitted, the image uses the cell's column width and keeps its aspect ratio.

## Create table headers and footers

```python
header = Q2Report_rows()
header.set_cell(0, 0, "Name")
header.set_cell(0, 1, "Amount")

footer = Q2Report_rows()
footer.set_cell(0, 0, "Total")
footer.set_cell(0, 1, "{sum:num(amount)}", format="F2")

table = Q2Report_rows(
    role="table",
    data_source="items",
)
table.set_table_header(header)
table.set_table_footer(footer)

report.add_rows(rows=table)
```

The table header is rendered once before the table data. The table footer is rendered once after the table data.

For a complete table structure, combine all of these sections:

```python
table_header = Q2Report_rows(style=report.make_style(font_weight="bold"))
table_header.set_cell(0, 0, "Category")
table_header.set_cell(0, 1, "Item")
table_header.set_cell(0, 2, "Amount")

table_row = Q2Report_rows(
    role="table",
    data_source="items",
)
table_row.set_cell(0, 0, "{category}")
table_row.set_cell(0, 1, "{name}")
table_row.set_cell(0, 2, "{amount}", format="F2")

group_header = Q2Report_rows()
group_header.set_cell(0, 0, "Category: {category}", colspan=3)

group_footer = Q2Report_rows()
group_footer.set_cell(0, 1, "Subtotal")
group_footer.set_cell(0, 2, "{sum:num(amount)}", format="F2")

table_footer = Q2Report_rows()
table_footer.set_cell(0, 1, "Grand total")
table_footer.set_cell(0, 2, "{sum:num(amount)}", format="F2")

table_row.set_table_header(table_header)
table_row.set_table_footer(table_footer)
table_row.add_table_group("category", group_header, group_footer)

report.add_rows(rows=table_row)
```

This structure provides:

1. a table header for column titles;
2. repeated detail rows from `data_source`;
3. a group header and subtotal for each category;
4. a final table footer and grand total.

## Aggregate table values

Name a cell, then refer to its name in a footer:

```python
table.set_cell(
    0,
    1,
    "{num(price) * num(qt)}",
    format="F2",
    name="line_total",
)

footer.set_cell(
    0,
    1,
    "{sum:num(line_total)}",
    format="F2",
)
```

The sum form is also commonly written as `{sum:num(amount)}`.

## Group table rows

The data must be sorted by the grouping fields before rendering.

```python
data["items"].sort(key=lambda row: (row["category"], row["name"]))
```

Create group header and footer rows:

```python
group_header = Q2Report_rows()
group_header.set_cell(0, 0, "Category: {category}")

group_footer = Q2Report_rows()
group_footer.set_cell(0, 0, "Category total")
group_footer.set_cell(0, 1, "{sum:num(amount)}", format="F2")

table.add_table_group("category", group_header, group_footer)
```

Multiple fields can be used in a comma-separated value such as `"tom, grp"`.

## Load report JSON

Load a complete report definition from a JSON file, JSON string, or Python dictionary:

```python
report = Q2Report()
report.load("test_data/test-report-01.json")

import json

with open("test_data/test-data-01.json", encoding="utf-8") as file:
    data = json.load(file)

report.run("temp/report.pdf", data=data)
```

The JSON format is documented separately in [Report JSON format](json-format.md).

It includes the complete structure for pages, columns, rows, cells, tables, groups, headers, footers, and style inheritance.

## Export a report

```python
report.run(
    "temp/report.pdf",
    data=data,
    open_output_file=False,
)
```

The format is selected from the file extension. Supported extensions are `.html`, `.pdf`, `.xlsx`, and `.docx`.

For example:

```python
report.run("temp/report.html", data=data)
report.run("temp/report.xlsx", data=data)
report.run("temp/report.docx", data=data)
report.run("temp/report.pdf", data=data)
```