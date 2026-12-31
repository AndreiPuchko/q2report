# API reference

## Imports

```python
from q2report import Q2Report, Q2Report_rows
```

The package also exports `__version__`:

```python
from q2report.version import __version__
```

## `Q2Report`

```python
Q2Report(style=None, strict_mode=False)
```

Creates a report. `style` is an optional report-level style dictionary. With `strict_mode=True`, formulas are evaluated by a restricted interpreter: field values and dictionary/list lookups, arithmetic, comparisons, boolean and conditional expressions, and the documented built-in formula functions are allowed. Functions supplied by application data are not called. Local image file paths are not read; provide image data as Base64 instead. The default `False` preserves normal formula and image handling.

### Style methods

#### `make_style(...)`

Style helper that returns a dictionary for use with `set_style()`, `add_page()`, `add_columns()`, `add_rows()`, and `set_cell()`. It is not a named style object and does not apply a style by itself.

```python
report.make_style(
    font_family="Arial",
    font_size=12,
    font_weight="bold",
    text_decoration="underline",
    font_style="italic",
    color="#222222",
    border_color="black",
    background="white",
    border_width="1",
    padding="0.05",
    text_align="left",
    vertical_align="top",
    alignment=None,
)
```

`alignment` follows the layout of a numeric keypad. The key's column sets horizontal alignment (left, center, or right); its row sets vertical alignment (top, middle, or bottom):

| Keypad row | Left | Center | Right |
|---|---:|---:|---:|
| Top | `7` — top-left | `8` — top-center | `9` — top-right |
| Middle | `4` — middle-left | `5` — middle-center | `6` — middle-right |
| Bottom | `1` — bottom-left | `2` — bottom-center | `3` — bottom-right |

For example, `report.make_style(alignment=7)` sets `text-align: left` and `vertical-align: top`; `alignment=5` centers text both ways. `alignment=0` is also supported and sets justified horizontal alignment with middle vertical alignment.

#### `set_style(style)`

Merges a style dictionary into the report-level style.

You can pass the result of `make_style()` or a dictionary using report style keys:

```python
report.set_style(report.make_style(font_family="Arial", font_size=10))
report.set_style({"font-weight": "bold", "text-align": "left"})
```

### Page and layout methods

#### `add_page(...)`

```python
add_page(
    page_width=None,
    page_height=None,
    page_margin_left=None,
    page_margin_right=None,
    page_margin_top=None,
    page_margin_bottom=None,
    style={},
)
```

Adds a page and returns no value. Dimensions and margins are in centimeters.

#### `add_columns(page_index=None, widths=[], style={})`

Adds a new column section to the report (on the selected page, or the current page when `page_index` is omitted) and starts a new set of column widths. Add rows and cells to this section after creating it.

In XLSX output, each column section is rendered on a separate worksheet. Calling `add_columns()` again therefore starts another worksheet in the workbook.

```python
from q2report import Q2Report

report = Q2Report()

report.add_columns(widths=[3, 5])
report.set_cell(0, 0, "First worksheet")

report.add_columns(widths=[4, 4])
report.set_cell(0, 0, "Second worksheet")

rep = report.run("temp/report.xlsx")
```

#### `add_column(page_index=None, columns_index=None, width=0)`

Appends one column width.

#### `add_rows(page_index=None, columns_index=None, heights=None, style=None, rows=None)`

Adds a rows section and returns a `Q2Report_rows` object.

#### `add_row(page_index=None, columns_index=None, rows_index=None, height=0)`

Appends one row height.

#### `set_col_width(page_index=None, columns_index=None, column=0, width=0)`

Changes a column width.

#### `set_cell(row, col, data, page_index=None, columns_index=None, rows_index=None, style=None, rowspan=None, colspan=None, format=None, name=None)`

Sets a cell in an existing or auto-created layout section.

Argument notes:

- `row` and `col` are zero-based indexes.
- `row=-1` selects the last row.
- `rowspan` and `colspan` merge cells.
- `format` controls dates, numbers, currency, and images.
- `name` assigns a name for formulas and aggregators.

For numeric Excel output, use `F` or `N` in `format`. Both formats create numeric XLSX cells. `F`/`F2` show thousand separators, while `N`/`N2` do not.

### Data and JSON methods

#### `set_data(data, name=None)`

Makes a data value or callable available to formulas. A function passed without `name` uses the function name.

#### `load(content)`

Loads report content from:

- a dictionary,
- a path to a JSON file,
- a JSON string.

```python
report.load("test_data/test-report-01.json")
```

### Rendering

#### `run(output_file="temp/repo.html", output_type=None, data={}, open_output_file=True)`

Renders the report.

Argument notes:

- `output_file` is the destination path.
- `output_type` may explicitly select `html`, `pdf`, `xlsx`, or `docx`.
- `data` is a dictionary containing scalar values and named data sets:

  - Non-list values are available directly in cell formulas by key: `{firstname}` reads `data["firstname"]`.
  - For a list used as the `data_source` of a rows section with `role="table"`, refer to fields of the current record by column name only, for example `{column_name}`.
  - From other sections, access list records through `rep.d`: `{rep.d.list_name.column_name}` reads a field from the first record, while `{rep.d.list_name.r(row_number).column_name}` reads it from the specified record. `row_number` is zero-based, so `r(0)` selects the first record. For a non-empty list, an out-of-range index (negative or greater than or equal to the list length) selects the last record.

- `open_output_file=True` (the default) opens the generated file with the system's default application. HTML is opened in a new browser tab. Set it to `False` to skip automatic opening.

PDF output requires an installed PySide or PyQt binding. Q2Report detects supported bindings automatically; if none is installed, rendering a PDF raises an `ImportError`. For example, install PySide6 with `pip install q2report pyside6`. This dependency is not needed for HTML, XLSX, or DOCX.

Returns the actual output file path. If the requested name had to be changed because the existing file is locked, the returned path contains the generated suffix.

```python
report.run(
    "temp/report.pdf",
    data={"items": [{"name": "Example"}]},
)
```

### Output filenames and opening generated files

Q2Report creates the output directory if it does not exist. If the requested file already exists, filename handling depends on the operating system and whether another application has locked the file:

- **Windows:** Q2Report tries to remove an existing file first. If it is locked (for example, open in a viewer), Q2Report preserves it and tries a numbered name such as `report001.docx`, then `report002.docx`, and so on. This usually makes repeat generation reliable for locked files. HTML files are commonly not locked by browsers, so they are normally replaced rather than given a numbered name.
- **macOS/Linux:** On the first generation for a given output folder and file extension in a process, Q2Report removes existing unlocked files with that extension from the folder. Files with detected Office/LibreOffice lock files are retained; when a retained DOCX or XLSX matches the requested name, Q2Report chooses a numbered name. HTML opened in a browser is usually not locked, so it is normally replaced rather than versioned.

Lock detection depends on the viewer creating a recognizable lock file, so filename handling is not guaranteed to detect every application or file type identically across platforms.

For applications that generate many documents, consider writing outputs to an application-specific directory under the system temporary directory. This avoids cluttering the user's working folders, but temporary paths and generated filenames may be less convenient for users to find. The path returned by `run()` is the path to use if you need to open, move, or link to the generated document.

```python
import tempfile
from pathlib import Path

output_file = Path(tempfile.gettempdir()) / "my_app" / "report.docx"
actual_output_file = report.run(
    str(output_file),
    data=data,
    open_output_file=False,
)
```

By default, `run()` opens the output after generation using the system's default application. It uses a browser tab for HTML, and the platform's file-opening mechanism for other formats. Set `open_output_file=False` for background/server generation or when the application needs to control when and how the file is opened.

## `Q2Report_rows`

```python
Q2Report_rows(
    rows=None,
    heights=[0],
    style={},
    role="free",
    data_source=[],
    groupby="",
    table_groups=[],
    print_when=None,
    print_after=None,
    new_page_before=False,
    new_page_after=False,
    table_header=None,
    table_footer=None,
)
```

`Q2Report_rows` is the helper for describing a section of rows. It is the primary tool for building repeated, data-bound tables and for defining table headers, table footers, group headers, group footers, and page headers or footers.

Without `Q2Report_rows`, a normal table cannot easily be described through the public layout API: the helper supplies the `role="table"` section, binds it to a dataset, stores detail cells, and attaches nested header and footer sections.

The common constructor use for tables is:

```python
table = Q2Report_rows(
    role="table",
    data_source="items",
)
```

### Parameters

| Parameter | Description |
|---|---|
| `rows` | Existing `Q2Report_rows` or report-content dictionary to wrap. |
| `heights` | Row heights. |
| `style` | Section style inherited by its cells. |
| `role` | `free`, `table`, `table_header`, `table_footer`, `group_header`, `group_footer`, `header`, or `footer`. |
| `data_source` | Dataset name used by a `table` section. |
| `groupby` | Grouping field or fields. |
| `table_groups` | Group header/footer definitions. |
| `print_when` | Formula; the section is printed only if it is true. See [Conditional printing](json-format.md#conditional-printing). |
| `print_after` | Reserved; not processed by the renderer. |
| `new_page_before`, `new_page_after` | Page break before or after the section: boolean or formula. See [Page breaks](json-format.md#page-breaks). |
| `table_header` | Initial table-header section. |
| `table_footer` | Initial table-footer section. |

### Roles

- `free`: one static or formula-driven block.
- `table`: repeated detail rows for `data_source`.
- `table_header` / `table_footer`: sections rendered once at the start/end of a table.
- `group_header` / `group_footer`: sections rendered at group boundaries.
- `header` / `footer`: page-level repeated sections.

### `set_cell(...)`

```python
set_cell(
    row,
    col,
    data,
    style=None,
    rowspan=None,
    colspan=None,
    format=None,
    name=None,
)
```

Sets a cell in the rows section.

### `set_row_height(row=0, height=0)`

Changes the height of a row.

### `set_table_header(rows)`

Assigns a `Q2Report_rows` section as the table header.

### `set_table_footer(rows)`

Assigns a `Q2Report_rows` section as the table footer.

### `add_table_group(groupby, header, footer)`

Adds a grouped table header and footer. `groupby` is a column name or comma-separated column names. Dataset rows must be sorted by those fields first.

```python
table.add_table_group("category", group_header, group_footer)
```

## Formula data access

Current table-row fields are referenced directly:

```text
{name}
{num(price) * num(qt)}
```

Named datasets can be accessed through `rep.d`:

```text
{rep.d.invoice.number}
{rep.d.items.r(2).name}
{rep.d.items.getrow(5).name}
```

`{rep.d.items.name}` is shorthand for the `name` field in the first record; use `.r(index)` to access another record. The index is zero-based.

For a non-empty list, `.r(index)` falls back to the last record if `index` is negative or is greater than or equal to the list length. For example, `.r(-1)` and `.r(999)` both select the last record.

Use `_row_number` for a table's one-based row number and `_row_count` for the row count.