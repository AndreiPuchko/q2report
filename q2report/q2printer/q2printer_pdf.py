import re
import os
import tempfile
from q2report.q2utils import num, int_, reMultiSpaceDelete
from q2report.q2printer.q2printer import (
    Q2Printer,
    QFont,
    QPageLayout,
    QPageSize,
    QPainter,
    QPen,
    QPrinter,
    QImage,
    QTextDocument,
    QTextOption,
    Qt,
    QSizeF,
    QRectF,
    QPointF,
    qt_enum,
    qt_installed,
)
from q2report.q2printer.calc_height import parse_padding
import base64
from io import BytesIO

reSpaces = re.compile(r"\s+")

if qt_installed:
    from q2report.q2printer.q2printer import qt_gui

    QColor = qt_gui.QColor


class Q2PrinterPdf(Q2Printer):
    def __init__(self, output_file, output_type=None):
        super().__init__(output_file, output_type)
        if not qt_installed or QPrinter is None:
            raise ImportError("A supported Qt binding is required for Q2PrinterPdf")

        self.printer = QPrinter(qt_enum(QPrinter, "PrinterMode", "HighResolution"))
        self.printer_resolution = 300
        self.printer.setResolution(self.printer_resolution)
        self.cm_to_points = self.printer_resolution / 2.54

        self.is_bytes_io = isinstance(self.output_file, BytesIO)

        if self.is_bytes_io:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            tmp.close()
            self._tmp_path = tmp.name
            self.pdf_path = self._tmp_path
        else:
            self.pdf_path = str(self.output_file)

        self.printer.setOutputFileName(str(self.pdf_path))

        self.printer.setOutputFormat(qt_enum(QPrinter, "OutputFormat", "PdfFormat"))
        self.printer.setFullPage(True)

        self.textDoc = QTextDocument()
        self.base_font = QFont("Calibri", 10)
        self.textDoc.setDefaultFont(self.base_font)
        self.textDoc.setDocumentMargin(1)

        self.defaultTextOption = QTextOption()
        self.defaultTextOption.setWrapMode(
            qt_enum(QTextOption, "WrapMode", "WrapAtWordBoundaryOrAnywhere")
        )

        self.page_layout = QPageLayout() if QPageLayout is not None else None
        self.painter = QPainter()
        if not self.painter.begin(self.printer):
            raise Exception(f"Unable to create file '%s', it is probably busy!" % output_file)
        self.painter.scale(self.cm_to_points, self.cm_to_points)
        self.pen_width = 6 / 96 / 2.54
        self.painter.setPen(QPen(self.painter.brush(), self.pen_width))

        self.current_y_cm = 0.0  # Текущая позиция Y в CM
        self.currentVAlign = qt_enum(Qt, "AlignmentFlag", "AlignTop")  # Вертикальное выравнивание

        if not hasattr(self, "format"):
            self.format = ""

    def reset_page(self, **args):
        super().reset_page(**args)

        if self.painter.isActive():
            self.painter.end()

        # 1. Настройка QPrinter (CM -> MM)
        page_size_mm = QSizeF(float(self.page_width * 10), float(self.page_height * 10))
        if QPageLayout is not None and QPageSize is not None:
            page_size = QPageSize(page_size_mm, qt_enum(QPageSize, "Unit", "Millimeter"), "CustomPageSize")
            if self.page_width > self.page_height:
                orientation = qt_enum(QPageLayout, "Orientation", "Landscape")
            else:
                orientation = qt_enum(QPageLayout, "Orientation", "Portrait")

            self.page_layout.setPageSize(page_size)
            self.page_layout.setOrientation(orientation)
            self.printer.setPageLayout(self.page_layout)
            self.printer.setPageOrientation(orientation)
        else:
            self.printer.setPaperSize(page_size_mm, qt_enum(QPrinter, "Unit", "Millimeter"))
            orientation = "Landscape" if self.page_width > self.page_height else "Portrait"
            self.printer.setOrientation(qt_enum(QPrinter, "", orientation))
        self.current_y_cm = self.page_margin_top
        self.painter.begin(self.printer)
        self.painter.scale(self.cm_to_points, self.cm_to_points)

    def newPage(self, height_needed):
        """Проверяет, поместится ли элемент, и начинает новую страницу, если нужно."""
        footer_height = self.q2report._get_footer_height()
        page_end_cm = self.page_height - self.page_margin_bottom

        if self.current_y_cm + height_needed + footer_height > page_end_cm:
            # self.painter.end()
            if footer_height:
                self.q2report._render_footer()
            self.printer.newPage()
            self.current_y_cm = self.page_margin_top
            self.q2report.data["_page_number"] += 1
            self.q2report._render_header()
            self.q2report._render_table_header()
            # self.painter.begin(self.printer)
            # self.painter.scale(self.cm_to_points, self.cm_to_points)

    def save(self):
        super().save()
        if self.painter and self.painter.isActive():
            self.painter.end()

        if self.is_bytes_io:
            with open(self._tmp_path, "rb") as f:
                self.output_file.write(f.read())
            os.remove(self._tmp_path)

    def setFormats(self, style):
        font = QFont(style.get("font-family", self.base_font))

        if font_size := style.get("font-size", "10pt"):
            if isinstance(font_size, str):
                font_size = num(font_size.lower().replace("pt", ""))
            font.setPixelSize(int(int(font_size) * self.printer_resolution / 72))

        if font_weight := style.get("font-weight", ""):
            font.setBold(font_weight == "bold" or num(font_weight) >= 700)

        if font_style := style.get("font-style", ""):
            font.setItalic(font_style == "italic")

        if font_style := style.get("text-decoration", ""):
            font.setUnderline(font_style == "underline")

        css_style = []
        css_style.append(f"color: {style.get('color', 'black')}")

        self.textDoc.setDefaultFont(font)
        self.textDoc.setDefaultStyleSheet("p { %s }" % ";".join(css_style))

        if align := style.get("text-align", "left"):
            if align == "center":
                self.defaultTextOption.setAlignment(qt_enum(Qt, "AlignmentFlag", "AlignCenter"))
            elif align == "right":
                self.defaultTextOption.setAlignment(qt_enum(Qt, "AlignmentFlag", "AlignRight"))
            elif align == "justify":
                self.defaultTextOption.setAlignment(qt_enum(Qt, "AlignmentFlag", "AlignJustify"))
            else:
                self.defaultTextOption.setAlignment(qt_enum(Qt, "AlignmentFlag", "AlignLeft"))
        else:
            self.defaultTextOption.setAlignment(qt_enum(Qt, "AlignmentFlag", "AlignLeft"))
        self.textDoc.setDefaultTextOption(self.defaultTextOption)

        if valign := style.get("vertical-align", "top"):
            if valign == "bottom":
                self.currentVAlign = qt_enum(Qt, "AlignmentFlag", "AlignBottom")
            elif valign == "middle":
                self.currentVAlign = qt_enum(Qt, "AlignmentFlag", "AlignVCenter")
            else:
                self.currentVAlign = qt_enum(Qt, "AlignmentFlag", "AlignTop")
        else:
            self.currentVAlign = qt_enum(Qt, "AlignmentFlag", "AlignTop")

    def draw_cell(self, cell_data, left_cm=0, top_cm=0, width_cm=5, height_cm=5, style=""):
        txt = cell_data.get("data", "")
        txt = reMultiSpaceDelete.sub(" ", txt)
        rect_cm = QRectF(left_cm, top_cm, width_cm, height_cm)
        self.draw_cell_borders(rect_cm, style)
        self.draw_cell_images(rect_cm, cell_data, style)

        if txt != "":  # есть что выводить
            self.setFormats(style)
            p_top, p_right, p_bottom, p_left = parse_padding(style.get("padding", ""))

            rect = QRectF(
                left_cm + p_left, top_cm + p_top, width_cm - p_left - p_right, height_cm - p_top - p_bottom
            )

            # Установка ширины документа (в пикселях)
            self.textDoc.setTextWidth(rect.width() * self.cm_to_points)
            self.textDoc.setHtml(f"<p>{txt}</p>")

            top_offset_cm = 0
            cell_height_cm = rect.height()

            docHeight_cm = self.textDoc.size().height() / self.cm_to_points

            if docHeight_cm < height_cm:
                if self.currentVAlign == qt_enum(Qt, "AlignmentFlag", "AlignVCenter"):
                    top_offset_cm += (cell_height_cm - docHeight_cm) / 2
                elif self.currentVAlign == qt_enum(Qt, "AlignmentFlag", "AlignBottom"):
                    top_offset_cm += cell_height_cm - docHeight_cm

            self.painter.save()
            self.painter.resetTransform()
            self.painter.translate(
                rect.left() * self.cm_to_points,
                rect.top() * self.cm_to_points + top_offset_cm * self.cm_to_points,
            )
            textRect = QRectF(0, 0, rect.width() * self.cm_to_points, rect.height() * self.cm_to_points)
            # self.painter.drawRect(textRect)
            self.textDoc.drawContents(self.painter, textRect)
            self.painter.restore()

    def draw_cell_images(self, rect_cm, cell_data, style):
        rect = QRectF(rect_cm)
        images_list = cell_data.get("images")
        if not images_list:
            return ""
        for x in images_list:
            image_width, image_height, _ = self.prepare_image(x, cell_data.get("width"))
            image_width = float(image_width)
            image_height = float(image_height)
            png_bytes = base64.b64decode(x["image"])
            img = QImage()
            img.loadFromData(png_bytes)
            img = img.scaled(
                int(float(image_width) * self.cm_to_points),
                int(float(image_height) * self.cm_to_points),
                qt_enum(Qt, "AspectRatioMode", "KeepAspectRatio"),
                qt_enum(Qt, "TransformationMode", "SmoothTransformation"),
            )
            cell_width = rect.width()
            cell_height = rect.height()
            rect.setWidth(image_width)
            rect.setHeight(image_height)
            rect.translate(*self.get_image_offset(cell_width, cell_height, image_width, image_height, style))

            self.painter.drawImage(rect, img)

    def draw_cell_borders(self, rect_cm, style):
        if QColor(style.get("background", "white")).name() != "#ffffff":
            self.painter.fillRect(rect_cm, QColor(style.get("background", "white")))

        b_width_str = style.get("border-width", "0cm").lower().replace("cm", "")
        b_width_cm = reSpaces.split(b_width_str)
        b_color = style.get("border-color", "black")

        # Нормализация до 4 значений (top, right, bottom, left)
        b = [float(num(v)) for v in b_width_cm]
        while len(b) < 4:
            b.append(b[0])

        color = QColor(b_color)
        lastPen = self.painter.pen()

        leftPoint = rect_cm.left()
        topPoint = rect_cm.top()
        w = rect_cm.width()
        h = rect_cm.height()

        if b[0] > 0:  # top
            self.painter.setPen(QPen(color, b[0] * self.pen_width))
            delta = (b[0] * self.pen_width) / 2
            leftBorderHalf = (b[3] * self.pen_width) / 2
            rightBorderHalf = (b[1] * self.pen_width) / 2
            self.painter.drawLine(
                QPointF(leftPoint + delta - leftBorderHalf, topPoint),
                QPointF(leftPoint + w - delta + rightBorderHalf, topPoint),
            )

        if b[1] > 0:  # right
            delta = (b[1] * self.pen_width) / 2
            topBorderHalf = (b[0] * self.pen_width) / 2
            bottomBorderHalf = (b[2] * self.pen_width) / 2

            self.painter.setPen(QPen(color, b[1] * self.pen_width))
            self.painter.drawLine(
                QPointF(leftPoint + w, topPoint + delta - topBorderHalf),
                QPointF(leftPoint + w, topPoint + h - delta + bottomBorderHalf),
            )

        if b[2] > 0:  # bottom
            delta = (b[2] * self.pen_width) / 2
            leftBorderHalf = (b[3] * self.pen_width) / 2
            rightBorderHalf = (b[1] * self.pen_width) / 2

            self.painter.setPen(QPen(color, b[2] * self.pen_width))
            self.painter.drawLine(
                QPointF(leftPoint + delta - leftBorderHalf, topPoint + h),
                QPointF(leftPoint + w - delta + rightBorderHalf, topPoint + h),
            )

        if b[3] > 0:  # left
            delta = (b[3] * self.pen_width) / 2
            topBorderHalf = (b[0] * self.pen_width) / 2
            bottomBorderHalf = (b[2] * self.pen_width) / 2

            self.painter.setPen(QPen(color, b[3] * self.pen_width))
            self.painter.drawLine(
                QPointF(leftPoint, topPoint + delta - topBorderHalf),
                QPointF(leftPoint, topPoint + h - delta + bottomBorderHalf),
            )
        self.painter.setPen(lastPen)

    def render_rows_section(self, rows_section, style, outline_level):
        super().render_rows_section(rows_section, style, outline_level)
        spanned_cells_to_skip = {}

        if rows_section["role"] == "footer":
            # print(self.current_y_cm, self.page_margin_bottom)
            self.current_y_cm = self.page_height - self.page_margin_bottom - rows_section["section_height"]
        else:
            self.newPage(rows_section["section_height"])

        for row in range(len(rows_section["heights"])):
            current_x_cm = self.page_margin_left
            row_height_cm = rows_section["row_height"][row]
            for col in range(self._columns_count):
                key = f"{row},{col}"
                if key in spanned_cells_to_skip:
                    current_x_cm += self._cm_columns_widths[col]
                    continue

                cell_data = rows_section.get("cells", {}).get(key, {})
                cell_width_cm = self._cm_columns_widths[col]

                row_span = int_(cell_data.get("rowspan", 1))
                col_span = int_(cell_data.get("colspan", 1))
                cell_style = cell_data.get("style", {})

                final_style = dict(style)
                final_style.update(cell_style)

                if col_span > 1:
                    cell_width_cm = sum(self._cm_columns_widths[col : col + col_span])

                if row_span > 1:
                    actual_row_height_cm = sum(rows_section["row_height"][row + i] for i in range(row_span))
                else:
                    actual_row_height_cm = row_height_cm

                if row_span > 1 or col_span > 1:
                    for tmp_span_row in range(row_span):
                        for tmp_span_col in range(col_span):
                            span_key = f"{tmp_span_row + row},{tmp_span_col + col}"
                            if (tmp_span_row > 0 or tmp_span_col > 0) and span_key != key:
                                spanned_cells_to_skip[span_key] = True

                self.draw_cell(
                    cell_data,
                    float(current_x_cm),
                    float(self.current_y_cm),
                    float(cell_width_cm),
                    float(actual_row_height_cm),
                    final_style,
                )
                # return
                current_x_cm += self._cm_columns_widths[col]

            self.current_y_cm += row_height_cm
