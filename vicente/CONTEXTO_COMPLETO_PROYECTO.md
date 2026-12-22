# Contexto completo del proyecto Crack Pattern

**Proyecto:** Summer_CT-ECC · Detección, segmentación y caracterización superficial de grietas en probetas de ECC  
**Corte de la revisión:** 21 de diciembre de 2026 · rama `vicente/yolo11-crack-seg` · revisión `711ae4a`

Este documento se puede entregar a otro asistente como contexto inicial. Las rutas de evidencia son relativas al repositorio. Las que comienzan por `202630/` o nombran un script sin ruta se interpretan dentro de `Crack Pattern/`. El código, las configuraciones y los resultados archivados son la fuente primaria. La revisión inicial analizó artefactos existentes. El 22 de diciembre de 2026 se incorporó la prueba de integración de la variante con atención cruzada. El diccionario de indicadores, los reportes de cada etapa y el material de defensa están en [Interpretación de resultados](INTERPRETACION_DE_RESULTADOS.md).

## 1. Pregunta de ingeniería y alcance

Se busca describir el patrón visible de grietas superficiales en fotografías de probetas de **ECC** (*Engineered Cementitious Composites*, compuestos cementicios diseñados) de tipo **Dogbone**. La zona de ensayo se registra en secuencias. Se agrupan observaciones por foto, probeta y mezcla. Cada observación puede aportar ancho aparente, extensión visible y posición longitudinal estimada. Las medidas sirven para revisar patrones y comparar condiciones de ensayo cuando se conoce la escala, la cobertura de captura y el error de medida.

La tarea del modelo es **segmentación de instancias** de una clase, `Crack`: identificar objetos individuales y atribuirles píxeles. La tarea de ingeniería posterior es **medición geométrica** sobre esa salida. A un mismo nivel de área visible pueden corresponder pocos trazos anchos o muchos trazos finos. La geometría es superficial y 2D. La profundidad, la apertura interna, el caudal, la permeabilidad y las propiedades mecánicas requieren ensayos o modelos independientes. Una misma grieta física puede aparecer en varias fotos o fragmentarse en varias máscaras. Los conteos son observaciones por foto.

Las mezclas archivadas se identifican como `(1)` RDC-0.25-SS, `(2)` RDC-0.3-SS, `(8)` RDC-0.3-RS y `(9)` RDC-0.35-RS, según `organizar_resultados_crack.py:17–49`. La composición y el significado de las siglas se deben contrastar con la ficha experimental antes de describirlos en una defensa.

## 2. Mapa del repositorio y dependencias

```text
Summer_CT-ECC/
  Crack Pattern/
    crack.py                             cliente histórico del servicio Roboflow
    crack_measurement.py                 esqueleto y transformada de distancia compartidos
    organizar_resultados_crack.py         entrada del organizador y rama física histórica
    organizar_resultados_local.py         unión de máscaras, tablas y medición manual
    requirements.txt                     dependencias de la ruta histórica
    INSTRUCCIONES_CRACK.md               ejecución histórica y convención de escala
    ecc-cracks-v2-logic-agent-prompt.md  antecedente de diseño del workflow remoto
    PROMPT_TUTOR_CRACK_PATTERN.md        guía docente para un asistente
    Guia_Crack_Pattern_VS_Code_YOLO.pdf  antecedente docente
    202610/
      (1)/, (2)/, (8)/, (9)/               fotos por Dogbone y resultados por mezcla
      resultados_crack_global/           CSV, Excel y gráficos históricos
    202630/
      README.md, requirements.txt, .gitignore
      Dataset_YOLOv11_test01.zip, dataset/
      prepare_data.py, derive_data.py, local_paths.py
      train.py, evaluate.py, infer.py, mask_io.py
      cross_attention.py                variante experimental de fusión P4/P5
      artifacts/yolo11s-ecc/             peso y umbral publicados
      derived/                          dataset derivado y manifiestos locales
      runs/segment/                     corridas completas y pruebas reducidas locales
      outputs/                          evaluaciones, lotes, controles y diagnósticos
  Modelos_Fusion/                       modelos geométricos de ensayo
  Papers/, Papers mios/                 antecedentes bibliográficos de materiales
  vicente/                              carpeta local de documentación
```

- `202610/` es fuente de lectura y archivo histórico. El pipeline local restringe salidas a `202630` y rechaza rutas dentro de `202610`. El organizador aplica esa protección tanto a la salida como al directorio desde donde se invoca. Las copias locales `(1)/`, `(2)/`, `(8)/`, `(9)/` y `resultados_crack_global/` fuera de `202610` tienen el mismo contenido que sus archivos ya archivados, cuando están presentes. `local_paths.py:9–33`, `train.py:40–49`, `organizar_resultados_crack.py:1186–1209`.
- Se versionaron el dataset preparado, el checkpoint publicado, su umbral y el smoke CPU. `.venv/`, `derived/`, `runs/`, los inicializadores oficiales y casi todo `outputs/` son locales. Un clon puede carecer de los logs y curvas de las corridas largas. El PDF y los recursos de `vicente/` documentan resultados, mientras los CSV y JSON identifican su origen.
- Ruta local registrada: Python 3.12.10, PyTorch 2.10.0+cu128, torchvision 0.25.0, CUDA 12.8, Ultralytics 8.4.226, OpenCV 4.10.0.84 y GPU RTX 5060 Laptop. Usa además PyYAML, NumPy, pandas, scikit-image y Matplotlib. La ruta histórica usa Requests, Pillow, openpyxl y bibliotecas de imagen y análisis. El README histórico sugiere Python 3.14 y la receta local fija Python 3.12. Son entornos de entradas distintas. Algunas dependencias aparecen sin versión fija.
- No se encontraron notebooks versionados. Los CAD, ensayos EPA y papers dan contexto de investigación y quedan fuera de la ejecución del segmentador.

## 3. Dos flujos ejecutables

| Etapa | Flujo YOLO local | Flujo histórico Roboflow |
|---|---|---|
| Entrada de datos | JPG y TXT de polígonos para entrenar y evaluar. JPG u otros formatos soportados para inferir. | Fotos descubiertas por carpeta y, para regenerar reportes, un CSV de inferencia previamente obtenido. |
| Preparación | Conserva splits del export, valida pares, corrige la clase y genera manifiestos y reserva independiente. | Ordena archivos naturalmente, estima índice y posición longitudinal según parámetros. |
| Modelo | Ultralytics YOLO11n-seg o YOLO11s-seg. Modelo publicado s, una clase. | Workflow remoto configurado o inferencia directa por ID. El grafo, peso y versión realmente desplegados en el servicio quedan por verificar. |
| Operación | Calcula máscaras binarias a resolución original y consulta un punto de confianza vinculado al peso. | Interpreta respuesta JSON. Según el dato disponible, usa ancho escalar, polígono o lado menor de caja. |
| Geometría | Ancho aparente en px, cuenta de esqueleto y áreas en px². Área por **unión** de máscaras. | Ancho en px y conversión parametrizada a mm y µm. Reportes históricos suman áreas de máscaras por foto. |
| Entrega | CSV, metadatos JSON, máscaras, overlays opcionales, histogramas y comparación manual opcional. | CSV, JSON crudo opcional, histogramas y tablas por foto, probeta y mezcla, más resumen Excel físico. |

## 4. Datos, particiones y anotaciones

El export se identifica como **ECC Cracks v4 BernardoV1**, atribuido a la colección de Particle Tracking Velocimetry en Roboflow Universe con licencia CC BY 4.0 según los TXT del export. Las fechas visibles en nombres corresponden a 2024 y 2026. Se conoce el procedimiento de anotación a nivel de formato. El protocolo de operadores, la repetibilidad de los polígonos, el mapa completo de probetas de 2024 y los parámetros ópticos de captura quedan por verificar.

| Copia | Train | Val | Test | Detalle |
|---|---:|---:|---:|---|
| ZIP original | 648 | 22 | 5 | 675 JPG. Dos IDs, 0 de nombre `3` y 1 de nombre `Crack`. |
| `dataset/` versionado | 644 | 22 | 5 | 671 JPG con TXT pareado. Las cuatro variantes ausentes de train presentan filas de polígono con menos de tres pares en el ZIP. |
| `derived/ecc-v4-crack/` | 618 | 22 | 5 | 645 fotos. 26 labels vacíos de train excluidos por falta de confirmación de fondo. 6 filas de clase 0 repetían coordenadas de Crack y se descartaron. |
| Orígenes nominales en el derivado | 215 | 22 | 5 | Recuento después de quitar la porción Roboflow `.rf.`. El nombre es un identificador nominal de foto. |
| Polígonos Crack del derivado | 4052 | 240 | 43 | ID 0 tras remapeo. Las variantes de train vuelven a contar las instancias de su imagen de origen. |
| Reserva independiente | — | — | 98 pendientes | 101 rutas en cinco Dogbones de 2026. Tres hashes presentan rutas duplicadas. |

Cada línea es `class_id x1 y1 x2 y2 …`, con $x$ relativo al ancho y $y$ al alto, ambos normalmente en $[0,1]$. Ejemplo didáctico `0 0.1 0.2 0.12 0.2 0.12 0.8 0.1 0.8` describe cuatro vértices de una instancia. La anotación es polígono por grieta visible. Para el cotejo operativo se escala a píxeles, se redondea y se rellena con `cv2.fillPoly`. Se verifica que los archivos sean legibles, que haya correspondencia imagen/etiqueta y que el polígono tenga coordenadas válidas y geometría no degenerada. Val y test son 1280 × 720. Train tiene 21 tamaños, entre 1144–1280 px de ancho y 642–720 px de alto. El export declara autoorientación, retiro EXIF, flips/rotaciones, recorte y shear. Los aumentos de entrenamiento son otra etapa. `prepare_data.py:46–70, 94–220`, `derive_data.py:47–124`, `evaluate.py:23–38`.

`derive_data.py:24–41, 47–161` cruza procedencia con fotos de `202610` mediante nombre y SHA-256, rechaza presencia de fotos reservadas en splits históricos y rechaza grupos conocidos que crucen splits. En el manifiesto, 98 filas del export principal tienen vínculo con registros de la campaña de 2026. La reserva contiene `(8)_DB1`, `(8)_DB2`, `(8)_DB3`, `(9)_DB1` y `(9)_DB2`. Las anotaciones independientes se importan desde `<sha256>.txt`, y un fondo requiere confirmación explícita por hash. `independent.yaml` se genera cuando toda la reserva queda apta. En la copia revisada no está presente. `prepare_data.py:239–260` también contiene el modo aleatorio 80/10/10 para un dataset plano. En la corrida auditada se conservaron los splits del export.

### Auditoría de independencia

Se compararon SHA-256 de bytes y nombres de origen de todas las fotos del export y de la copia derivada. **Hubo cero cruces exactos** entre train, val y test según ambos criterios. También se obtuvo cero intersección SHA entre la reserva y las particiones derivadas. Se examinó adicionalmente un dHash de 64 bits usando gris 9×8 y comparación de vecinos horizontales. Ninguna foto de val o test tiene una contraparte de train a distancia Hamming ≤4 en esa prueba. Es una comprobación indicativa y puede perder recortes, rotaciones o tomas solapadas.

La independencia por captura y por probeta está **sin verificar**. Comparando la marca de tiempo escrita en el nombre con el train más cercano del mismo día, 22/22 fotos de val y 5/5 de test quedaron a ≤60 s. A ≤30 s hubo 20/22 en val y 5/5 en test. Por ejemplo, la foto de test `WIN_20240916_12_23_07` y una de train `WIN_20240916_12_23_17` están a 10 s. Esto demuestra cercanía nominal temporal, compatible con adquisición correlacionada. La identificación de la pieza y la coincidencia física de área siguen pendientes. La reserva rotulada por Dogbone es necesaria para una prueba más concluyente. Vistas de una misma probeta generan dependencia incluso con hash y nombre distintos.

## 5. Arquitectura y recorrido de una imagen

El peso publicado es `202630/artifacts/yolo11s-ecc/best.pt`, SHA-256 `25536a1049b8e631117e09bf61b076aedcd925446ba6d6f89c8407abcf4de4d1`. Su YAML serializado describe YOLO11s-seg estándar con una clase. Hay **24 módulos principales**, **10 082 675 parámetros** antes de fusión y **20 551 524 bytes** en el archivo. El entrenamiento registró 10 082 659 parámetros con gradiente, y los 16 restantes pertenecen a la integral fija DFL. El resumen de inferencia fusionado del log muestra 113 capas y 10 067 203 parámetros. La diferencia corresponde al plegado de operaciones de inferencia. El perfil aproximado sin fusión obtenido durante la inspección es 33,19 GFLOPs a 640 cuadrado y 85,47 a 1024 cuadrado, por THOP multiplicando MACs por dos. No incluye NMS, geometría ni exportación.

| Índices reales | Operación y entradas | Salida en una pasada cuadrada 1024, formato C×H×W |
|---|---|---|
| 0–2 | Conv, Conv, C3k2 | 32×512², 64×256², 128×256² |
| 3–4 | Conv s=2 y C3k2 | 128×128², 256×128² |
| 5–6 | Conv s=2 y C3k2 | 256×64² en ambos |
| 7–10 | Conv s=2, C3k2, SPPF, C2PSA | 512×32² en los cuatro |
| 11–13 | Upsample desde 10, concatena 11+6, C3k2 | 512×64², 768×64², 256×64² |
| 14–16 | Upsample desde 13, concatena 14+4, C3k2 | 256×128², 512×128², 128×128² |
| 17–19 | Conv desde 16, concatena 17+13, C3k2 | 128×64², 384×64², 256×64² |
| 20–22 | Conv desde 19, concatena 20+10, C3k2 | 256×32², 768×32², 512×32² |
| 23 | `Segment` con salidas 16, 19 y 22 | 21 504 posiciones y 32 prototipos de 256×256 |

1. **Entrada.** OpenCV decodifica los bytes en BGR. El predictor de Ultralytics conserva proporciones mediante *letterbox*, reordena a RGB y a tensor B×C×H×W y normaliza dividiendo por 255. Una foto original de 1280×720 en el recorrido rectangular habitual de `predict` queda 1024×576. Los mapas efectivos P3, P4 y P5 tienen 128×72, 64×36 y 32×18 en orden ancho×alto. En esa ruta hay 12 096 posiciones y prototipos de 256×144. El nominal `imgsz=1024` admite padding según forma y protocolo. `mask_io.py:15–49`, Ultralytics `engine/predictor.py`.
2. **Backbone 0–10.** Conv usa convolución, BatchNorm y SiLU. C3k2 combina rutas y bloques internos convolucionales y conserva información por rutas parciales. SPPF reúne contexto con max-pooling repetido. C2PSA usa autoatención parcial en P5 a menor resolución. El backbone desempeña la función de **encoder**. `ultralytics/cfg/models/11/yolo11-seg.yaml`, `nn/modules/block.py`.
3. **Neck 11–22.** Combina rasgos profundos y localización espacial con upsampling vecino más cercano, reducciones stride 2 y concatenaciones laterales. Entrega P3/8, P4/16 y P5/32. Agrandar un mapa profundo replica o interpola valores y las rutas laterales aportan información de mayor resolución. Las flechas técnicas se pueden consultar en [la figura del proyecto](figuras/05-arquitectura-tecnica.svg).
4. **Head 23.** Estima cuatro distancias a los lados de la caja mediante 16 bins por lado, un logit de clase y 32 coeficientes por posición. La integral de DFL convierte probabilidades discretas en distancia esperada. Proto toma P3 y genera 32 mapas base compartidos, con 128 canales internos en s y convolución transpuesta que duplica escala. Para la instancia $i$, el logit espacial es $L_i(u,v)=\sum_{k=1}^{32}\alpha_{ik}P_k(u,v)$. Tras decodificar quedan cuatro coordenadas, un score y 32 coeficientes, 37 valores por posición. La arquitectura usa backbone, neck y head. La **decodificación funcional** está en el head y en el predictor. `nn/modules/head.py:38–390`, `nn/modules/block.py:85–122`, `nn/tasks.py:688–719`.
5. **Posprocesamiento.** El predictor filtra por confianza y suprime cajas por NMS. El IoU NMS de `predict` en la versión fijada es 0,50, mientras el de `model.val` es 0,70 cuando queda sin especificar. Límite 300. `retina_masks=True` reconstruye e inspecciona máscaras al tamaño original. El envoltorio descarta máscaras vacías y verifica cantidad y dimensiones. El IoU de **NMS de cajas** y el IoU de **cotejo de máscaras** son operaciones distintas, aun si ambos valen 0,50. `mask_io.py:30–50`, `infer.py:97–116`, `ultralytics/engine/predictor.py`, `engine/validator.py:145–149`, `models/yolo/segment/predict.py`, `utils/ops.py`.

`Crack Pattern/crack_measurement.py`, el cortador del umbral, la trazabilidad, el emparejamiento y las tablas son adaptaciones del proyecto. La topología neuronal, el val de AP y el predictor son de Ultralytics/PyTorch. El efecto aislado de C2PSA, SPPF, niveles del neck y Proto carece de ablaciones medidas.

### Autoatención y atención cruzada

El **YOLO11-seg base** ejecuta autoatención parcial a través de `model.predict` en `202630/mask_io.py`. En la capa 10, `C2PSA` deriva las consultas, claves y valores (`Q`, `K`, `V`) de la misma rama del mapa P5. La fusión entre escalas se hace con `Concat` en las capas 12, 15, 18 y 21. El checkpoint publicado corresponde a esta arquitectura. Para determinar si el workflow histórico de Roboflow usa atención cruzada se necesita el grafo y la versión del modelo desplegado. [YAML de YOLO11-seg](https://github.com/ultralytics/ultralytics/blob/v8.4.226/ultralytics/cfg/models/11/yolo11-seg.yaml) · [Implementación de `Attention`](https://docs.ultralytics.com/reference/nn/modules/block/#ultralytics.nn.modules.block.Attention.forward)

La comprobación con `predict_instances`, `imgsz=1024` y la foto `fotos_ppt/foto-1-grietas-ramificadas.jpg` registró la ejecución de `model.10.m.0.attn` con los pesos ECC n y s. El bloque recibió un solo tensor por llamada, de forma `1×128×18×32` en n y `1×256×18×32` en s, en formato B×C×H×W.

La **variante experimental** se activa con `train.py --cross-attention`. Cambia la primera fusión del neck para tomar `Q` de P4 (capa 6) y `K` y `V` de P5 (capa 10). Después de la atención de cuatro cabezas, aplica dos conexiones residuales, `LayerNorm` y un MLP. Recupera la cuadrícula de P4 y la concatena con P5 ampliado. [Código de la variante](<../Crack Pattern/202630/cross_attention.py>) · [Receta de entrenamiento](<../Crack Pattern/202630/README.md#variante-con-atención-cruzada-p4p5>)

La prueba `smoke_s_cross_attention_1024` completó una época CUDA con 15 imágenes de entrenamiento y 22 de validación. Al volver a cargar su `best.pt`, una foto de 1280×720 produjo 2304 tokens de consulta de 256 canales y 576 tokens de contexto de 512 canales. Se comprobó la propagación de gradientes a ambos mapas. La prueba `smoke_n_cross_attention_resume` también reconstruyó el bloque desde `last.pt` y completó la segunda época. Estas pruebas verifican la integración. La comparación de calidad requiere entrenar la variante y el modelo base con las mismas particiones y resolución, y evaluar las máscaras, la latencia y la memoria.


## 6. Entrenamiento y selección del checkpoint

`train.py:23–75, 86–154, 157–186` valida que el dataset local esté fuera del archivo de campaña, revisa disponibilidad real de CUDA, calcula identidad de YAML, imágenes, etiquetas y manifiesto, inicializa el modelo oficial YOLO11-seg o un checkpoint indicado, registra procedencia y llama a `model.train`. Entrena contra las anotaciones y valida por época. Un lote físico es un conjunto de imágenes por pasada y la acumulación de gradientes puede reunir varios lotes antes de una actualización. Una época corresponde a un recorrido del entrenamiento. AMP activa cálculo en precisión mixta.

- s y n completos usaron entrada nominal 1024, lote 2, fracción 1, dos workers en las corridas, semilla 42, modo determinista, AMP, máximo 150 épocas y paciencia 30. `nbs=64` es un lote nominal del optimizador y no representa 64 imágenes en un batch de GPU.
- s transfirió 555 de 561 elementos de estado desde el inicializador oficial COCO. El log confirma **AdamW con lr=0,002**, momento 0,9 y weight decay de grupo 0,0005, seleccionados por `optimizer=auto`. `lr0=0,01` figura en los argumentos como valor nominal que el modo auto sobreescribió. `warmup_epochs=3`, `lrf=0,01`, `cos_lr=false`. El CSV registra la tasa efectiva por grupo.
- Aumentos en línea: grados 15, translate 0,1, scale 0,3, flip horizontal y vertical 0,5, mosaic 0,5 y HSV 0,015/0,3/0,3. `close_mosaic=15` se programa al final de las 150 épocas y s terminó en 122 antes de ese tramo. `mixup`, `cutmix` y `copy_paste` en cero. `mask_ratio=4` y `overlap_mask=true` afectan la supervisión. `rect=false` en los argumentos de entrenamiento. Fuente: `runs/segment/vicente_yolo11s_1024/args.yaml` y log homónimo en `outputs/monitoring/`.
- `v8SegmentationLoss` es el nombre de clase de la biblioteca usado por YOLO11 en esta ruta. El asignador *TaskAligned* une localización y score para seleccionar positivos. `box_loss` evalúa CIoU entre cajas, `cls_loss` usa BCE con logits, `dfl_loss` supervisa dos bins vecinos para cada distancia y `seg_loss` usa BCE por píxel con recorte por caja de referencia y normalización por área. Ganancias 7,5, 0,5, 1,5 y 7,5, respectivamente. `sem_loss=0` en estas corridas. La condición de BCE+Dice de la biblioteca requiere una salida semántica adicional. El head publicado `Segment` no la devuelve. `ultralytics/nn/tasks.py:715–718` y `utils/loss.py:97–147, 355–489, 515–618`.
- `results.csv` guarda por época tiempos, tasas LR, pérdidas train/val y P, R, mAP50, mAP50–95 de caja y máscara. `best.pt` corresponde al máximo del *fitness* de Ultralytics para la corrida, la suma de AP50–95 de caja y máscara en esta versión. El factor común de una media daría el mismo orden. F2 y el umbral operativo se calibran después con otras operaciones. `last.pt` es el último guardado. Para reanudar una corrida interrumpida se verifica el dataset y se necesita estado del optimizador. El log de finalización de s confirma que se retiró el optimizador de ambos checkpoints. `--initial-weights` abre una corrida nueva, con estado de entrenamiento nuevo. `train.py:94–112, 136–154`, `ultralytics/utils/metrics.py` en `Metric.fitness` y `SegmentMetrics.fitness`.

| Corrida | Épocas hechas / mejor | AP50–95 caja / máscara en fila best de results.csv | Nota |
|---|---:|---:|---|
| `vicente_yolo11n_1024` | 123 / 93 | 40,876 % / 27,827 % | Peso local SHA inicial `9a3f1ad67d` en evaluación. 4584 MiB pico de VRAM reservada por PyTorch. |
| `vicente_yolo11s_1024` | 122 / 92 | 40,579 % / 27,132 % | Peso publicado. 4352 MiB reservados, 2212,7 MiB asignados. 1,320 h de pared en el log. |
| Smoke CPU versionado | 1 | Test 0,02 % caja / 0,00 % máscara, redondeado | 8 fotos train, 4 val y 5 test. Las cinco overlays de score 0,01 muestran que la ruta ejecutó. |
| Smokes CUDA, inicializador y snapshot | 1–2 épocas en smokes, snapshot n época 18 | Integración y control | Los hashes y protocolos varían. Mantenerlos separados al reportar resultados. |

El log final de revalidación s imprime para caja P 70,9 %, R 50,8 %, mAP50 60,8 %, mAP50–95 40,6 %, y para máscara P 60,4 %, R 52,5 %, mAP50 56,9 %, mAP50–95 27,1 %. En las curvas de s, la pérdida de segmentación train bajó de 1,92984 a 1,30525 y val de 1,65346 a 1,46612. El AP máscara de época 92, 27,132 %, supera el 24,539 % de la última. El patrón es compatible con un mejor ajuste de train y estancamiento u oscilación de val después del máximo. Eso no establece memorizar fotos. Para estimar riesgo de sobreajuste se requiere validación de nuevas probetas, repeticiones por semilla y trazabilidad de grupos.

## 7. Evaluación y uso del umbral

`evaluate.py:23–103, 110–225` contiene dos recorridos y `artifacts/yolo11s-ecc/threshold.json` congela el punto elegido.

- **AP de máscara.** `model.val` evalúa la partición con score mínimo 0,001, NMS de su propio protocolo y hasta 300 propuestas. Ordena por confianza, considera varias exigencias de solape y calcula la envolvente de precisión. `mask_ap50` usa IoU 0,50. `mask_ap50_95` promedia diez valores de IoU 0,50, 0,55, …, 0,95. La implementación instalada toma 101 niveles de recall. Con una sola clase, el promedio de clases coincide con Crack.
- **Punto operativo.** Para cada foto, se rasterizan las referencias de polígono. Las predicciones se ordenan por score descendente, con desempate por índice. Se asigna la máscara a una referencia libre de la misma clase, de mayor IoU y con IoU ≥0,50. Los TP son predicciones asignadas, los FP son predicciones restantes y los FN son referencias sin asignar. Una referencia ya asignada no puede aportar otro TP. $P=TP/(TP+FP)$, $R=TP/(TP+FN)$ y $F_2=5PR/(4P+R)$. Las referencias finas se identifican por mediana en el esqueleto ≤4 px. El código escribe `null` si no hay denominador para `fine_recall`.
- **Selección y congelación.** El barrido acumula eventos por score e incluye 0,001 y 0,25. Maximiza F2 en val y rompe empates por recall y score mayor. Con `--min-precision 0.50` excluye puntos con P menor al piso o con cero TP. Si ninguno cumple, escribe reporte con punto vacío. En modo libre usa 0,25 para el caso de F2 cero. El test lee el corte de validación y comprueba hash de peso, firma de val, tamaño, criterio IoU, criterio fino y piso AP. Inferencia verifica peso y tamaño, usa el float32 inmediatamente anterior como piso de NMS y aplica finalmente comparación inclusiva con el corte. `evaluate.py:74–103, 121–185`, `infer.py:55–76, 99–109`.

| Protocolo del s publicado a 1024 | Fotos / refs | TP / FP / FN | P | R | F2 | AP50 / AP50–95 máscara |
|---|---:|---:|---:|---:|---:|---:|
| Val, corte 0,079220928… | 22 / 240 | 148 / 144 / 92 | 50,68 % | 61,67 % | 0,5911 | 56,86 % / 27,17 % |
| Test histórico, mismo corte | 5 / 43 | 21 / 46 / 22 | 31,34 % | 48,84 % | 0,4393 | 40,82 % / 15,50 % |

El punto previo 0,05452 en test tenía 21 TP y 61 FP. Congelar el corte más alto redujo 15 FP con los mismos 21 TP. El piso del 50 % se usa al elegir en val y el desempeño en test fue 31,34 %. A 1280, mismo peso y las mismas 22 fotos, se alcanzó F2 0,6086, con 153 TP, 144 FP y AP50–95 26,17 %. A 1536, F2 0,5816 y AP50–95 22,94 %. Se publicó 1024 por AP50–95 de máscara. Las métricas de val durante entrenamiento, el punto F1 interno de Ultralytics y este punto F2 responden a protocolos diferentes.

En la revisión se unieron los índices de referencia de `predictions.csv` con los polígonos para un estrato descriptivo de **más de 4 y hasta 8 px** de ancho mediano. Val recuperó 11 de 21 referencias de ese rango y test 0 de 5. Para >8 px fue 137/219 y 21/38. No hubo referencias ≤4 px en los dos splits. Son conteos descriptivos sobre máscaras anotadas, sin calibración física. Por foto, en test s los aciertos variaron entre 1 y 6, el recall entre 12,5 % y 100 % y los falsos positivos entre 5 y 15. La evidencia de cinco fotos carece de tamaño para atribuir la caída a una condición específica.

## 8. Inferencia, medidas y reportes

### 8.1 Ruta local

`infer.py:26–132` descubre fotos, usa SHA-256 para agrupar copias iguales, conserva un representante y rotula los alias `duplicada`. Si un hash cruza Dogbones, pone atribución pendiente y deja Dogbone y posición vacíos. Si cruza mezclas también borra mezcla. El índice aumenta por carpeta y la posición nominal es inicio + índice × paso, solo dentro de [0, longitud de ensayo]. El modo de una foto puede dejar índice y posición vacíos. El CSV tiene uno o más registros de detección por foto, o un registro de estado `sin_detecciones`, `error` o `duplicada`. Un error devuelve señal de fallo tras escribir el informe. Cuando `--overlays` está activo, sobrepone verde a las máscaras en coordenadas originales. En inferencia sin etiquetas ese verde identifica predicción.

`crack_measurement.py:7–25` es el código compartido. Obtiene un esqueleto de un píxel de grosor y para cada punto $s$ del esqueleto calcula el diámetro aparente $w(s)=2D(s)$, donde $D(s)$ es la distancia euclidiana aproximada al fondo más cercano. Usa `cv2.DIST_L2` con ventana 5 y añade fondo de un píxel para tratar el borde. Exporta media, mediana y máximo de $w$, número de píxeles de la máscara y número de píxeles del esqueleto. El último es un indicador de longitud discreta. Para una diagonal, los pasos sobre la cuadrícula no equivalen siempre a un píxel de longitud euclidiana. La discretización, las bifurcaciones y el recorte en borde pueden sesgar el diámetro.

El área de una instancia es $A_i=\#M_i$ en px². El área por imagen es $A_u=\#(\bigcup_i M_i)$. El cociente por grupo es $100\sum_j A_{u,j}/\sum_j W_jH_j$ entre fotos procesadas. El organizador vuelve a cargar los PNG para verificar áreas y uniones y atribuye a Dogbone solo fotos con identidad confirmada. Errores y alias quedan fuera del denominador de área, mientras fotos buenas sin detecciones aportan área total y cero área agrietada. Se conserva el marco completo como denominador. El solape entre fotos permanece. `organizar_resultados_local.py:18–107, 164–189`.

La comparación manual usa secciones de centro $(x,y)$ y dirección $(d_x,d_y)$, muestreo cada 0,25 px y ancho del tramo contiguo de una única máscara que cubre el centro. Omite secciones ambiguas o sin coincidencia. Es una medición transversal puntual distinta del diámetro medio muestreado sobre el esqueleto. Escribe MAE, sesgo firmado y cobertura. En la revisión se encontró un único reporte de este tipo en un **fixture sintético**: 2,5 px de referencia, 3,0 px predichos, MAE=0,5 px, sesgo=+0,5 px y cobertura=1 de 1. No existe un resultado equivalente comprobado en fotos de ECC. `organizar_resultados_local.py:110–161`, `outputs/verification/fixtures/synthetic/{manual.csv,comparacion_manual.csv,resumen_comparacion_manual.csv}`.

### 8.2 Ruta histórica

`crack.py:55–124, 161–210, 217–282, 284–450, 580–740` descubre las imágenes, envía al servicio con la configuración indicada, extrae listas de predicción y obtiene ancho. La prioridad es campo de ancho explícito, luego polígono rasterizado y luego eje menor de caja. Los datos escalares del resultado se usan cuando faltan listas reconocidas. Puede tomar un factor mm/px o ancho/alto físico de imagen. Guarda los JSON crudos solo si se pide `--save-json`. El `--dry-run` inventaría entradas sin llamadas remotas, mientras `--check-api` usa una imagen sintética. El avance de 5 mm configura índice espacial y no una conversión automática. El flujo remoto histórico dejaba posiciones nominales hasta 105 mm en dos fotos del archivo. El local deja posiciones fuera del intervalo vacías.

`organizar_resultados_crack.py:1170–1370` reconoce salida local mediante la columna `ruta_mascara` y la delega. Para histórico utiliza por defecto `image-width`, $s_{\mu m}=1000 W_{mm}/\operatorname{mediana}(W_{px})$. En los diez Dogbones archivados, $W_{mm}=5$ y $W_{px}=1280$, de modo que quedan **3,90625 µm/px**. Es una escala asumida y exige verificar que la foto represente ese campo real. $w_{mm}=w_{px}s_{mm}$, $A_{mm^2}=A_{px^2}s_{mm}^2$. El modo `step-registration` estima desplazamiento horizontal entre tomas con ORB, distancia Hamming, ratio de 0,75, transformación parcial afín con RANSAC y filtros robustos. Usa $s_{\mu m}=1000\Delta x_{mm}/\operatorname{mediana}(|d_x|)$, con al menos tres pares retenidos. Es alternativo y el reporte principal lo descartó por estimaciones de ancho mayores y sensibilidad del registro. `organizar_resultados_crack.py:84–325, 860–899`.

El histórico deduplica por mezcla, probeta, foto e índice de predicción en las tablas de grietas. Los resúmenes crudos preservan otro conteo, con `n_predicciones` computado por índice no nulo y `errores` por campo presente. La frase «no devolvió predicciones» puede sumar en este último en el archivo crudo, aunque la tabla limpia clasifica la fila como `sin_deteccion`. La proporción histórica de área usa la suma de áreas por máscara. La tabla nominal de ensayo divide por $L\times\operatorname{mediana}(H_{mm})$ por Dogbone y suma denominadores por mezcla. El Excel rotula «Grietas unicas» y en realidad muestra observaciones deduplicadas en CSV, con posibilidad de repetición de la misma grieta física entre fotos.

## 9. Evidencia disponible y límites para una defensa

| Evidencia | Lectura segura |
|---|---|
| `202610/resultados_crack_global/` | 204 archivos de foto, 208 observaciones con medición por máscara y 118 fotos sin detección en su reporte limpio. Los anchos medios de instancia histórica observados van de 27,12 a 225,93 µm bajo la escala asumida. |
| `outputs/inference/vicente_yolo11n_1024/` | 204 rutas, 200 fotos únicas, 1073 máscaras, 82 fotos sin detecciones, cuatro alias y cero errores. El lote usa n, score 0,028425… y unidades en px y px². |
| `outputs/inference/vicente_yolo11n_referencia/` | Mismo hash de peso y score declarado, 1075 observaciones y áreas ligeramente diferentes. La causa exacta de las diferencias entre lotes no está demostrada. El nombre `referencia` de la carpeta no equivale a medición manual. |
| `outputs/yolo11s-refinement/infer-threshold-boundary/` | Foto real de val de 1280×720 con 30 máscaras y unión de 69 290 px², 7,518 % del cuadro. Instancia 0: media 9,331 px, mediana 9,994 px, máximo 14 px y área 2730 px². |
| `outputs/yolo11s-refinement/diagnosis/` | Con el corte publicado hubo 79 FP de IoU máximo [0,15,0,50), 12 duplicados con IoU ≥0,50 y 53 FP de IoU <0,15. También 92 FN en val. Son categorías de solape, no causas físicas confirmadas. |
| `outputs/verification/` | Smoke, snapshot intermedio, prueba del borde de umbral, foto vacía, JPEG defectuoso y fixture sintético de ancho. Son comprobaciones funcionales de la lógica de salidas. |
| 98 fotos independientes | Falta rotular y confirmar fondos. No hay valor medido de AP o recall externo sobre ellas. |
| Validación física | Falta patrón de escala, variable de captura por probeta, comparación manual en ECC y análisis de incertidumbre de área y ancho. |

### Fragmentos críticos para explicar el código

```python
# crack_measurement.py:11–17, extracto
skeleton = skeletonize(binary)
padded = np.pad(binary.astype(np.uint8), 1)
distance = cv2.distanceTransform(padded, cv2.DIST_L2, 5)[1:-1, 1:-1]
widths = 2.0 * distance[skeleton]
```

```python
# infer.py:103–109, extracto
union = np.zeros((height, width), dtype=bool)
detections = []
for index, confidence, cls, mask in instances:
    if confidence < threshold:
        continue
    union |= mask
```

```python
# evaluate.py:63–71, extracto de P, R y F2
precision = tp / (tp + fp) if tp + fp else 0.0
recall = tp / total if total else 0.0
denominator = 4 * precision + recall
# El reporte usa 5 * precision * recall / denominator, o 0 si no hay denominador.
```

## 10. Reproducción en PowerShell

Entrar en `Crack Pattern/202630`. Para un entorno nuevo, seguir `202630/README.md` y comprobar Python 3.12 y ruedas PyTorch con CUDA 12.8 antes de instalar `requirements.txt`. Ejecutar `derive_data.py --source .\dataset` solo si se necesita generar un derivado. Tiene protección contra sobrescritura. Se pueden especificar `--output` nuevo y `--photos` con la campaña de lectura. Pasar explícitamente el peso s publicado evita los defaults del peso n de entrenamiento o evaluación. Un ejemplo de evaluación e inferencia con resultados en rutas nuevas es:

```powershell
Set-Location -LiteralPath '.\Crack Pattern\202630'
$py = '.\.venv\Scripts\python.exe'
$data = '.\derived\ecc-v4-crack\data.yaml'
$weights = '.\artifacts\yolo11s-ecc\best.pt'
$threshold = '.\artifacts\yolo11s-ecc\threshold.json'
$tag = [guid]::NewGuid().ToString('N')
$base = ".\outputs\revision-$tag"

& $py .\train.py --data $data --dry-run
& $py .\evaluate.py --data $data --weights $weights --split val --min-precision 0.50 --imgsz 1024 --overlays --output "$base\val"
& $py .\evaluate.py --data $data --weights $weights --split test --threshold $threshold --imgsz 1024 --overlays --output "$base\test"
& $py .\infer.py --source '..\202610' --weights $weights --threshold $threshold --imgsz 1024 --step-mm 5 --test-length-mm 100 --limit 2 --overlays --output "$base\infer"
& $py ..\organizar_resultados_crack.py --global-dir "$base\infer"
```

La opción `--device cpu` es válida para inferencia y evaluación. En entrenamiento, `--dry-run` valida datos sin entrenar. Una corrida nueva de s usa `--model-size s --epochs 150 --imgsz 1024 --batch 2 --workers 2 --run-name` con nombre disponible. El README contiene la receta para reanudar y para `--initial-weights`. Para medición manual, `--reference-csv` del organizador local necesita las columnas `ruta_relativa,referencia_id,x_px,y_px,dx,dy,ancho_referencia_px` y claves únicas. Los resultados locales se escriben dentro de `202630`.

Desde `Crack Pattern`, `python .\crack.py --input .\202610 --dry-run` inventaría fotos de la campaña. El envío remoto es una ejecución distinta y requiere autorización para enviar imágenes. Para regenerar tablas históricas se apunta `organizar_resultados_crack.py` a una copia de trabajo del CSV fuera de `202610`, con rutas `ruta_imagen` resolubles y directorio de trabajo controlado. El organizador crea subcarpetas de mezcla relativas al directorio de trabajo. Si se reubican los CSV en otro equipo, validar o adaptar las rutas en la copia, nunca en la única copia de la campaña.

## 11. Preguntas abiertas y prioridad experimental

1. ¿Qué fotos históricas corresponden al mismo espécimen, fase de carga y región? Recuperar registro de adquisición y agrupar splits por Dogbone/sesión.
2. ¿Cuántas instancias muy finas y negativos difíciles se pueden medir con acuerdo de anotadores? Completar las 98 fotos de la reserva, estratificar por ancho y registrar los desacuerdos.
3. ¿Cuál es la exactitud física del ancho? Medir secciones manuales repetidas con escala coplanar, reportar MAE, sesgo y cobertura, y comparar el resultado con el ancho sobre máscara humana antes de atribuir el error a YOLO.
4. ¿Qué cobertura real aporta cada foto? Definir región de probeta, comprobar solapamiento y distinguir geometría visible de una medida global del ensayo.
5. ¿Qué configuración conviene para el uso? Comparar umbral, resolución, posprocesamiento y arquitecturas en la misma reserva, congelando el protocolo antes de evaluar. Medir falsos positivos por foto, recall por espesor, AP estricto, error de área y ancho, y tiempo de extremo a extremo.
6. ¿Por qué cambian observaciones entre lotes de mismo hash y corte? Registrar versión exacta, carga de datos, modo de precisión numérica y las máscaras caso por caso. Los dos lotes archivados difieren en dos observaciones totales.

## 12. Índice de evidencia técnica

| Fuente | Dónde verificar |
|---|---|
| Entradas y etiquetas | `202630/prepare_data.py:37–70, 79–220, 225–289`, `derive_data.py:19–161`, `dataset/data.yaml`, `README.dataset.txt`, `README.roboflow.txt` y `derived/ecc-v4-crack/{manifest.csv,independent_inventory.csv,independent_pending.csv}`. |
| Modelo y entrenamiento | `202630/train.py:23–75, 86–186`, `artifacts/yolo11s-ecc/{best.pt,threshold.json,README.md}`, `runs/segment/vicente_yolo11{n,s}_1024/{args.yaml,provenance.json,results.csv}`, `outputs/monitoring/` y código de Ultralytics 8.4.226. |
| Protocolo, métricas y errores | `202630/evaluate.py:18–225`, `outputs/evaluation/`, `outputs/yolo11s-refinement/`, `outputs/diagnose_yolo11s.py:13–84`, `outputs/verification/`. |
| Predicciones y medición | `202630/mask_io.py:15–50`, `infer.py:17–161`, `crack_measurement.py:7–25`, `organizar_resultados_local.py:18–188`, `outputs/inference/`. |
| Ruta remota y física | `crack.py:55–124, 161–210, 284–571, 580–740`, `organizar_resultados_crack.py:84–899, 1170–1367`, `INSTRUCCIONES_CRACK.md`, `202610/resultados_crack_global/` y `202610/(1)/resultados_crack/NOTA_CALIBRACION.txt`. |

