from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QSpinBox, QComboBox, QTextEdit,
    QPushButton, QTimeEdit, QDateEdit, QFrame
)
from PySide6.QtCore import Qt, QTime, QDate
from PySide6.QtGui import QIcon

class DialogEntri(QDialog):

    def __init__(self, parent=None, data: dict = None):
        super().__init__(parent)
        self.data = data
        self.setWindowTitle("Edit Entri" if data else "Catat Minum")
        self.setWindowIcon(QIcon("assets/drop.png"))
        self.setMinimumWidth(400)
        self.setObjectName("DialogEntri")
        self._build_ui()
        if data:
            self._isi_data(data)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(18)
        layout.setContentsMargins(28, 24, 28, 22)

        # judul dialog
        judul = QLabel("Edit Entri" if self.data else "Catat Minum")
        judul.setObjectName("DialogJudul")
        judul.setAlignment(Qt.AlignLeft)
        layout.addWidget(judul)

        # garis pemisah
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setObjectName("Separator")
        layout.addWidget(sep)

        # bagian form input
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

        # tanggal minum
        self.input_tanggal = QDateEdit()
        self.input_tanggal.setCalendarPopup(True)
        self.input_tanggal.setDate(QDate.currentDate())
        self.input_tanggal.setObjectName("InputField")
        form.addRow("Tanggal", self.input_tanggal)

        # waktu minum
        self.input_waktu = QTimeEdit()
        self.input_waktu.setTime(QTime.currentTime())
        self.input_waktu.setObjectName("InputField")
        form.addRow("Waktu", self.input_waktu)

        # jumlah air (ml)
        self.input_jumlah = QSpinBox()
        self.input_jumlah.setRange(50, 5000)
        self.input_jumlah.setSingleStep(50)
        self.input_jumlah.setValue(250)
        self.input_jumlah.setSuffix("  ml")
        self.input_jumlah.setObjectName("InputField")
        form.addRow("Jumlah", self.input_jumlah)

        # jenis minuman
        self.input_jenis = QComboBox()
        self.input_jenis.addItems([
            "Air Putih", "Jus Buah",
            "Teh", "Kopi", "Susu", "Lainnya"
        ])
        self.input_jenis.setObjectName("InputCombo")
        form.addRow("Jenis", self.input_jenis)

        # suhu minuman
        self.input_suhu = QComboBox()
        self.input_suhu.addItems(["Normal", "Dingin", "Hangat", "Panas"])
        self.input_suhu.setObjectName("InputCombo")
        form.addRow("Suhu", self.input_suhu)

        # catatan tambahan
        self.input_catatan = QTextEdit()
        self.input_catatan.setPlaceholderText("Catatan tambahan (opsional)...")
        self.input_catatan.setMaximumHeight(72)
        self.input_catatan.setObjectName("InputTextarea")
        form.addRow("Catatan", self.input_catatan)

        layout.addLayout(form)

        # tombol pilihan cepat jumlah
        lbl_cepat = QLabel("Pilih cepat:")
        lbl_cepat.setObjectName("LabelKecil")
        layout.addWidget(lbl_cepat)

        row_cepat = QHBoxLayout()
        row_cepat.setSpacing(8)
        for ml in [150, 250, 350, 500, 600]:
            btn = QPushButton(f"{ml} ml")
            btn.setObjectName("BtnCepat")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, v=ml: self.input_jumlah.setValue(v))
            row_cepat.addWidget(btn)
        layout.addLayout(row_cepat)

        # garis pemisah bawah
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setObjectName("Separator")
        layout.addWidget(sep2)

        # tombol aksi
        row_btn = QHBoxLayout()
        row_btn.setSpacing(10)

        self.btn_batal = QPushButton("Batal")
        self.btn_batal.setObjectName("BtnBatal")
        self.btn_batal.setCursor(Qt.PointingHandCursor)
        self.btn_batal.clicked.connect(self.reject)

        self.btn_simpan = QPushButton("Simpan")
        self.btn_simpan.setObjectName("BtnSimpan")
        self.btn_simpan.setCursor(Qt.PointingHandCursor)
        self.btn_simpan.clicked.connect(self.accept)

        row_btn.addStretch()
        row_btn.addWidget(self.btn_batal)
        row_btn.addWidget(self.btn_simpan)
        layout.addLayout(row_btn)

    # isi data kalau mode edit
    def _isi_data(self, data: dict):
        parts = data["tanggal"].split("-")
        if len(parts) == 3:
            self.input_tanggal.setDate(QDate(int(parts[0]), int(parts[1]), int(parts[2])))

        t_parts = data["waktu"].split(":")
        if len(t_parts) >= 2:
            self.input_waktu.setTime(QTime(int(t_parts[0]), int(t_parts[1])))

        self.input_jumlah.setValue(data.get("jumlah_ml", 250))

        idx = self.input_jenis.findText(data.get("jenis_minum", "Air Putih"))
        if idx >= 0:
            self.input_jenis.setCurrentIndex(idx)

        suhu_raw = data.get("suhu", "Normal").split()[0]
        idx_s = self.input_suhu.findText(suhu_raw)
        if idx_s >= 0:
            self.input_suhu.setCurrentIndex(idx_s)

        self.input_catatan.setPlainText(data.get("catatan", "") or "")

    # ambil data dari form
    def get_data(self) -> dict:
        return {
            "tanggal":    self.input_tanggal.date().toString("yyyy-MM-dd"),
            "waktu":      self.input_waktu.time().toString("HH:mm"),
            "jumlah_ml":  self.input_jumlah.value(),
            "jenis_minum": self.input_jenis.currentText(),
            "suhu":       self.input_suhu.currentText(),
            "catatan":    self.input_catatan.toPlainText().strip()
        }