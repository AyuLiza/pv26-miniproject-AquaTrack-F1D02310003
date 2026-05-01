from datetime import date
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFrame, QStatusBar,
    QProgressBar, QDateEdit, QSizePolicy, QScrollArea
)
from PySide6.QtCore import Qt, QDate, QTimer, QSize
from PySide6.QtGui import QAction, QFont, QPainter, QColor, QPen, QBrush, QPainterPath, QIcon

from logic.water_controller import WaterController
from ui.dialog_entri import DialogEntri
from ui.dialog_target import DialogTarget

NAMA = "Ayu Liza Putri Wiwaha"
NIM  = "F1D02310003"


# Water drop widget
class WaterDropWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pct = 0
        self.setFixedSize(85, 105)
        # Biar background transparant, cuma tetesannya saja.
        self.setAttribute(Qt.WA_TranslucentBackground)

    def set_percent(self, pct: int):
        self._pct = max(0, min(100, pct))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        pad = 6

        path = QPainterPath()
        cx = w / 2
        # Bentuk outline tetesan pakai Bezier.
        path.moveTo(cx, pad)
        path.cubicTo(cx - 2, pad + (h * 0.25),
                     pad, h * 0.45,
                     pad, h * 0.62)
        path.cubicTo(pad, h - pad * 1.5,
                     w - pad, h - pad * 1.5,
                     w - pad, h * 0.62)
        path.cubicTo(w - pad, h * 0.45,
                     cx + 2, pad + (h * 0.25),
                     cx, pad)
        path.closeSubpath()

        p.setPen(QPen(QColor("#C8E0D4"), 1.5))
        p.setBrush(QBrush(QColor("#EEF9F3")))
        p.drawPath(path)

        if self._pct > 0:
            # Isi tetesan sesuai persentasenya.
            fill_h = (h - pad * 2) * (self._pct / 100)
            fill_y = h - pad - fill_h

            p.save()
            p.setClipPath(path)

            fill_color = QColor("#5BBF82") if self._pct >= 100 else \
                         QColor("#6ECF96") if self._pct >= 50 else \
                         QColor("#A8DCC0")
            p.setBrush(QBrush(fill_color))
            p.setPen(Qt.NoPen)
            p.drawRect(int(0), int(fill_y), int(w), int(fill_h + 4))
            p.restore()

        p.setPen(QColor("#2C5F3F"))
        font = QFont("Segoe UI", 12, QFont.Bold)
        font.setStyleStrategy(QFont.PreferAntialias)
        p.setFont(font)
        p.drawText(self.rect(), Qt.AlignCenter, f"{self._pct}%")

        p.end()


# Widget mini bar chart 7 hari 
class MiniBarChart(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = []
        self.setMinimumHeight(140)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def set_data(self, data: list, target: int):
        self._data = data
        self._target = target if target else 2000
        self.update()

    def paintEvent(self, event):
        if not self._data:
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        n = len(self._data)
        row_h = h / n
        bar_h = min(8, row_h * 0.35)
        pad_l = 44
        pad_r = 46
        bar_w = w - pad_l - pad_r - 8

        font_small = QFont("Segoe UI", 9)
        p.setFont(font_small)

        for i, entry in enumerate(self._data):
            y_center = (i + 0.5) * row_h

            tgl_str  = str(entry.get("tanggal", ""))[-5:].replace("-", "/")
            total    = entry.get("total", 0)
            ratio    = min(total / self._target, 1.0) if self._target else 0

            # Tanggal di kiri tiap baris.
            p.setPen(QColor("#9EC4B0"))
            p.drawText(0, int(y_center - 8), pad_l - 4, 16,
                       Qt.AlignRight | Qt.AlignVCenter, tgl_str)

            track_x = pad_l
            track_y = int(y_center - bar_h / 2)
            track_r = QPainterPath()
            track_r.addRoundedRect(track_x, track_y, bar_w, bar_h, bar_h/2, bar_h/2)
            # Gambar track kosong buat batang.
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor("#EAF5EF")))
            p.drawPath(track_r)

            fill_w = bar_w * ratio
            if fill_w > 0:
                fill_color = QColor("#3A9660") if ratio >= 1.0 else \
                             QColor("#5BBF82") if ratio >= 0.7 else \
                             QColor("#A8DCC0")
                fill_r = QPainterPath()
                fill_r.addRoundedRect(track_x, track_y, fill_w, bar_h, bar_h/2, bar_h/2)
                # Gambar bagian yang terisi dari batang.
                p.setBrush(QBrush(fill_color))
                p.drawPath(fill_r)

            p.setPen(QColor("#AACEBB"))
            p.drawText(int(track_x + bar_w + 6), int(y_center - 8),
                       pad_r - 2, 16,
                       Qt.AlignLeft | Qt.AlignVCenter,
                       f"{total}")

        p.end()


# Main Window 
class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.controller = WaterController()
        self.setWindowTitle("AquaTrack - Water Intake Tracker")
        self.setWindowIcon(QIcon("assets/drink.png"))
        self.setMinimumSize(1100, 700)
        self.resize(1200, 760)
        self.setObjectName("MainWindow")
        self._build_menubar()
        self._build_ui()
        self._build_statusbar()
        self._refresh_semua()
        timer = QTimer(self)
        timer.timeout.connect(self._refresh_semua)
        timer.start(60_000)
        # Auto refresh tiap menit kalau ada yang berubah.

    # Menu 
    def _build_menubar(self):
        mb = self.menuBar()

        mf = mb.addMenu("File")
        a = QAction("Lihat Riwayat", self); a.triggered.connect(self._info_riwayat); mf.addAction(a)
        mf.addSeparator()
        a2 = QAction("Keluar", self); a2.triggered.connect(self.close); mf.addAction(a2)

        ms = mb.addMenu("Pengaturan")
        a3 = QAction("Atur Target Harian", self); a3.triggered.connect(self._dialog_target); ms.addAction(a3)

        mt = mb.addMenu("Tentang")
        a4 = QAction("Tentang Aplikasi", self); a4.triggered.connect(self._show_about); mt.addAction(a4)

    # Root UI
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        rl = QVBoxLayout(root)
        rl.setSpacing(0)
        rl.setContentsMargins(0, 0, 0, 0)

        rl.addWidget(self._make_header())

        body = QWidget()
        body.setObjectName("Body")
        bl = QHBoxLayout(body)
        bl.setContentsMargins(28, 24, 28, 20)
        bl.setSpacing(24)
        bl.addWidget(self._make_left(),  stretch=35)
        bl.addWidget(self._make_right(), stretch=65)
        rl.addWidget(body, stretch=1)

    # Header 
    def _make_header(self) -> QWidget:
        h = QWidget()
        h.setObjectName("Header")
        h.setFixedHeight(88)
        h.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        hl = QHBoxLayout(h)
        hl.setContentsMargins(32, 10, 32, 10)
        hl.setSpacing(0)

        brand = QWidget()
        brand.setObjectName("BrandBox")
        bl = QVBoxLayout(brand)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(4)
        title = QLabel("AquaTrack")
        title.setObjectName("AppTitle")
        sub = QLabel("Water Intake Tracker")
        sub.setObjectName("AppSubtitle")
        bl.addWidget(title)
        bl.addWidget(sub)

        id_box = QFrame()
        id_box.setObjectName("IdBox")
        id_l = QHBoxLayout(id_box)
        id_l.setContentsMargins(18, 10, 18, 10)
        id_l.setSpacing(12)

        dot = QFrame()
        dot.setObjectName("IdDot")
        dot.setFixedSize(7, 7)

        lbl_nama = QLabel(NAMA)
        lbl_nama.setObjectName("IdNama")
        sep = QLabel("|")
        sep.setObjectName("IdSep")
        lbl_nim = QLabel(NIM)
        lbl_nim.setObjectName("IdNim")

        id_l.addWidget(dot)
        id_l.addWidget(lbl_nama)
        id_l.addWidget(sep)
        id_l.addWidget(lbl_nim)

        hl.addWidget(brand)
        hl.addStretch()
        hl.addWidget(id_box)
        return h

    # Panel Kiri 
    def _make_left(self) -> QWidget:
        p = QWidget()
        p.setObjectName("LeftPanel")
        l = QVBoxLayout(p)
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(12)

        # Kartu Progress 
        card = QFrame()
        card.setObjectName("CardProgress")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(28, 24, 28, 24)
        cl.setSpacing(0)

        self.lbl_tanggal = QLabel(date.today().strftime("%A, %d %B %Y").upper())
        self.lbl_tanggal.setObjectName("CardDate")
        self.lbl_tanggal.setAlignment(Qt.AlignCenter)
        cl.addWidget(self.lbl_tanggal)
        cl.addSpacing(18)

        drop_row = QHBoxLayout()
        drop_row.setAlignment(Qt.AlignCenter)
        self.drop_widget = WaterDropWidget()
        drop_row.addWidget(self.drop_widget)
        cl.addLayout(drop_row)
        cl.addSpacing(24)

        self.lbl_target_info = QLabel("dari target 2000 ml")
        self.lbl_target_info.setObjectName("CardTarget")
        self.lbl_target_info.setAlignment(Qt.AlignCenter)
        cl.addWidget(self.lbl_target_info)
        cl.addSpacing(16)

        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("WaterProgress")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)
        cl.addWidget(self.progress_bar)
        cl.addSpacing(10)

        foot_row = QHBoxLayout()
        self.lbl_persen = QLabel("0%")
        self.lbl_persen.setObjectName("CardPersen")
        self.lbl_status = QLabel("Yuk mulai minum!")
        self.lbl_status.setObjectName("CardStatus")
        self.lbl_status.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        foot_row.addWidget(self.lbl_persen)
        foot_row.addStretch()
        foot_row.addWidget(self.lbl_status)
        cl.addLayout(foot_row)

        l.addWidget(card)

        # Tombol 
        btn_catat = QPushButton("+ Catat Minum")
        btn_catat.setObjectName("BtnPrimary")
        btn_catat.setCursor(Qt.PointingHandCursor)
        btn_catat.setFixedHeight(44)
        btn_catat.clicked.connect(self._dialog_tambah)
        l.addWidget(btn_catat)

        btn_target = QPushButton("Atur Target Harian")
        btn_target.setObjectName("BtnOutline")
        btn_target.setCursor(Qt.PointingHandCursor)
        btn_target.setFixedHeight(38)
        btn_target.clicked.connect(self._dialog_target)
        l.addWidget(btn_target)

        # Box Riwayat 7 Hari 
        box = QFrame()
        box.setObjectName("Box7Hari")
        bl2 = QVBoxLayout(box)
        bl2.setContentsMargins(16, 14, 16, 14)
        bl2.setSpacing(8)

        lbl_r = QLabel("Riwayat 7 Hari")
        lbl_r.setObjectName("BoxTitle")
        bl2.addWidget(lbl_r)

        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setObjectName("BoxDivider")
        bl2.addWidget(div)

        self.bar_chart = MiniBarChart()
        self.bar_chart.setMinimumHeight(130)
        bl2.addWidget(self.bar_chart)

        l.addWidget(box)
        l.addStretch()
        return p

    # Panel Kanan 
    def _make_right(self) -> QWidget:
        p = QWidget()
        p.setObjectName("RightPanel")
        l = QVBoxLayout(p)
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(12)

        top_row = QHBoxLayout()
        lbl_log = QLabel("Log Minum")
        lbl_log.setObjectName("PanelTitle")
        self.lbl_jumlah_entri = QLabel("")
        self.lbl_jumlah_entri.setObjectName("PanelSubInfo")
        self.lbl_jumlah_entri.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        top_row.addWidget(lbl_log)
        top_row.addStretch()
        top_row.addWidget(self.lbl_jumlah_entri)
        l.addLayout(top_row)

        filter_box = QFrame()
        filter_box.setObjectName("FilterBox")
        fl = QHBoxLayout(filter_box)
        fl.setContentsMargins(16, 10, 16, 10)
        fl.setSpacing(10)

        lbl_f = QLabel("Tampilkan tanggal:")
        lbl_f.setObjectName("FilterLabel")

        self.date_filter = QDateEdit()
        self.date_filter.setCalendarPopup(True)
        self.date_filter.setDate(QDate.currentDate())
        self.date_filter.setObjectName("DateFilter")
        self.date_filter.setFixedWidth(140)
        self.date_filter.setFixedHeight(32)
        self.date_filter.dateChanged.connect(self._refresh_tabel)

        btn_today = QPushButton("Hari Ini")
        btn_today.setObjectName("BtnToday")
        btn_today.setCursor(Qt.PointingHandCursor)
        btn_today.setFixedHeight(32)
        btn_today.clicked.connect(lambda: self.date_filter.setDate(QDate.currentDate()))

        self.lbl_total_filter = QLabel("")
        self.lbl_total_filter.setObjectName("FilterTotal")
        self.lbl_total_filter.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        fl.addWidget(lbl_f)
        fl.addWidget(self.date_filter)
        fl.addWidget(btn_today)
        fl.addStretch()
        fl.addWidget(self.lbl_total_filter)
        l.addWidget(filter_box)

        self.tabel = QTableWidget()
        self.tabel.setObjectName("TabelLog")
        self.tabel.setColumnCount(6)
        self.tabel.setHorizontalHeaderLabels(
            ["Waktu", "Jumlah (ml)", "Jenis", "Suhu", "Catatan", "ID"])
        self.tabel.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabel.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.tabel.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.tabel.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.tabel.setColumnHidden(5, True)
        self.tabel.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabel.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabel.setAlternatingRowColors(True)
        self.tabel.verticalHeader().setVisible(False)
        self.tabel.setShowGrid(False)
        self.tabel.setFocusPolicy(Qt.NoFocus)
        self.tabel.verticalHeader().setDefaultSectionSize(44)
        l.addWidget(self.tabel, stretch=1)

        aksi = QFrame()
        aksi.setObjectName("AksiBox")
        al = QHBoxLayout(aksi)
        al.setContentsMargins(0, 6, 0, 0)
        al.setSpacing(10)

        self.btn_edit = QPushButton("Edit")
        self.btn_edit.setObjectName("BtnEdit")
        self.btn_edit.setCursor(Qt.PointingHandCursor)
        self.btn_edit.setFixedHeight(36)
        self.btn_edit.setFixedWidth(100)
        self.btn_edit.clicked.connect(self._dialog_edit)

        self.btn_hapus = QPushButton("Hapus")
        self.btn_hapus.setObjectName("BtnHapus")
        self.btn_hapus.setCursor(Qt.PointingHandCursor)
        self.btn_hapus.setFixedHeight(36)
        self.btn_hapus.setFixedWidth(100)
        self.btn_hapus.clicked.connect(self._hapus_entri)

        self.btn_hapus_semua = QPushButton("Hapus Semua Hari Ini")
        self.btn_hapus_semua.setObjectName("BtnDanger")
        self.btn_hapus_semua.setCursor(Qt.PointingHandCursor)
        self.btn_hapus_semua.setFixedHeight(36)
        self.btn_hapus_semua.clicked.connect(self._hapus_semua_hari_ini)

        al.addWidget(self.btn_edit)
        al.addWidget(self.btn_hapus)
        al.addStretch()
        al.addWidget(self.btn_hapus_semua)
        l.addWidget(aksi)

        return p

    # Status Bar 
    def _build_statusbar(self):
        sb = QStatusBar()
        sb.setObjectName("StatusBar")
        lbl = QLabel(f"AquaTrack   |   {NAMA}   |   {NIM}")
        lbl.setObjectName("StatusLabel")
        sb.addWidget(lbl)
        self.setStatusBar(sb)

    # Refresh 
    def _refresh_semua(self):
        self._refresh_progress()
        self._refresh_tabel()
        self._refresh_7hari()

    def _refresh_progress(self):
        prog = self.controller.get_progress_hari_ini()
        total = prog["total"]
        target = prog["target"]
        persen = prog["persen"]
        # Update progress card dan statusnya.

        self.drop_widget.set_percent(persen)
        self.lbl_target_info.setText(f"dari target {target} ml")
        self.progress_bar.setValue(persen)
        self.lbl_persen.setText(f"{total} ml")

        clean = "".join(c for c in prog["status"] if ord(c) < 128).strip()
        self.lbl_status.setText(clean)

        level = "full" if persen >= 100 else "half" if persen >= 50 else "low"
        self.progress_bar.setProperty("level", level)
        self.progress_bar.style().unpolish(self.progress_bar)
        self.progress_bar.style().polish(self.progress_bar)

    def _refresh_tabel(self):
        tanggal = self.date_filter.date().toString("yyyy-MM-dd")
        data = self.controller.get_log_by_tanggal(tanggal)
        self.tabel.setRowCount(0)
        # Reload tabel buat tanggal yang dipilih.

        total_filter = 0
        for rd in data:
            r = self.tabel.rowCount()
            self.tabel.insertRow(r)
            total_filter += rd.get("jumlah_ml", 0)

            values = [
                rd["waktu"],
                str(rd["jumlah_ml"]),
                rd["jenis_minum"],
                rd["suhu"],
                rd.get("catatan", "") or "",
                str(rd["id"]),
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)

                if col == 2:
                    item.setForeground(QColor("#3A7A56"))
                elif col == 3:
                    item.setForeground(QColor("#4060A8"))

                self.tabel.setItem(r, col, item)

        count = len(data)
        self.lbl_jumlah_entri.setText(
            f"{count} entri" if count else "Belum ada entri")
        self.lbl_total_filter.setText(
            f"Total:  {total_filter} ml" if total_filter else "")

    def _refresh_7hari(self):
        data   = self.controller.get_riwayat_7_hari()
        target = self.controller.get_target_hari_ini()
        if not data:
            self.bar_chart.set_data([], target)
            return
        self.bar_chart.set_data(data, target)

    # CRUD 
    def _dialog_tambah(self):
        # Buka dialog input, simpan kalau OK.
        dlg = DialogEntri(self)
        if dlg.exec():
            d = dlg.get_data()
            h = self.controller.tambah_entri(**d)
            if h["sukses"]:
                self._refresh_semua()
                self.statusBar().showMessage(h["pesan"], 3000)
            else:
                QMessageBox.warning(self, "Gagal", h["pesan"])

    def _dialog_edit(self):
        row = self.tabel.currentRow()
        if row < 0:
            QMessageBox.information(self, "Info", "Pilih baris yang ingin diedit.")
            return
        data = {
            "id":         int(self.tabel.item(row, 5).text()),
            "tanggal":    self.date_filter.date().toString("yyyy-MM-dd"),
            "waktu":      self.tabel.item(row, 0).text(),
            "jumlah_ml":  int(self.tabel.item(row, 1).text()),
            "jenis_minum": self.tabel.item(row, 2).text(),
            "suhu":       self.tabel.item(row, 3).text(),
            "catatan":    self.tabel.item(row, 4).text(),
        }
        dlg = DialogEntri(self, data=data)
        if dlg.exec():
            d = dlg.get_data()
            h = self.controller.update_entri(log_id=data["id"], **d)
            if h["sukses"]:
                self._refresh_semua()
                self.statusBar().showMessage(h["pesan"], 3000)
            else:
                QMessageBox.warning(self, "Gagal", h["pesan"])

    def _hapus_entri(self):
        row = self.tabel.currentRow()
        if row < 0:
            QMessageBox.information(self, "Info", "Pilih baris yang ingin dihapus.")
            return
        if QMessageBox.question(
            self, "Konfirmasi Hapus",
            f"Hapus entri pukul {self.tabel.item(row, 0).text()} "
            f"({self.tabel.item(row, 1).text()} ml)?",
            QMessageBox.Yes | QMessageBox.No
        ) == QMessageBox.Yes:
            self.controller.hapus_entri(int(self.tabel.item(row, 5).text()))
            self._refresh_semua()
            self.statusBar().showMessage("Entri berhasil dihapus.", 3000)

    def _hapus_semua_hari_ini(self):
        if QMessageBox.question(
            self, "Konfirmasi",
            "Hapus semua data minum hari ini?",
            QMessageBox.Yes | QMessageBox.No
        ) == QMessageBox.Yes:
            self.controller.hapus_semua_hari_ini()
            self._refresh_semua()
            self.statusBar().showMessage("Semua data hari ini dihapus.", 3000)

    def _dialog_target(self):
        dlg = DialogTarget(self, self.controller.get_target_hari_ini())
        if dlg.exec():
            h = self.controller.set_target(dlg.get_target())
            if h["sukses"]:
                self._refresh_semua()
                self.statusBar().showMessage(h["pesan"], 3000)
            else:
                QMessageBox.warning(self, "Gagal", h["pesan"])

    def _info_riwayat(self):
        QMessageBox.information(
            self, "Riwayat",
            "Gunakan filter tanggal di panel kanan untuk melihat riwayat hari tertentu.")

    def _show_about(self):
        QMessageBox.about(
            self,
            "Tentang AquaTrack",
            f"""
            <h3>AquaTrack</h3>

            <p>
            AquaTrack adalah aplikasi untuk mencatat dan memantau asupan air minum harian.
            Aplikasi ini membantu pengguna:
            </p>

            <ul>
                <li>Mencatat jumlah air yang diminum setiap hari</li>
                <li>Memantau progres hidrasi harian</li>
                <li>Membantu menjaga kebiasaan minum air yang sehat</li>
            </ul>

            <hr>

            <p style="font-size:10pt;">
            © {NAMA} ({NIM})
            </p>
            """
        )