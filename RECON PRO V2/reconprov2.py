#!/usr/bin/env python3
"""
ReconPro v2.0
=============================
Eina de reconeixement professional per Kali Linux

NOVETATS v2.0:
- Menú interactiu
- Escaneig de ports configurable
- Detecció de serveis
- Banner grabbing millorat
- Guardar resultats a fitxer
- Sortida clara i professional

Idioma: Català
"""

import socket
import threading
from datetime import datetime

TIMEOUT = 1

SERVEIS_COMUNS = {
    21: "FTP",
    22: "SSH",
    23: "TELNET",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    139: "NETBIOS",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    3306: "MYSQL",
    3389: "RDP"
}

ports_oberts = []
lock = threading.Lock()


def escanejar_port(host, port, guardar):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(TIMEOUT)
        resultat = sock.connect_ex((host, port))
        if resultat == 0:
            servei = SERVEIS_COMUNS.get(port, "Desconegut")
            banner = ""
            try:
                sock.send(b"\r\n")
                banner = sock.recv(1024).decode(errors="ignore").strip()
            except:
                pass

            with lock:
                ports_oberts.append(port)
                text = f"[+] Port {port} obert | Servei: {servei}"
                print(text)
                if banner:
                    print(f"    Banner: {banner}")
                if guardar:
                    with open(guardar, "a") as f:
                        f.write(text + "\n")
        sock.close()
    except:
        pass


def iniciar_escaneig(host, inici, fi, guardar):
    fils = []
    for port in range(inici, fi + 1):
        t = threading.Thread(target=escanejar_port, args=(host, port, guardar))
        t.start()
        fils.append(t)

    for t in fils:
        t.join()


def menu():
    print("==============================")
    print(" RECONPRO v2.0 ")
    print("==============================")
    print("1) Escaneig ràpid (1-1024)")
    print("2) Escaneig personalitzat")
    print("3) Sortir")


# -------- PROGRAMA PRINCIPAL --------
menu()

opcio = input("\nEscull una opció: ")

if opcio not in ["1", "2"]:
    print("Sortint...")
    exit()

host = input("IP o domini objectiu: ")

if opcio == "1":
    inici, fi = 1, 1024
else:
    inici = int(input("Port inicial: "))
    fi = int(input("Port final: "))

guardar = input("Guardar resultats a fitxer? (s/n): ")
fitxer = None

if guardar.lower() == "s":
    fitxer = f"recon_{host}_{datetime.now().strftime('%H%M%S')}.txt"
    print(f"Resultats es guardaran a: {fitxer}")

print("\nIniciant escaneig...\n")
inici_temps = datetime.now()

iniciar_escaneig(host, inici, fi, fitxer)

print("\n------------------------------")
print("RESUM FINAL")
print("------------------------------")
print(f"Ports oberts trobats: {len(ports_oberts)}")
print(f"Temps total: {datetime.now() - inici_temps}")
print("Recon completat")


