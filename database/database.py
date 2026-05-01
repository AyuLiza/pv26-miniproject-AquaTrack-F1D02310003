import sqlite3
import os
from datetime import date

# Path database (biar selalu ketemu walau beda folder)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "data", "aquatrack.db")


def get_connection():
    # Buka koneksi ke SQLite
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    # Buat tabel kalau belum ada (auto saat pertama run)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS water_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal     TEXT    NOT NULL,
            waktu       TEXT    NOT NULL,
            jumlah_ml   INTEGER NOT NULL,
            jenis_minum TEXT    NOT NULL,
            catatan     TEXT,
            suhu        TEXT    NOT NULL DEFAULT 'Normal'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_target (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal     TEXT    NOT NULL UNIQUE,
            target_ml   INTEGER NOT NULL DEFAULT 2000
        )
    """)

    conn.commit()
    conn.close()


# CREATE (insert data)
def tambah_log(tanggal: str, waktu: str, jumlah_ml: int,
               jenis_minum: str, catatan: str, suhu: str) -> int:
    # Simpan satu entri minum
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO water_log (tanggal, waktu, jumlah_ml, jenis_minum, catatan, suhu)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (tanggal, waktu, jumlah_ml, jenis_minum, catatan, suhu))

    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return new_id


def set_target_harian(tanggal: str, target_ml: int):
    # Set atau update target harian
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO daily_target (tanggal, target_ml)
        VALUES (?, ?)
        ON CONFLICT(tanggal) DO UPDATE SET target_ml = excluded.target_ml
    """, (tanggal, target_ml))

    conn.commit()
    conn.close()


# READ (ambil data)
def get_log_by_tanggal(tanggal: str) -> list:
    # Ambil data berdasarkan tanggal (urut waktu)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, tanggal, waktu, jumlah_ml, jenis_minum, catatan, suhu
        FROM water_log
        WHERE tanggal = ?
        ORDER BY waktu ASC
    """, (tanggal,))

    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_semua_log() -> list:
    # Ambil semua data (terbaru di atas)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, tanggal, waktu, jumlah_ml, jenis_minum, catatan, suhu
        FROM water_log
        ORDER BY tanggal DESC, waktu DESC
    """)

    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_total_hari_ini() -> int:
    # Total minum hari ini
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(jumlah_ml), 0) as total
        FROM water_log
        WHERE tanggal = ?
    """, (str(date.today()),))

    total = cursor.fetchone()["total"]
    conn.close()
    return total


def get_target_harian(tanggal: str) -> int:
    # Ambil target harian (default 2000 ml)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT target_ml FROM daily_target WHERE tanggal = ?
    """, (tanggal,))

    row = cursor.fetchone()
    conn.close()
    return row["target_ml"] if row else 2000


def get_riwayat_7_hari() -> list:
    # Ringkasan 7 hari terakhir
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT tanggal, SUM(jumlah_ml) as total
        FROM water_log
        WHERE tanggal >= date('now', '-6 days')
        GROUP BY tanggal
        ORDER BY tanggal ASC
    """)

    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


# UPDATE (edit data)
def update_log(log_id: int, tanggal: str, waktu: str, jumlah_ml: int,
               jenis_minum: str, catatan: str, suhu: str):
    # Update data berdasarkan id
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE water_log
        SET tanggal=?, waktu=?, jumlah_ml=?, jenis_minum=?, catatan=?, suhu=?
        WHERE id=?
    """, (tanggal, waktu, jumlah_ml, jenis_minum, catatan, suhu, log_id))

    conn.commit()
    conn.close()


# DELETE (hapus data)
def hapus_log(log_id: int):
    # Hapus satu data
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM water_log WHERE id = ?", (log_id,))
    conn.commit()
    conn.close()


def hapus_semua_log_tanggal(tanggal: str):
    # Hapus semua data di tanggal tertentu
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM water_log WHERE tanggal = ?", (tanggal,))
    conn.commit()
    conn.close()