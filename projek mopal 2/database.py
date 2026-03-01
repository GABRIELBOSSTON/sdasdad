import sqlite3
import os

def init_db():
    # Menghapus database lama agar struktur benar-benar baru
    if os.path.exists('srm_audit.db'):
        os.remove('srm_audit.db')
        
    conn = sqlite3.connect('srm_audit.db')
    cursor = conn.cursor()

    # Tabel Aset (Phase 2-3: Assets)
    cursor.execute('''CREATE TABLE assets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        owner TEXT NOT NULL,
        cia_score TEXT NOT NULL
    )''')

    # Tabel Risiko (Phase 4-8: Risk Assessment)
    cursor.execute('''CREATE TABLE risks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_id INTEGER,
        vulnerability TEXT NOT NULL,
        likelihood INTEGER NOT NULL,
        impact INTEGER NOT NULL,
        risk_score INTEGER NOT NULL,
        risk_level TEXT NOT NULL,
        FOREIGN KEY(asset_id) REFERENCES assets(id)
    )''')

    # Tabel Audit (Module 6-7: Audit & Evidence)
    cursor.execute('''CREATE TABLE audits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        control_name TEXT NOT NULL,
        status TEXT NOT NULL,
        evidence_file TEXT
    )''')

    conn.commit()
    conn.close()
    print("Database srm_audit.db berhasil dibuat dengan struktur lengkap!")

if __name__ == '__main__':
    init_db()