from flask import Flask, jsonify, request
from flask_cors import CORS
import subprocess
import mysql.connector
from datetime import datetime
import urllib.request
import urllib.parse

app = Flask(__name__)
CORS(app)

# ---------- TELEGRAM ----------
TOKEN = "8637438711:AAHm4T2OaYlptrCkRaTnOftdFdQ8DoGmNIQ"
CHAT_ID = "6358673751"

def tg(msg):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={urllib.parse.quote(msg)}"
        urllib.request.urlopen(url)
    except: pass

# ---------- BASE DE DATOS ----------
def db():
    return mysql.connector.connect(host="mysql", port=3306, user="root", password="****", database="joshdetects")

# ---------- VERIFICAR CONTENEDOR (USA grep PARA LINUX) ----------
def corre(nombre):
    try:
        cmd = f"docker ps --format '{{{{.Names}}}}' | grep {nombre}"
        r = subprocess.run(cmd, shell=True, capture_output=True)
        return r.returncode == 0
    except:
        return False

# ---------- ESTADO DE LOS SERVICIOS ----------
@app.route('/api/estado')
def estado():
    servicios = ["dns", "web", "ssh", "ftp", "dhcp"]
    resultado = [{"nombre": s.upper(), "estado": corre(f"joshdetects-{s}")} for s in servicios]
    
    try:
        c = db()
        cur = c.cursor()
        cur.execute("SELECT evento,fecha FROM logs_monitorizacion ORDER BY fecha DESC LIMIT 10")
        alertas = [f"{a[1]} - {a[0]}" for a in cur.fetchall()]
        cur.execute("SELECT ip,fecha_bloqueo,motivo FROM ips_bloqueadas ORDER BY fecha_bloqueo DESC LIMIT 10")
        ips = [{"direccion": i[0], "fecha": str(i[1]), "motivo": i[2] or "No especificado"} for i in cur.fetchall()]
        cur.close()
        c.close()
    except:
        alertas, ips = ["Sistema iniciado"], []
    
    return jsonify({"servicios": resultado, "alertas": alertas, "ips_bloqueadas": ips})

# ---------- BLOQUEAR IP ----------
@app.route('/api/bloquear', methods=['POST'])
def bloquear():
    ip = request.json.get('ip')
    motivo = request.json.get('motivo') or "Bloqueado manualmente"
    if not ip:
        return jsonify({"error": "No hay IP"}), 400
    
    try:
        c = db()
        cur = c.cursor()
        cur.execute("INSERT INTO ips_bloqueadas (ip, motivo) VALUES (%s, %s)", (ip, motivo))
        c.commit()
        cur.close()
        c.close()
        tg(f"🚨 IP BLOQUEADA\nIP: {ip}\nMotivo: {motivo}")
        return jsonify({"mensaje": f"IP {ip} bloqueada"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------- REINICIAR SERVICIO ----------
SERVICIOS_PERMITIDOS = frozenset({"dns", "web", "ssh", "ftp", "dhcp"})

@app.route('/api/reiniciar', methods=['POST'])
def reiniciar():
    datos = request.get_json(silent=True)
    servicio = datos.get('servicio') if isinstance(datos, dict) else None
    if not servicio:
        return jsonify({"error": "No hay servicio"}), 400
    if not isinstance(servicio, str) or servicio.lower() not in SERVICIOS_PERMITIDOS:
        return jsonify({"error": "Servicio no valido"}), 400
    servicio = servicio.lower()
    
    # Lista de argumentos sin shell: el valor nunca es interpretado por un intérprete de comandos
    subprocess.run(["docker", "restart", f"joshdetects-{servicio}"], shell=False)
    
    try:
        c = db()
        cur = c.cursor()
        cur.execute("INSERT INTO logs_monitorizacion (evento) VALUES (%s)", (f"Servicio {servicio} reiniciado",))
        c.commit()
        cur.close()
        c.close()
    except:
        pass
    
    return jsonify({"mensaje": f"Servicio {servicio} reiniciado"})

# ---------- ARRANQUE ----------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)