import subprocess
import time
import datetime
import sys
import urllib.request
import urllib.parse

# ==================================================
# CONFIGURACION DE TELEGRAM
# ==================================================
TOKEN_TELEGRAM = "8637438711:AAHm4T2OaYlptrCkRaTnOftdFdQ8DoGmNIQ"
CHAT_ID_TELEGRAM = "6358673751"


servicios = {
    "dns": {
        "nombre": "DNS (Bind9)",
        "check": "docker ps --format '{{.Names}}' | findstr /C:joshdetects-dns",
        "restart": "docker restart joshdetects-dns"
    },
    "web": {
        "nombre": "Web (Apache)",
        "check": "docker ps --format '{{.Names}}' | findstr /C:joshdetects-web",
        "restart": "docker restart joshdetects-web"
    },
    "ssh": {
        "nombre": "SSH",
        "check": "docker ps --format '{{.Names}}' | findstr /C:joshdetects-ssh",
        "restart": "docker restart joshdetects-ssh"
    },
    "ftp": {
        "nombre": "FTP",
        "check": "docker ps --format '{{.Names}}' | findstr /C:joshdetects-ftp",
        "restart": "docker restart joshdetects-ftp"
    },
    "dhcp": {
        "nombre": "DHCP",
        "check": "docker ps --format '{{.Names}}' | findstr /C:joshdetects-dhcp",
        "restart": "docker restart joshdetects-dhcp"
    }
}

# ==================================================
# FUNCION: ENVIAR MENSAJE A TELEGRAM
# ==================================================
def enviar_telegram(mensaje):
    try:
        texto = urllib.parse.quote(mensaje)
        url = f"https://api.telegram.org/bot{TOKEN_TELEGRAM}/sendMessage?chat_id={CHAT_ID_TELEGRAM}&text={texto}"
        urllib.request.urlopen(url)
        print("  -> Mensaje enviado a Telegram")
    except Exception as e:
        print(f"  -> Error Telegram: {e}")

# ==================================================
# FUNCION: VERIFICAR ESTADO DE UN SERVICIO
# ==================================================
def verificar_servicio(nombre, check_comando):
    # Ejecuta el comando de verificacion y devuelve True si el servicio esta activo
    try:
        resultado = subprocess.run(check_comando, shell=True, timeout=10, capture_output=True)
        # Si el comando devuelve 0, el contenedor existe y esta corriendo
        return resultado.returncode == 0
    except:
        return False

# ==================================================
# FUNCION: REINICIAR UN SERVICIO
# ==================================================
def reiniciar_servicio(nombre, restart_comando):
    try:
        subprocess.run(restart_comando, shell=True, timeout=30)
        print(f"  -> {datetime.datetime.now()} - Servicio {nombre} reiniciado")
        return True
    except:
        return False

# ==================================================
# FUNCION PRINCIPAL
# ==================================================
def main():
    print("Iniciando monitor de servicios JoshDetects")
    print("-----------------------------------------")
    
    # Notificar que el monitor ha arrancado
    enviar_telegram("Monitor JoshDetects iniciado. Sistema funcionando.")
    
    while True:
        # Recorrer todos los servicios
        for clave, datos in servicios.items():
            estado = verificar_servicio(datos["nombre"], datos["check"])
            
            if not estado:
                # El servicio no responde -> ALERTA
                print(f"[{datetime.datetime.now()}] ALERTA: {datos['nombre']} no responde")
                print(f"  -> Intentando reiniciar...")
                
                if reiniciar_servicio(datos["nombre"], datos["restart"]):
                    print(f"  -> Reinicio completado para {datos['nombre']}")
                    enviar_telegram(f"🚨 ALERTA: {datos['nombre']} estaba caido. Se ha reiniciado automaticamente.")
                else:
                    print(f"  -> ERROR: No se pudo reiniciar {datos['nombre']}")
            else:
                # El servicio funciona correctamente
                print(f"[{datetime.datetime.now()}] {datos['nombre']}: OK")
        
        print("-----------------------------------------")
        time.sleep(30)  # Esperar 30 segundos antes del siguiente ciclo

# ==================================================
# PUNTO DE ENTRADA
# ==================================================
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nMonitor detenido por el usuario")
        sys.exit(0)
        