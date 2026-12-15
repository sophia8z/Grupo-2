# simulador_ia.py
# Simula el módulo de IA: arma tramas de detección y las envía al ESP32-S3.
#
# Uso:
#   python simulador_ia.py          -> solo imprime las tramas (no necesita placa)
#   python simulador_ia.py COM3     -> además las envía por el puerto serie
#                                      (necesita: pip install pyserial)
#
# Formato de la trama (8 bytes), ver docs/trama-uart.md:
#   0xAA 0x55 | clase | confianza | x | y | CRC16 (2 bytes)

import sys
import time
import random

CABECERA = bytes([0xAA, 0x55])  # marca el inicio de cada trama
CLASE_FACE = 0                  # única clase del modelo: face
LARGO_TRAMA = 8                 # 2 cabecera + 4 datos + 2 CRC
BAUDIOS = 115200


def crc16_ccitt(datos):
    """CRC16-CCITT (polinomio 0x1021, valor inicial 0xFFFF)."""
    crc = 0xFFFF
    for byte in datos:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def armar_trama(clase, confianza, x, y):
    """Arma la trama: cabecera + datos + CRC16 de los datos."""
    datos = bytes([clase, confianza, x, y])
    return CABECERA + datos + crc16_ccitt(datos).to_bytes(2, "big")


def leer_trama(trama):
    """Devuelve (clase, confianza, x, y) si la trama es válida, o None si no.
    Es la misma lógica que debe hacer el ESP32-S3 al recibirla."""
    if len(trama) != LARGO_TRAMA or trama[:2] != CABECERA:
        return None
    datos = trama[2:6]
    crc_recibido = int.from_bytes(trama[6:8], "big")
    if crc16_ccitt(datos) != crc_recibido:
        return None
    return tuple(datos)


def main():
    puerto = None
    if len(sys.argv) > 1:
        import serial  # pip install pyserial
        puerto = serial.Serial(sys.argv[1], BAUDIOS)
        print("Enviando por", sys.argv[1], "a", BAUDIOS, "baudios")
    else:
        print("Sin puerto serie: solo se imprimen las tramas")
    print("Para parar: Ctrl + C\n")

    contador = 0
    while True:
        contador += 1
        confianza = random.randint(50, 99)  # confianza simulada, en %
        x = random.randint(0, 95)           # posición en la imagen de 96x96
        y = random.randint(0, 95)
        trama = armar_trama(CLASE_FACE, confianza, x, y)

        # Cada 5 tramas se daña un byte a propósito, para probar que
        # el ESP32-S3 descarta las tramas con CRC incorrecto.
        if contador % 5 == 0:
            trama = trama[:3] + bytes([trama[3] ^ 0xFF]) + trama[4:]

        if puerto:
            puerto.write(trama)

        resultado = leer_trama(trama)
        if resultado:
            estado = f"válida: confianza {resultado[1]} %, x={resultado[2]}, y={resultado[3]}"
        else:
            estado = "CRC incorrecto -> se debe descartar"
        print(f"{contador:3d}  {trama.hex(' ')}  {estado}")

        time.sleep(0.5)


if __name__ == "__main__":
    main()