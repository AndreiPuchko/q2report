from q2report import Q2Report


def demo(type="docx", open_output_file=True):
    report = Q2Report()
    report.load("test_data/invoice_template.json")

    data = {
        "header": [{"invoice_no": "INV-2026-084"}],
        "items": [
            {"name": "Cloud Node", "qty": 2, "price": 45.00},
            {"name": "Dedicated IP", "qty": 1, "price": 12.50},
        ],
    }

    report.run(f"temp/repo.{type}", data=data, open_output_file=open_output_file)


if __name__ == "__main__":  # pragma: no cover
    demo()
