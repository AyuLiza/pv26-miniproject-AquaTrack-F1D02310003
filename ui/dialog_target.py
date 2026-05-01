from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QSpinBox, QPushButton, QSlider, QFrame, QWidget
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon


class DialogTarget(QDialog):

    def __init__(self, parent=None, target_saat_ini: int = 2000):
        super().__init__(parent)
        self.setWindowTitle("Atur Target Harian")
        self.setWindowIcon(QIcon("assets/goals.png"))
        self.setMinimumWidth(420)
        self.setObjectName("DialogTarget")
        self.target_saat_ini = target_saat_ini
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # bagian atas (hero / header)
        hero = QWidget()
        hero.setObjectName("TargetHero")
        hero.setFixedHeight(110)
        hero_l = QVBoxLayout(hero)
        hero_l.setContentsMargins(28, 20, 28, 16)
        hero_l.setSpacing(4)

        judul = QLabel("Target Minum Harian")
        judul.setObjectName("DialogJudul")

        sub = QLabel("Tentukan berapa banyak air yang ingin kamu minum hari ini")
        sub.setObjectName("TargetHeroSub")
        sub.setWordWrap(True)

        hero_l.addWidget(judul)
        hero_l.addWidget(sub)
        layout.addWidget(hero)

        # garis pembatas
        div0 = QFrame()
        div0.setFrameShape(QFrame.HLine)
        div0.setObjectName("Separator")
        layout.addWidget(div0)

        # area isi utama
        content = QWidget()
        content.setObjectName("TargetContent")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(28, 20, 28, 8)
        cl.setSpacing(14)

        # info rekomendasi
        info = QLabel("WHO merekomendasikan minimal 2000 ml (2 liter) per hari.")
        info.setObjectName("LabelInfo")
        info.setWordWrap(True)
        cl.addWidget(info)

        cl.addSpacing(4)

        # input target (spinbox + badge persen)
        row_spin = QHBoxLayout()
        row_spin.setSpacing(12)

        lbl_target = QLabel("Target")
        lbl_target.setObjectName("LabelForm")
        lbl_target.setFixedWidth(54)

        self.spin_target = QSpinBox()
        self.spin_target.setRange(500, 10000)
        self.spin_target.setSingleStep(100)
        self.spin_target.setValue(self.target_saat_ini)
        self.spin_target.setSuffix("  ml")
        self.spin_target.setObjectName("InputField")
        self.spin_target.setFixedHeight(42)

        # label persen dari standar WHO
        self.lbl_badge = QLabel(self._persen_label(self.target_saat_ini))
        self.lbl_badge.setObjectName("TargetBadge")
        self.lbl_badge.setAlignment(Qt.AlignCenter)
        self.lbl_badge.setFixedWidth(68)
        self.lbl_badge.setFixedHeight(42)

        row_spin.addWidget(lbl_target)
        row_spin.addWidget(self.spin_target, stretch=1)
        row_spin.addWidget(self.lbl_badge)
        cl.addLayout(row_spin)

        # slider buat atur target lebih cepat
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(500, 10000)
        self.slider.setSingleStep(100)
        self.slider.setValue(self.target_saat_ini)
        self.slider.setObjectName("TargetSlider")
        self.slider.setFixedHeight(28)
        cl.addWidget(self.slider)

        # label min & max slider
        row_minmax = QHBoxLayout()
        lbl_min = QLabel("500 ml")
        lbl_min.setObjectName("LabelKecil")
        lbl_max = QLabel("10.000 ml")
        lbl_max.setObjectName("LabelKecil")
        lbl_max.setAlignment(Qt.AlignRight)
        row_minmax.addWidget(lbl_min)
        row_minmax.addStretch()
        row_minmax.addWidget(lbl_max)
        cl.addLayout(row_minmax)

        cl.addSpacing(4)

        # garis pemisah
        div1 = QFrame()
        div1.setFrameShape(QFrame.HLine)
        div1.setObjectName("Separator")
        cl.addWidget(div1)

        # preset cepat (biar ga perlu input manual)
        lbl_preset = QLabel("Preset cepat")
        lbl_preset.setObjectName("LabelKecil")
        cl.addWidget(lbl_preset)

        row_preset = QHBoxLayout()
        row_preset.setSpacing(8)

        self._preset_btns = []
        for label, val in [("1.5 L", 1500), ("2 L", 2000), ("2.5 L", 2500), ("3 L", 3000)]:
            btn = QPushButton(label)
            btn.setObjectName("BtnCepat")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(36)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, v=val, b=btn: self._pilih_preset(v, b))
            row_preset.addWidget(btn)
            self._preset_btns.append((btn, val))
        cl.addLayout(row_preset)

        # tandai preset kalau sesuai nilai awal
        self._sync_preset_highlight(self.target_saat_ini)

        layout.addWidget(content)

        # garis pembatas bawah
        div2 = QFrame()
        div2.setFrameShape(QFrame.HLine)
        div2.setObjectName("Separator")
        layout.addWidget(div2)

        # tombol aksi
        btn_area = QWidget()
        btn_area.setObjectName("TargetBtnArea")
        bl = QHBoxLayout(btn_area)
        bl.setContentsMargins(28, 14, 28, 18)
        bl.setSpacing(10)

        btn_batal = QPushButton("Batal")
        btn_batal.setObjectName("BtnBatal")
        btn_batal.setCursor(Qt.PointingHandCursor)
        btn_batal.setFixedHeight(42)
        btn_batal.clicked.connect(self.reject)

        btn_simpan = QPushButton("Simpan Target")
        btn_simpan.setObjectName("BtnSimpan")
        btn_simpan.setCursor(Qt.PointingHandCursor)
        btn_simpan.setFixedHeight(42)
        btn_simpan.clicked.connect(self.accept)

        bl.addStretch()
        bl.addWidget(btn_batal)
        bl.addWidget(btn_simpan)
        layout.addWidget(btn_area)

        # koneksi slider & spin biar sinkron
        self.slider.valueChanged.connect(self._on_slider)
        self.spin_target.valueChanged.connect(self._on_spin)

    # hitung persen dari standar 2000 ml
    def _persen_label(self, val: int) -> str:
        pct = round((val / 2000) * 100)
        return f"{pct}%\nWHO"

    # kalau slider digeser
    def _on_slider(self, val: int):
        self.spin_target.blockSignals(True)
        self.spin_target.setValue(val)
        self.spin_target.blockSignals(False)
        self.lbl_badge.setText(self._persen_label(val))
        self._sync_preset_highlight(val)

    # kalau spinbox diubah
    def _on_spin(self, val: int):
        self.slider.blockSignals(True)
        self.slider.setValue(val)
        self.slider.blockSignals(False)
        self.lbl_badge.setText(self._persen_label(val))
        self._sync_preset_highlight(val)

    # klik preset
    def _pilih_preset(self, val: int, clicked_btn: QPushButton):
        self.spin_target.setValue(val)

    # highlight preset yang aktif
    def _sync_preset_highlight(self, val: int):
        for btn, bval in self._preset_btns:
            btn.setChecked(bval == val)

    # ambil nilai target
    def get_target(self) -> int:
        return self.spin_target.value()