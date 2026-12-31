"""print_when demo: the data is a sequence of numbers, only even rows are printed.

python demo/demo_16.py            # build temp/repo.html and open it
python demo/demo_16.py pdf        # or docx, xlsx
"""

import sys

from q2report import Q2Report

CELL = {"border-width": "1 1 1 1", "text-align": "center"}
BOLD = {"border-width": "1 1 1 1", "text-align": "center", "font-weight": "bold"}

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
                        {
                            "role": "table",
                            "data_source": "sequence",
                            "heights": ["0-0"],
                            # evaluated for every row of the table
                            "print_when": "num(n) % 2 == 0",
                            "style": CELL,
                            # format "N": Excel gets a number, not a text
                            "cells": {
                                "0,0": {"data": "{_row_number}", "format": "N"},
                                "0,1": {"data": "{n}", "format": "N"},
                            },
                            "table_header": {
                                "role": "table_header",
                                "heights": ["0-0"],
                                "style": BOLD,
                                "cells": {"0,0": {"data": "Row"}, "0,1": {"data": "Even numbers"}},
                            },
                            "table_footer": {
                                "role": "table_footer",
                                "heights": ["0-0", "0-0"],
                                "style": BOLD,
                                # a number needs its own cell, without a label inside
                                "cells": {
                                    # totals include the hidden rows
                                    "0,0": {"data": "Sum of all rows"},
                                    "0,1": {"data": "{sum:num(n)}", "format": "N"},
                                    # to total the printed rows only, repeat the condition
                                    "1,0": {"data": "Sum of even rows"},
                                    "1,1": {"data": "{sum:num(n) if num(n) % 2 == 0 else 0}", "format": "N"},
                                },
                            },
                            "table_groups": [],
                        }
                    ],
                }
            ],
        }
    ],
}

report_data = {"sequence": [{"n": str(n)} for n in range(1, 21)]}


def demo(type="html", open_output_file=True):
    report = Q2Report()
    report.load(report_content)
    return report.run(f"temp/repo.{type}", data=report_data, open_output_file=open_output_file)


if __name__ == "__main__":  # pragma: no cover
    demo(sys.argv[1] if len(sys.argv) > 1 else "html")
