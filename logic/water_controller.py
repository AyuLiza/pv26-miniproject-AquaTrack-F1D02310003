from datetime import date
from database import database as db


class WaterController:

    def __init__(self):
        # Pastikan tabel sudah ada saat aplikasi dijalankan
        db.initialize_db()

    # CREATE (tambah data)
    def tambah_entri(self, waktu: str, jumlah_ml: int, jenis_minum: str,
                     catatan: str, suhu: str, tanggal: str = None) -> dict:
        # Tambah data minum baru (default tanggal = hari ini)
        if not tanggal:
            tanggal = str(date.today())

        # Validasi input
        if jumlah_ml <= 0:
            return {"sukses": False, "pesan": "Jumlah ml harus lebih dari 0."}
        if jumlah_ml > 5000:
            return {"sukses": False, "pesan": "Jumlah ml terlalu besar (maks 5000 ml)."}
        if not jenis_minum:
            return {"sukses": False, "pesan": "Jenis minuman harus dipilih."}

        new_id = db.tambah_log(tanggal, waktu, jumlah_ml, jenis_minum, catatan, suhu)

        return {
            "sukses": True,
            "pesan": f"Berhasil mencatat {jumlah_ml} ml {jenis_minum}.",
            "id": new_id
        }

    def set_target(self, target_ml: int, tanggal: str = None):
        # Set target minum harian
        if not tanggal:
            tanggal = str(date.today())

        if target_ml < 500 or target_ml > 10000:
            return {"sukses": False, "pesan": "Target harus antara 500 - 10000 ml."}

        db.set_target_harian(tanggal, target_ml)

        return {"sukses": True, "pesan": f"Target {target_ml} ml berhasil disimpan."}

    # READ (ambil data)
    def get_log_hari_ini(self) -> list:
        # Ambil semua data hari ini
        return db.get_log_by_tanggal(str(date.today()))

    def get_semua_log(self) -> list:
        # Ambil semua riwayat
        return db.get_semua_log()

    def get_log_by_tanggal(self, tanggal: str) -> list:
        # Ambil data berdasarkan tanggal
        return db.get_log_by_tanggal(tanggal)

    def get_progress_hari_ini(self) -> dict:
        # Hitung progress minum hari ini
        tanggal = str(date.today())
        total = db.get_total_hari_ini()
        target = db.get_target_harian(tanggal)

        persen = min(int((total / target) * 100), 100) if target > 0 else 0

        # Status berdasarkan progress
        if persen >= 100:
            status = "Target tercapai!"
        elif persen >= 75:
            status = "Hampir sampai!"
        elif persen >= 50:
            status = "Setengah jalan!"
        elif persen >= 25:
            status = "Terus semangat!"
        else:
            status = "Yuk mulai minum!"

        return {
            "total": total,
            "target": target,
            "persen": persen,
            "status": status,
            "tanggal": tanggal
        }

    def get_riwayat_7_hari(self) -> list:
        # Ambil ringkasan 7 hari terakhir
        return db.get_riwayat_7_hari()

    def get_target_hari_ini(self) -> int:
        # Ambil target hari ini
        return db.get_target_harian(str(date.today()))

    # UPDATE (edit data)
    def update_entri(self, log_id: int, waktu: str, jumlah_ml: int,
                     jenis_minum: str, catatan: str, suhu: str,
                     tanggal: str = None) -> dict:
        # Update data minum
        if not tanggal:
            tanggal = str(date.today())

        # Validasi
        if jumlah_ml <= 0:
            return {"sukses": False, "pesan": "Jumlah ml harus lebih dari 0."}
        if jumlah_ml > 5000:
            return {"sukses": False, "pesan": "Jumlah ml terlalu besar (maks 5000 ml)."}

        db.update_log(log_id, tanggal, waktu, jumlah_ml, jenis_minum, catatan, suhu)

        return {"sukses": True, "pesan": "Data berhasil diperbarui."}

    # DELETE (hapus data)
    def hapus_entri(self, log_id: int) -> dict:
        # Hapus satu data
        db.hapus_log(log_id)
        return {"sukses": True, "pesan": "Entri berhasil dihapus."}

    def hapus_semua_hari_ini(self) -> dict:
        # Hapus semua data hari ini
        db.hapus_semua_log_tanggal(str(date.today()))
        return {"sukses": True, "pesan": "Semua data hari ini telah dihapus."}