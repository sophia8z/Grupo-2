# Módulo de IA: resultados

## Qué se hizo

1. **Dataset:** Face Detection (Roboflow Universe), descargado en formato Pascal VOC. Se usaron 189 imágenes con una sola clase, `face`: 152 de entrenamiento y 37 de prueba (81 % / 19 %). Algunas imágenes no tienen rostros y el modelo las trata como fondo.
2. **Entrenamiento:** Edge Impulse, imágenes de 96x96 en RGB, modelo FOMO MobileNetV2 0.35, 60 ciclos, learning rate 0.001, con aumento de datos.
3. **Pruebas:** validación durante el entrenamiento y prueba con las 37 imágenes que el modelo no vio.
4. **Envío de detecciones:** formato de trama UART definido en [`trama-uart.md`](trama-uart.md) y simulador del módulo de IA en [`../ia/simulador_ia.py`](../ia/simulador_ia.py).

## Resultados

| Etapa | F1 | Precisión | Recall | Notas |
|---|---|---|---|---|
| Validación (versión int8) | 82.5 % | 0.93 | 0.74 | Fondo: 100 % acertado. Cara: 74.3 % detectada, 25.7 % no detectada |
| Prueba, 37 imágenes (versión float32) | 0.86 | 0.89 | 0.82 | Accuracy 75 % |

**Cómo leerlo:** el modelo casi no da falsas alarmas (precisión alta), pero a veces no ve una cara que sí está (recall más bajo). El resultado en prueba es parecido al de validación, así que no se aprendió las imágenes de memoria.

**Rendimiento estimado en dispositivo** (para un Cortex-M4F a 80 MHz, que es el objetivo por defecto de Edge Impulse, no el ESP32-S3): inferencia de 625 ms, RAM pico de 132.9 KB y flash de 81.2 KB. El valor real en el ESP32-S3 debe medirse con la placa.

## Limitaciones

- Las imágenes del dataset son fotogramas de un mismo video (mismo cuarto y misma luz), por lo que el rendimiento en otras condiciones puede ser menor.
- En las muestras de prueba, los fallos se concentran en imágenes con varias caras.
- No se pudo hacer la prueba en vivo con la cámara del computador (Live classification): el dispositivo no llegó a conectarse. Queda como trabajo pendiente.
- Después del entrenamiento se tomaron 3 fotos sin etiquetar con la cámara del computador; se eliminaron del dataset para que coincida con las 189 muestras usadas.

## Evidencias

- `ia/01-entrenamiento-validacion-int8.png`: resultados de validación, matriz de confusión y rendimiento estimado.
- `ia/02-model-testing-float32.png`: resultados con las 37 imágenes de prueba.
- `ia/03-dataset-189-muestras.png`: dataset en Edge Impulse (189 muestras, 81 % / 19 %).
- `ia/04-simulador-ia.png`: salida del simulador con tramas válidas y una descartada por CRC.

El proyecto en Edge Impulse es privado, por eso las capturas son la evidencia de los resultados.
