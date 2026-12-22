# Guía rápida de Crack Pattern

Abre el [PDF de estudio](Crack_Pattern.pdf). El índice enlazado está en las páginas 3–4. Los números siguientes corresponden al PDF de 41 páginas.

| Si buscas… | Página |
| --- | ---: |
| Resumen y explicación oral de 30 segundos | 2 |
| Problema, fundamentos de IA y tareas de visión | 5 |
| Versión de YOLO y arquitectura conceptual | 8 |
| Grafo verificado de 24 módulos, formas y parámetros | 9 |
| Encoder, neck y decodificación | 11 |
| Dataset, polígonos y particiones | 12 |
| Entrenamiento, hiperparámetros y pérdidas | 14 |
| Flujo completo y ancho a partir de una máscara | 17 |
| Foto real seguida hasta el CSV y área de unión | 18 |
| Inferencia, NMS y relación con el flujo Roboflow | 19 |
| IoU, precisión, recall, AP y análisis de ancho | 21 |
| Curvas, comparación n/s y barridos de resolución | 24 |
| Aciertos, errores y evaluación crítica | 27 |
| Propuestas priorizadas y experimentos | 29 |
| Mapa del código e historial | 32 |
| Guía para construir tu presentación | 33 |
| Preguntas y respuestas para la defensa | 34 |
| Conclusiones y glosario | 37 |
| Fuentes, hashes y reproducción | 39 |
| Información faltante | 41 |

## Figuras para reutilizar

Los prefijos numéricos identifican los archivos exportados. Cada imagen conserva su leyenda en el PDF. Los SVG son vectoriales y los PNG contienen recortes o mapas de la evidencia local.

| Tema | Archivos |
| --- | --- |
| Arquitectura y encoder/decoder | [Conceptual](figuras/01-arquitectura-conceptual.svg) · [Encoder y decodificación](figuras/02-encoder-decodificacion.svg) · [Técnica](figuras/05-arquitectura-tecnica.svg) |
| Flujo y entrenamiento | [Sistema completo](figuras/03-flujo-sistema.svg) · [Entrenamiento](figuras/04-entrenamiento.svg) |
| Ejemplo y mediciones | [Foto, referencia y salida](figuras/06-caso-real.png) · [Activaciones](figuras/07-activaciones-reales.png) · [Máscara, esqueleto y área](figuras/08-medicion-real.png) |
| Fundamentos | [Tareas de visión](figuras/09-tareas-vision.svg) · [IoU](figuras/10-iou.svg) · [TP, FP y FN](figuras/11-tp-fp-fn.svg) |
| Datos y desempeño | [Dataset](figuras/12-dataset.svg) · [Entrenamiento](figuras/13-curvas-entrenamiento.svg) · [Pérdidas](figuras/14-curvas-perdidas.svg) · [Resolución y umbral](figuras/15-barridos-resolucion.svg) · [Val y test](figuras/16-validacion-prueba.svg) |
| Errores y lote de inferencia | [Acierto y fallos reales](figuras/17-errores-reales.png) · [Lote YOLO11n](figuras/18-salida-lote-yolo11n.svg) |

Las fotos y anotaciones reproducidas o superpuestas se atribuyen a *ECC Cracks v4 BernardoV1*, Particle Tracking Velocimetry. El export local declara licencia CC BY 4.0. [Colección de origen](https://universe.roboflow.com/particle-tracking-velocimetry/ecc-cracks).

## Fuente editable

El archivo [Crack_Pattern.typ](Crack_Pattern.typ) carga las figuras desde la subcarpeta `figuras/`. Para recompilar, conserva ambas rutas relativas. El PDF se compiló con Typst 0.15.2.

```powershell
typst compile Crack_Pattern.typ Crack_Pattern.pdf
```

