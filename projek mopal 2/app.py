import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Pastikan folder upload bukti audit tersedia
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def get_db():
    # Mengambil koneksi ke database SQLite
    conn = sqlite3.connect('srm_audit.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    db = get_db()
    # Statistik Dashboard (Module 8)
    total_assets = db.execute('SELECT COUNT(*) FROM assets').fetchone()[0]
    high_risks = db.execute('SELECT COUNT(*) FROM risks WHERE risk_level IN ("High", "Critical")').fetchone()[0]
    
    # Hitung Persentase Kepatuhan
    total_audits = db.execute('SELECT COUNT(*) FROM audits').fetchone()[0]
    compliant = db.execute('SELECT COUNT(*) FROM audits WHERE status = "Compliant"').fetchone()[0]
    pct = int((compliant / total_audits * 100)) if total_audits > 0 else 0

    # Data Heatmap 3x3
    heatmap = {f"{l}_{i}": db.execute('SELECT COUNT(*) FROM risks WHERE likelihood=? AND impact=?', (l, i)).fetchone()[0] 
               for l in range(1, 4) for i in range(1, 4)}
    
    # Risiko Terbaru
    recent = db.execute('''SELECT r.*, a.name as asset_name FROM risks r 
                           JOIN assets a ON r.asset_id = a.id 
                           ORDER BY r.id DESC LIMIT 3''').fetchall()
    db.close()
    return render_template('dashboard.html', stats={'assets': total_assets, 'high': high_risks, 'pct': pct}, 
                           heatmap=heatmap, recent=recent)

@app.route('/assets', methods=['GET', 'POST'])
def assets():
    db = get_db()
    if request.method == 'POST':
        db.execute('INSERT INTO assets (name, owner, cia_score) VALUES (?, ?, ?)', 
                   (request.form['name'], request.form['owner'], request.form['cia']))
        db.commit()
    data = db.execute('SELECT * FROM assets').fetchall()
    db.close()
    return render_template('assets.html', assets=data)

@app.route('/assess', methods=['GET', 'POST'])
def assess():
    db = get_db()
    if request.method == 'POST':
        # Penanganan error asset_id
        aid = request.form.get('asset_id')
        if aid:
            l, i = int(request.form['likelihood']), int(request.form['impact'])
            score = l * i
            level = "High" if score >= 6 else "Medium" if score >= 4 else "Low"
            db.execute('INSERT INTO risks (asset_id, vulnerability, likelihood, impact, risk_score, risk_level) VALUES (?,?,?,?,?,?)', 
                       (aid, request.form['vulnerability'], l, i, score, level))
            db.commit()
            return redirect(url_for('index'))
    
    assets_list = db.execute('SELECT * FROM assets').fetchall()
    db.close()
    return render_template('assessment.html', assets=assets_list)

@app.route('/audit', methods=['GET', 'POST'])
def audit():
    db = get_db()
    if request.method == 'POST':
        file = request.files.get('evidence')
        fname = file.filename if file else ""
        if file and fname != "":
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))
        db.execute('INSERT INTO audits (control_name, status, evidence_file) VALUES (?, ?, ?)', 
                   (request.form['control'], request.form['status'], fname))
        db.commit()
    data = db.execute('SELECT * FROM audits').fetchall()
    db.close()
    return render_template('audit.html', audits=data)

@app.route('/report')
def report():
    db = get_db()
    risks = db.execute('SELECT r.*, a.name FROM risks r JOIN assets a ON r.asset_id = a.id').fetchall()
    assets_data = db.execute('SELECT * FROM assets').fetchall()
    audits = db.execute('SELECT * FROM audits').fetchall()
    
    total = len(audits)
    comp = int((db.execute('SELECT COUNT(*) FROM audits WHERE status="Compliant"').fetchone()[0] / total * 100)) if total > 0 else 0
    db.close()
    return render_template('report.html', risks=risks, assets=assets_data, audits=audits, pct=comp)

if __name__ == '__main__':
    app.run(debug=True, port=8081)