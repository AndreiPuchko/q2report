#    Copyright © 2021 Andrei Puchko
#
#    Licensed under the Apache License, Version 2.0 (the "License");
#    you may not use this file except in compliance with the License.
#    You may obtain a copy of the License at
#
#        http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS,
#    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#    See the License for the specific language governing permissions and
#    limitations under the License.


import os
import importlib
import importlib.util
from q2report.q2utils import num
import sys
import subprocess
from .calc_height import estimate_cell_height_cm
from q2report.q2printer.calc_height import parse_padding
from io import BytesIO
from pathlib import Path

qt_bindings = ("PyQt6", "PySide6", "PyQt5", "PySide2", "PyQt4", "PySide")
qt_binding = next((name for name in qt_bindings if importlib.util.find_spec(name)), None)
qt_installed = qt_binding is not None

if qt_installed:
    qt_core = importlib.import_module(f"{qt_binding}.QtCore")
    qt_gui = importlib.import_module(f"{qt_binding}.QtGui")
    try:
        qt_widgets = importlib.import_module(f"{qt_binding}.QtWidgets")
    except ModuleNotFoundError as error:
        if error.name != f"{qt_binding}.QtWidgets":
            raise
        qt_widgets = qt_gui
    try:
        qt_print_support = importlib.import_module(f"{qt_binding}.QtPrintSupport")
    except ModuleNotFoundError as error:
        if error.name != f"{qt_binding}.QtPrintSupport":
            raise
        qt_print_support = qt_gui

    QTextDocument = qt_gui.QTextDocument
    QFont = qt_gui.QFont
    QImage = qt_gui.QImage
    QPainter = qt_gui.QPainter
    QPen = qt_gui.QPen
    QTextOption = qt_gui.QTextOption
    QApplication = qt_widgets.QApplication
    Qt = qt_core.Qt
    QSizeF = qt_core.QSizeF
    QRectF = qt_core.QRectF
    QPointF = qt_core.QPointF
    QPageLayout = getattr(qt_gui, "QPageLayout", None)
    QPageSize = getattr(qt_gui, "QPageSize", None)
    QPrinter = getattr(qt_print_support, "QPrinter", None)
    QColor = qt_gui.QColor
else:
    qt_core = None
    qt_gui = None
    qt_widgets = None
    qt_print_support = None
    QTextDocument = None
    QFont = None
    QImage = None
    QPainter = None
    QPen = None
    QTextOption = None
    QApplication = None
    Qt = None
    QSizeF = None
    QRectF = None
    QPointF = None
    QPageLayout = None
    QPageSize = None
    QPrinter = None
    QColor = None


_VISITED_FOLDERS = set()


def _cleanup_folder_once(folder: Path, ext: str) -> None:
    ext_lower = ext.lower()
    key = (folder.resolve(), ext_lower)
    if not ext_lower or key in _VISITED_FOLDERS:
        return

    _VISITED_FOLDERS.add(key)
    for item in folder.iterdir():
        if item.is_file() and item.suffix.lower() == ext_lower:
            try:
                item.unlink()
            except OSError:
                pass


def qt_enum(owner, enum_name, member_name):
    return getattr(getattr(owner, enum_name, owner), member_name)


cm = num(96 / num(2.54))


def get_printer(output_file, output_type=None):
    if output_type is None and isinstance(output_file, str):
        output_type = os.path.splitext(output_file)[1].lower().replace(".", "")

    if output_type == "html":
        from q2report.q2printer.q2printer_html import Q2PrinterHtml as _printer
    elif output_type == "xlsx":
        from q2report.q2printer.q2printer_xlsx import Q2PrinterXlsx as _printer
    elif output_type == "docx":
        from q2report.q2printer.q2printer_docx import Q2PrinterDocx as _printer
    elif output_type == "pdf":
        from q2report.q2printer.q2printer_pdf import Q2PrinterPdf as _printer
    else:
        raise BaseException(f"format {output_type} is not supported")
    return _printer(output_file, output_type)


class Q2Printer:
    def __init__(self, output_file, output_type=None):
        self.output_file = self.checkOutputFileName(output_file)
        if output_type is None and isinstance(self.output_file, str):
            output_type = os.path.splitext(output_file)[1]
        self.output_type = output_type.lower().replace(".", "")
        self.xmlImageList = []
        # self._OF = None
        self._columns_count = None
        self._cm_columns_widths = []
        self.q2report = None
        self._qt_app = None
        if qt_installed:
            if QApplication.instance() is None:
                self._qt_app = QApplication([])
            else:
                self._qt_app = QApplication.instance()

    def checkOutputFileName(self, fileName=""):
        if isinstance(fileName, BytesIO):
            return fileName

        path = Path(fileName)
        path.parent.mkdir(parents=True, exist_ok=True)

        if not (is_win := sys.platform == "win32"):
            _cleanup_folder_once(path.parent, path.suffix)

        candidate = path
        co = 0
        while candidate.is_file():
            if is_win:
                try:
                    candidate.unlink()
                    break
                except OSError:
                    pass
            co += 1
            candidate = path.with_name(f"{path.stem}{co:03d}{path.suffix}")

        return str(candidate)

    def open_output_file(self):
        # if not os.path.isdir(os.path.dirname(self.output_file)):
        #     os.mkdir(os.path.dirname(self.output_file))
        # self._OF = open(self.output_file, "w", encoding="utf8")
        pass

    def get_cell_height(self, cell_data):
        if qt_installed:
            padding = cell_data["style"]["padding"].replace("cm", "").split(" ")
            while len(padding) < 4:
                padding += padding

            style = cell_data["style"]
            text_doc = QTextDocument()
            font_size = style.get("font-size", "0")
            if isinstance(font_size, str):
                font_size = num(font_size.replace("pt", ""))
            font = QFont(style.get("font-family", "Arial"), int(font_size))
            font.setHintingPreference(qt_enum(QFont, "HintingPreference", "PreferNoHinting"))
            font.setStyleStrategy(
                qt_enum(QFont, "StyleStrategy", "NoAntialias")
                | qt_enum(QFont, "StyleStrategy", "ForceOutline")
            )
            text_doc.setDefaultFont(font)
            text_doc.setDocumentMargin(0)

            text_doc.setTextWidth(
                float(num(cell_data["width"] - num(padding[1]) - num(padding[3])) * num(cm))
            )

            style = "p {%s}" % ";".join([f"{x}:{style[x]}" for x in style])
            text_doc.setDefaultStyleSheet(style)
            text_doc.setHtml("<p>%s</p>" % cell_data["data"])
            height = round((num(text_doc.size().height()) / cm) + num(padding[0]) + num(padding[2]), 2)
            return height
        else:
            return num(estimate_cell_height_cm(cell_data))

    def get_image_offset(self, cell_width, cell_height, image_width, image_height, style):
        p_top, p_right, p_bottom, p_left = parse_padding(style.get("padding", ""))
        offset_left = 0
        offset_top = 0
        if (text_align := style.get("text-align")) == "right":
            offset_left = cell_width - image_width - p_right
        elif text_align == "center":
            offset_left = (cell_width - image_width + p_left - p_right) / 2
        elif text_align == "left":
            offset_left = p_left

        if (vert_align := style.get("vertical-align")) == "top":
            offset_top = p_top
        elif vert_align == "middle":
            offset_top = (cell_height - image_height + p_top - p_bottom) / 2
        elif vert_align == "bottom":
            offset_top = cell_height - image_height - p_bottom

        return offset_left, offset_top

    def calculate_real_sizes(self, rows_section, style):
        row_count = len(rows_section["heights"])
        spanned_cells = {}
        rows_section["row_height"] = []
        rows_section["min_row_height"] = []
        rows_section["max_row_height"] = []
        rows_section["auto_height_rows"] = []
        for row in range(row_count):
            spltd_heights = str(rows_section["heights"][row]).split("-")
            min_row_height = num(spltd_heights[0])
            max_row_height = num(spltd_heights[1]) if len(spltd_heights) == 2 else 0
            rows_section["min_row_height"].append(min_row_height)
            rows_section["max_row_height"].append(max_row_height)
            rows_section["row_height"].append(0)
            image_height = 0
            for col in range(self._columns_count):
                key = f"{row},{col}"
                cell_data = rows_section.get("cells", {}).get(key, {})

                if not cell_data:
                    continue
                if cell_data.get("colspan", 0) > 1:
                    cell_data["width"] = sum(self._cm_columns_widths[col : col + cell_data["colspan"]])
                else:
                    cell_data["width"] = self._cm_columns_widths[col]
                if cell_data.get("data"):
                    cell_data["data"] = cell_data["data"].replace("\n", "<br>")
                    cell_data["height"] = self.get_cell_height(cell_data)
                    rows_section["row_height"][row] = max(
                        cell_data["height"], rows_section["row_height"][row]
                    )
                    if key in spanned_cells:
                        spanned_cells[key] = cell_data["height"]
                    else:
                        if min_row_height == 0 and max_row_height == 0:
                            if rows_section["row_height"][row] < cell_data["height"]:
                                rows_section["row_height"][row] = cell_data["height"]

                if cell_data.get("rowspan", 0) > 1 or cell_data.get("colspan", 0) > 1:
                    spanned_cells[key] = 0

                # TODO: if background image (how to know?) - do not change height
                for image in cell_data.get("images", []):
                    w, h, i = self.prepare_image(image, cell_data.get("width"))
                    if image["height"] == 0:
                        image["height"] = max(image["height"], rows_section["row_height"][row])
                    if rows_section["row_height"][row] < h:
                        rows_section["row_height"][row] = h
                        image_height = h
            if min_row_height != 0 and rows_section["row_height"][row] < min_row_height:
                rows_section["row_height"][row] = min_row_height
            if max_row_height != 0 and rows_section["row_height"][row] > max_row_height:
                rows_section["row_height"][row] = max_row_height
            ##################
            if min_row_height != 0 and max_row_height == 0:
                rows_section["row_height"][row] = max(min_row_height, rows_section["row_height"][row])
            elif min_row_height == 0 and max_row_height != 0:
                rows_section["row_height"][row] = min(max_row_height, rows_section["row_height"][row])
            elif min_row_height and min_row_height == max_row_height:
                rows_section["row_height"][row] = max_row_height
            ##################
            # if min_row_height == 0 and max_row_height == 0 and rows_section["row_height"][row] == 0:
            if min_row_height == 0 and max_row_height == 0 and image_height == 0:
                rows_section["auto_height_rows"].append(row)

        # calculating height for spanned cells
        rows_section["hidden_rows"] = {i for i, h in enumerate(rows_section["row_height"]) if h == 0}
        for key in spanned_cells:
            start_row = int(key.split(",")[0])
            haha = 0
            for row in range(start_row, start_row + rows_section["cells"][key]["rowspan"]):
                haha += rows_section["row_height"][row] if rows_section["row_height"][row] else num(0)
                if row in rows_section["hidden_rows"]:
                    rows_section["hidden_rows"].remove(row)
            rest = spanned_cells[key] - haha
            for uprow in range(start_row, start_row + rows_section["cells"][key]["rowspan"]):
                if rows_section["row_height"][uprow] != 0:
                    continue
                if rest > rows_section["row_height"][uprow]:
                    if rows_section["max_row_height"][uprow] == 0:
                        rows_section["row_height"][uprow] += rest
                        break
        rows_section["section_height"] = sum(rows_section["row_height"])

    def render_rows_section(self, rows_section, style, outline_level):
        self.calculate_real_sizes(rows_section, style)

    def reset_page(
        self,
        page_width=21.0,
        page_height=29.0,
        page_margin_left=2.0,
        page_margin_top=1.0,
        page_margin_right=1.0,
        page_margin_bottom=1.0,
    ):
        self.page_width = num(page_width)
        self.page_height = num(page_height)
        self.page_margin_left = num(page_margin_left)
        self.page_margin_right = num(page_margin_right)
        self.page_margin_top = num(page_margin_top)
        self.page_margin_bottom = num(page_margin_bottom)
        self._current_width = self.page_width - self.page_margin_left - self.page_margin_right
        self._current_height = self.page_height - self.page_margin_top - self.page_margin_bottom

    def reset_columns(self, widths=[]):
        self._columns_count = len(widths)
        _cm_page_width = self._current_width

        self._cm_columns_widths = [0 for x in range(self._columns_count)]

        _fixed_columns_width = [num(x) if "%" not in x and num(x) != 0 else 0 for x in widths]
        _procent_columns_width = [num(x.replace("%", "").strip()) if "%" in x else 0 for x in widths]
        _float_columns_count = (
            self._columns_count
            - len([x for x in _procent_columns_width if x != 0])
            - len([x for x in _fixed_columns_width if x != 0])
        )
        _procent_width = num((_cm_page_width - num(sum(_fixed_columns_width))) / num(100))

        for x in range(self._columns_count):
            if _fixed_columns_width[x] != 0:
                self._cm_columns_widths[x] = _fixed_columns_width[x]
            else:
                prc = _procent_columns_width[x]
                if prc == 0:
                    prc = (num(100) - sum(_procent_columns_width)) / _float_columns_count
                self._cm_columns_widths[x] = round(_procent_width * prc, 2)
        self._cm_columns_widths = [round(x, 2) for x in self._cm_columns_widths]

    def prepare_image(self, image_dict, col_width):
        # col_width = self._cm_columns_widths[col]
        image = image_dict["image"]
        width = image_dict["width"]
        height = image_dict["height"]
        pixel_width = image_dict["pixel_width"]
        pixel_height = image_dict["pixel_height"]

        if image not in self.xmlImageList:
            self.xmlImageList.append(image)
            imageIndex = len(self.xmlImageList) - 1
        else:
            imageIndex = self.xmlImageList.index(image)
        if height == 0:
            if width == 0:
                width = num(col_width)
            height = width * pixel_height / pixel_width
        elif width == 0 and height != 0:
            width = height * pixel_width / pixel_height

        return width, height, imageIndex

    def save(self):
        # self._OF.close()
        pass

    def show(self):
        if isinstance(self.output_file, (str, bytes, os.PathLike, int)):
            if os.path.isfile(self.output_file):
                if sys.platform == "win32":
                    # os.startfile(os.path.abspath(self.output_file))
                    subprocess.Popen(
                        ["start", "", os.path.abspath(self.output_file)],
                        close_fds=True,
                        shell=True,
                        creationflags=subprocess.DETACHED_PROCESS,
                    )
                # elif sys.platform == 'darwin':
                #     subprocess.Popen(["open", self.output_file], close_fds=True, shell=False)
                else:
                    opener = "open" if sys.platform == "darwin" else "xdg-open"
                    subprocess.Popen([opener, self.output_file], close_fds=True, shell=False)
