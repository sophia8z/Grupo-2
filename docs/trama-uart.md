# Trama UART: módulo de IA → ESP32-S3

Cada detección del módulo de IA se envía como una trama de **8 bytes**.

| Byte | Campo | Valor | Descripción |
|---|---|---|---|
| 0 | Cabecera 1 | `0xAA` | Marca el inicio de la trama |
| 1 | Cabecera 2 | `0x55` | Marca el inicio de la trama |
| 2 | Clase | `0` | `0` = face (única clase del modelo) |
| 3 | Confianza | `0` a `100` | Confianza de la detección, en % |
| 4 | x | `0` a `95` | Posición horizontal del centro del rostro (imagen de 96x96) |
| 5 | y | `0` a `95` | Posición vertical del centro del rostro (imagen de 96x96) |
| 6 | CRC16 (alto) | | Byte alto del CRC16 |
| 7 | CRC16 (bajo) | | Byte bajo del CRC16 |

## CRC16

- Algoritmo: **CRC16-CCITT**, polinomio `0x1021`, valor inicial `0xFFFF`.
- Se calcula **solo sobre los 4 bytes de datos** (bytes 2 a 5), sin la cabecera.
- Se envía primero el byte alto (big-endian).
- Valor de referencia para probar la implementación: el CRC de la cadena `"123456789"` debe dar `0x29B1`.

## Ejemplo

Detección de un rostro con 87 % de confianza en x = 40, y = 52:

```
aa 55 00 57 28 34 a6 06
```

## Qué debe hacer el ESP32-S3 al recibirla

1. Buscar la cabecera `0xAA 0x55` y leer 8 bytes en total.
2. Calcular el CRC16 de los bytes 2 a 5 y compararlo con los bytes 6 y 7.
3. Si no coincide: **descartar la trama** y sumar uno al contador de errores.
4. Si coincide: dejar la detección (clase, confianza, x, y) en la cola para enviarla por MAVLink.

## Notas

- Velocidad de prueba: 115200 baudios. La especificación del Grupo 1 plantea 921600 baudios; puede subirse cuando todo funcione.
- FOMO entrega el **centro** del objeto detectado (x, y), no una caja completa; por eso la trama no lleva ancho ni alto.
- Con `ia/simulador_ia.py` se generan estas tramas sin necesitar la placa con cámara. Cada 5 tramas se daña un byte a propósito para probar el descarte por CRC.
- Estado: formato propuesto por el módulo de IA, pendiente de confirmar con el Grupo 1.
