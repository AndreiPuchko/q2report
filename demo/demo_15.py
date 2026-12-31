"""Page breaks demo: new_page_before, new_page_after, print_when.

python demo/demo_15.py            # build temp/repo.pdf and open it
python demo/demo_15.py docx       # or html, xlsx
python demo/demo_15.py check      # build a PDF and compare the text of every page (needs pypdf)
"""

import sys

from q2report import Q2Report

BOX = {"border-width": "1 1 1 1", "padding": "0.10cm 0.10cm 0.10cm 0.10cm"}
BOLD = {"font-weight": "bold", "border-width": "1 1 1 1"}


def rows(role, *texts, style=None, **extra):
    """A rows section: one row, one cell per text."""
    section = {
        "role": role,
        "heights": ["0-0"],
        "cells": {f"0,{col}": {"data": text} for col, text in enumerate(texts)},
        "style": style or BOX,
    }
    section.update(extra)
    return section


def free(text, **extra):
    section = rows("free", text, **extra)
    section["cells"]["0,0"]["colspan"] = 2
    return section


report_content = {
    "style": {"font-family": "Arial", "font-size": "12pt"},
    "pages": [
        {
            "page_width": "21.00",
            "page_height": "29.70",
            "page_margin_left": "2.00",
            "page_margin_right": "1.00",
            "page_margin_top": "1.00",
            "page_margin_bottom": "1.00",
            "columns": [
                {
                    "widths": ["0", "4.00"],
                    "rows": [
                        rows("header", "Page break test", "page {_page_number}"),
                        # 1. before on the very first section: no empty page
                        # 2. after: the next printed section starts page 2
                        free("COVER", new_page_before=True, new_page_after=True),
                        # 3. a hidden section neither breaks nor cancels the pending break
                        free("HIDDEN", print_when="1 < 0", new_page_before=True, new_page_after=True),
                        # 4. an ordinary table, on page 2 because of the cover's "after"
                        {
                            "role": "table",
                            "data_source": "lines",
                            "heights": ["0-0"],
                            "style": BOX,
                            "cells": {"0,0": {"data": "{name}"}, "0,1": {"data": "{amount}", "format": "F2"}},
                            "table_header": rows("table_header", "LINES", "Amount", style=BOLD),
                            "table_footer": rows("table_footer", "Total", "{sum:num(amount)}", style=BOLD),
                            "table_groups": [],
                        },
                        # 5. before + after around a plain section
                        free("TERMS", new_page_before=True, new_page_after=True),
                        # 6. "after" (terms) + "before" (first group) = no extra breaks;
                        #    every next group starts a new page
                        {
                            "role": "table",
                            "data_source": "grouped",
                            "heights": ["0-0"],
                            "groupby": "category",
                            "style": BOX,
                            "cells": {"0,0": {"data": "{name}"}, "0,1": {"data": "{amount}", "format": "F2"}},
                            "table_header": rows("table_header", "GROUPS", "Amount", style=BOLD),
                            "table_footer": rows(
                                "table_footer", "Grand total", "{sum:num(amount)}", style=BOLD
                            ),
                            "table_groups": [
                                {
                                    "group_header": rows(
                                        "group_header",
                                        "Group {category}",
                                        "",
                                        style=BOLD,
                                        groupby="category",
                                        new_page_before="_group_number > 1",
                                    ),
                                    "group_footer": rows(
                                        "group_footer",
                                        "Subtotal",
                                        "{sum:num(amount)}",
                                        style=BOLD,
                                        groupby="category",
                                    ),
                                }
                            ],
                        },
                        # 7. flags of a table apply to EVERY row: one row per page,
                        #    the first break goes before the table header
                        {
                            "role": "table",
                            "data_source": "labels",
                            "heights": ["0-0"],
                            "new_page_before": True,
                            "style": BOX,
                            "cells": {"0,0": {"data": "{name}"}},
                            "table_header": rows("table_header", "LABELS", "", style=BOLD),
                            "table_groups": [],
                        },
                        # 8. computed "after": two rows per page. "before" is true for the
                        #    first row only, so the break goes before the table header
                        {
                            "role": "table",
                            "data_source": "chunks",
                            "heights": ["0-0"],
                            "new_page_before": "_row_number == 1",
                            "new_page_after": "_row_number % 2 == 0 and _row_number < _row_count",
                            "style": BOX,
                            "cells": {"0,0": {"data": "{name}"}},
                            "table_header": rows("table_header", "CHUNKS", "", style=BOLD),
                            "table_groups": [],
                        },
                        # 9. computed "before": only a big row starts a new page
                        {
                            "role": "table",
                            "data_source": "orders",
                            "heights": ["0-0"],
                            "new_page_before": "num(lines_count) > 10",
                            "style": BOX,
                            "cells": {"0,0": {"data": "{name}"}, "0,1": {"data": "{lines_count}"}},
                            "table_header": rows("table_header", "ORDERS", "Lines", style=BOLD),
                            "table_groups": [],
                        },
                        # 10. after on the very last section: no empty page
                        free("THE END", new_page_after=True),
                        rows("footer", "footer", ""),
                    ],
                }
            ],
        }
    ],
}

report_data = {
    "lines": [{"name": f"Item {n}", "amount": str(n * 10)} for n in range(1, 5)],
    "labels": [{"name": "Label 1"}, {"name": "Label 2"}],
    "chunks": [{"name": f"Chunk {n}"} for n in range(1, 6)],
    "orders": [
        {"name": "Order 1", "lines_count": "1"},
        {"name": "Order 2", "lines_count": "25"},
        {"name": "Order 3", "lines_count": "2"},
    ],
    # must be sorted by the grouping field
    "grouped": [
        {"category": category, "name": f"{category}-{n}", "amount": str(n)}
        for category in ("A", "B", "C")
        for n in (1, 2)
    ],
}

# strings every page must contain
EXPECTED = [
    ["COVER"],
    ["LINES", "Item 1", "Item 4", "Total"],
    ["TERMS"],
    ["GROUPS", "Group A", "A-2", "Subtotal"],
    ["GROUPS", "Group B", "B-2", "Subtotal"],
    ["GROUPS", "Group C", "C-2", "Grand total"],
    ["LABELS", "Label 1"],
    ["LABELS", "Label 2"],
    ["CHUNKS", "Chunk 1", "Chunk 2"],
    ["CHUNKS", "Chunk 3", "Chunk 4"],
    ["CHUNKS", "Chunk 5", "ORDERS", "Order 1"],
    ["ORDERS", "Order 2", "Order 3", "THE END"],
]


def demo(type="pdf", open_output_file=True):
    report = Q2Report()
    report.load(report_content)
    return report.run(f"temp/repo.{type}", data=report_data, open_output_file=open_output_file)


def check():
    from pypdf import PdfReader

    pages = [" ".join(p.extract_text().split()) for p in PdfReader(demo("pdf", False)).pages]
    errors = []
    if len(pages) != len(EXPECTED):
        errors.append(f"pages: {len(pages)}, expected {len(EXPECTED)}")
    for number, (text, expected) in enumerate(zip(pages, EXPECTED), 1):
        errors += [f"page {number}: no '{x}'" for x in expected if x not in text]
        if f"page {number}" not in text:
            errors.append(f"page {number}: no header with the page number")
    if any("HIDDEN" in text for text in pages):
        errors.append("hidden section was printed")
    print("\n".join(errors) or f"OK: {len(pages)} pages")
    if errors:
        print(*pages, sep="\n---\n")
    return not errors


if __name__ == "__main__":  # pragma: no cover
    arg = sys.argv[1] if len(sys.argv) > 1 else "pdf"
    if arg == "check":
        sys.exit(0 if check() else 1)
    demo(arg)
