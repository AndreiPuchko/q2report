from q2report import Q2Report, Q2Report_rows
import os


def demo(type="docx", open_output_file=True):
    image_data = (
        "iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAABGdBT"
        "UEAALGPC/xhBQAAACBjSFJNAAB6JgAAgIQAAPoAAACA6AAAdTAAAO"
        "pgAAA6mAAAF3CculE8AAAABmJLR0QAAAAAAAD5Q7t/AAAACXBIWXM"
        "AAABgAAAAYADwa0LPAAAAeElEQVRIx2NgGAUEACMRav5TYgYTrX3A"
        "QoFvCfmMPj4YtWBwWVDOAEkZ6JgQwKanHpdiXJb8J9JgvIZjs6SDC"
        "B80kGI4qZaQZTixllBkOCFLqGI4NsMasPCpArClLopdjs8Sog1nJs"
        "GCowyQIvsgAwNDI7VdP4IBAEbmQb9suzAuAAAAJXRFWHRkYXRlOmN"
        "yZWF0ZQAyMDIyLTA3LTE3VDA4OjQxOjA4KzAwOjAwJFqSuQAAACV0"
        "RVh0ZGF0ZTptb2RpZnkAMjAyMi0wNy0xN1QwODo0MTowOCswMDowM"
        "FUHKgUAAAAASUVORK5CYII="
    )

    demo_data = {
        "supplier": [{"name": "Things and services", "address": "Park Lane, 5", "id": 1}],
        "customer": [{"name": "Buy and sell company", "address": "Big Rock street, 568", "id": 45}],
        "invoice": [
            {
                "number": "46521/169-00",
                "date": "2023-12-12",
                "comments": "Emergency deal",
                "expire_date": "2023-12-22",
                "discount": "5.5",
            }
        ],
        "items": [
            {"id": "45", "name": "Lorem ipsum - red", "qt": 1050, "price": "4.5"},
            {"id": "45", "name": "Lorem ipsum - black", "qt": 156, "price": "4.5"},
            {"id": "45", "name": "Lorem ipsum - white", "qt": 9, "price": "4.6"},
        ],
    }

    report = Q2Report()
    report.data["delivery_date"] = "2025-12-01"
    report.set_style(report.make_style(border_width="0 1 1 1"))
    report.add_page(page_margin_left=3, page_height=21, page_width=21)

    report.add_column(width=1)
    report.add_column(width=3)
    report.add_column(width="50%")
    report.add_column()
    report.add_column()
    report.add_column()
    report.add_row(height="2-0")

    report.set_cell(
        0,
        4,
        colspan=2,
        data="Invoice <b>{rep.d.invoice.number}<b> {rep.d.invoice.number}",
        style=report.make_style(font_size=20, alignment=5, border_width="1 1 1 1"),
    )
    report.run(f"temp/repo.{type}", data=demo_data, open_output_file=open_output_file)


if __name__ == "__main__":  # pragma: no cover
    demo()
