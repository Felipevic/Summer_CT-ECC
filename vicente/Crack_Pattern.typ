#let ink = rgb("#182f42")
#let soft = rgb("#456075")
#let teal = rgb("#007c78")
#let gold = rgb("#9b4a17")
#let paper = rgb("#edf5f6")
#let edge = rgb("#d1dfe7")
#let sans = ("Segoe UI", "Libertinus Sans", "Libertinus Serif")
#set document(title: "Crack Pattern · Segmentación y medición de grietas en ECC", description: "Documento de estudio y auditoría técnica de YOLO11s-seg")
#set text(font: "Libertinus Serif", lang: "es", size: 11pt, fill: ink)
#set par(justify: false, leading: .65em, spacing: .79em)
#set list(indent: 5pt, body-indent: 6pt, spacing: .52em)
#set page(paper: "a4", margin: (top: 22mm, bottom: 20mm, left: 19mm, right: 19mm),
  header: context if counter(page).get().first() > 1 {
    set text(font: sans, size: 8pt, fill: soft)
    [CRACK PATTERN #h(1fr) DOCUMENTO DE ESTUDIO Y REFERENCIA TÉCNICA]
  },
  footer: context if counter(page).get().first() > 1 {
    set text(font: sans, size: 8pt, fill: soft)
    [SUMMER CT-ECC #h(1fr) #counter(page).display("1")]
  },
)
#set heading(numbering: "1.1")
#show heading.where(level: 1): set text(font: sans, size: 19pt, weight: "bold", fill: ink)
#show heading.where(level: 2): set text(font: sans, size: 13pt, weight: "bold", fill: teal)
#show heading.where(level: 3): set text(font: sans, size: 10.3pt, weight: "bold", fill: ink)
#show heading: set block(above: 1.12em, below: .57em)
#show link: set text(fill: teal)
#show figure.caption: set text(size: 9.2pt, fill: soft)
#let code(x) = text(font: "DejaVu Sans Mono", size: 8.8pt, x)
#let src(x) = block(above: .45em, below: .7em, text(font: sans, fill: soft, size: 8.3pt, x))
#let note(body) = block(width: 100%, fill: paper, stroke: (left: 2.5pt + teal), inset: (x: 11pt, y: 8pt), radius: (right: 3pt), body)
#let gridtable(widths, headers, ..cells) = {
  set text(size: 9.65pt)
  table(columns: widths, align: left + top, inset: (x: 6pt, y: 5pt), stroke: (x: none, y: .45pt + edge),
    fill: (_, y) => if y == 0 { ink } else if calc.odd(y) { rgb("#f4f8fa") },
    table.header(..headers.map(h => text(font: sans, size: 8.6pt, fill: white, weight: "bold", h))),
    ..cells.pos().map(c => table.cell(breakable: false, c)))
}
#let art(name, caption, width: 100%) = figure(image("figuras/" + name, width: width), supplement: [Figura], caption: caption)
#let qa(q, short, long) = block(breakable: false, above: .9em, below: .9em)[
  #text(font: sans, weight: "bold", fill: teal, q) #linebreak() *Respuesta oral.* #short   *Para profundizar.* #long
]

#v(25mm)
#text(font: sans, weight: "bold", size: 12pt, fill: teal)[SUMMER CT-ECC]
#v(5mm)
#line(length: 47mm, stroke: 2pt + teal)
#v(7mm)
#text(font: sans, size: 38pt, weight: "bold")[Crack Pattern]
#v(2mm)
#text(font: sans, size: 21pt, fill: soft)[Segmentación y medición de grietas en probetas ECC]
#v(8mm)
#text(size: 13pt)[Documento de estudio, referencia técnica y preparación de la defensa oral]
#v(12mm)
#image("figuras/06-caso-real.png", width: 100%)
#v(7mm)
#text(font: sans, size: 9pt, fill: soft)[Fotografía de validación, referencia anotada y salida de YOLO11s-seg. El caso completo se desarrolla en el capítulo 9.]
#v(1fr)
#text(font: sans, size: 9.4pt, fill: soft)[15 de diciembre de 2026 · Auditoría del repositorio local Rama vicente/yolo11-crack-seg · revisión 3bfab09]
#pagebreak()

= Resumen ejecutivo <resumen>

Crack Pattern analiza fotografías de probetas de compuestos cementicios diseñados, conocidos por la sigla inglesa ECC. El objetivo es acelerar una tarea de laboratorio: ubicar grietas superficiales y describir el patrón que forman. La extensión, la cantidad y la apertura de estas grietas son variables de interés para estudiar el material. A partir de las fotografías se generan observaciones reproducibles para personal de laboratorio, investigadores y estudiantes que comparan probetas bajo un protocolo común. La relación con la permeabilidad proviene de estudios de materiales y exige ensayos propios [E1].

El modelo local auditado, *YOLO11s-seg*, recibe una fotografía y devuelve cajas, confianza, clase y una máscara binaria por instancia de grieta. La máscara identifica qué píxeles pertenecen a cada predicción. El código del proyecto mide un ancho aparente con el esqueleto de esa máscara, cuenta el área de su unión con otras máscaras y agrega observaciones por foto, probeta y mezcla. Los anchos locales se expresan en píxeles y las áreas en píxeles cuadrados. Los reportes permiten revisar tanto las máscaras como las mediciones.

La inteligencia artificial aporta una forma de localizar grietas con distintos trazados y apariencias aprendiendo de ejemplos anotados. La medición posterior se realiza con reglas geométricas explícitas. La rama conserva, además, un flujo previo que envía imágenes a Roboflow y produce reportes históricos. Cada ejecución debe identificarse por su modelo, su configuración y la forma en que se construyó la medida.

#gridtable((1.13fr, 1.87fr), ([Evidencia], [Lectura para la defensa]),
  [Modelo publicado], [YOLO11s-seg de una sola clase, 10,08 millones de parámetros y confianza operacional de 0,07922 a tamaño nominal 1024.],
  [Validación histórica], [22 fotos y 240 referencias. Hubo 148 aciertos, 144 falsas alarmas y 92 omisiones. Precisión 50,68 % y recall 61,67 %. AP50–95 de máscara 27,17 %.],
  [Test histórico], [5 fotos y 43 referencias. Hubo 21 aciertos, 46 falsas alarmas y 22 omisiones. Precisión 31,34 % y recall 48,84 %. AP50–95 de máscara 15,50 %.],
  [Estado], [Prototipo de investigación con entrenamiento, evaluación, inferencia y geometría ejecutables. Quedan 98 fotos únicas de una prueba independiente pendientes de anotar y una validación del ancho con referencias manuales.],
)
#src[Fuentes [R1], [R3], [R4], [R7] y [R8]. Los porcentajes usan las referencias de máscara de cada partición.]

== Explicación oral en unos 30 segundos

#note[«En el laboratorio queremos describir cómo se agrietan las probetas ECC. Nuestro sistema toma una foto, usa YOLO11 para delinear las grietas y calcula su ancho aparente y el área que ocupan en la imagen. Ya entrenamos y evaluamos el modelo local. En cinco fotos históricas recuperó 21 de 43 grietas anotadas. Ahora necesitamos validar el rendimiento en probetas independientes y contrastar el ancho con mediciones de referencia».]

#pagebreak()
#outline(title: [Índice], depth: 2, indent: auto)
#pagebreak()

= Problema, objetivo y alcance <problema>

== De la probeta a una pregunta computacional

Los ECC son materiales cementicios reforzados con fibras, diseñados para desarrollar múltiples grietas relativamente finas bajo ciertas condiciones de carga. En una campaña experimental interesa saber dónde aparecen, cuánto se abren y cómo varía el patrón entre probetas. Una probeta tipo _Dogbone_ se identifica en las carpetas con un código de mezcla y un identificador, por ejemplo, `(8)_DB2`. La zona fotografiada se registra en secuencias. En la configuración documentada se usan 5 mm como avance nominal entre tomas y 100 mm como longitud nominal del ensayo. La equivalencia entre esos valores y el campo visual de cada fotografía requiere datos de captura o medición de escala. [R2, R6, E1]

La inspección visual puede reconocer patrones que un algoritmo aún confunde, pero se hace lenta al revisar cientos de fotos. Además, la persona debe decidir dónde empieza una grieta, si dos tramos pertenecen a una misma instancia y en qué punto orientar una medición. El sistema reduce trabajo repetitivo y ofrece artefactos para auditar decisiones. Un conjunto de referencias humanas bien definido sigue siendo necesario para saber cuánto mide y qué omite.

- *Objetivo del sistema.* Caracterizar en fotografías observaciones de grietas por máscara, ancho aparente y área, siguiendo la trazabilidad de cada foto hasta su probeta o mezcla.
- *Objetivo del modelo.* Dada una imagen, localizar instancias de `Crack` y delinear su extensión visible. La unidad objetivo del modelo es una instancia anotada en una foto.
- *Objetivo geométrico.* Dada una máscara válida, estimar el ancho con una convención reproducible, calcular el área visible y documentar el método y sus unidades.
- *Objetivo experimental futuro.* Estimar error y cobertura frente a referencias físicas o manuales, con separación por probeta y condiciones de captura conocidas.

== Qué cuenta como éxito

Una imagen puede mostrar tres grietas visibles, dos sombras y un borde de la probeta. Detectar dos grietas correctamente, confundir una sombra y omitir la tercera produce dos aciertos, una falsa alarma y una omisión. Si las dos máscaras correctas se extienden varios píxeles por fuera del borde real, sus anchos todavía pueden estar sesgados. En otra imagen, dos predicciones pueden describir fragmentos de la misma grieta. El total de observaciones sube aunque el número de grietas físicas permanezca.

Una salida útil requiere cobertura suficiente en el rango de anchos de interés, límites de falsos positivos compatibles con el tiempo de revisión y un error geométrico menor que la diferencia entre mezclas que se quiera interpretar. También requiere una escala trazable si se informan micrómetros, manejo de fotos fallidas y reglas para tratar solapamientos o imágenes repetidas. El repositorio ofrece un flujo 2D por fotografía. Las grietas internas, la apertura a profundidad, el seguimiento de una grieta entre fotos y la predicción de permeabilidad quedan fuera de la evidencia obtenida.

= Fundamentos de IA y visión <fundamentos>

== De la imagen a los números

#gridtable((.86fr, 1.06fr, 1.72fr), ([Concepto], [Intuición], [Cómo aparece en el proyecto]),
  [Píxel], [Una celda de una cuadrícula.], [Cada celda de una fotografía en color tiene tres valores. Con 8 bits por canal, típicamente cada valor original está entre 0 y 255.],
  [Canal], [Una hoja de la cuadrícula.], [Los canales RGB codifican rojo, verde y azul. OpenCV entrega BGR por defecto y el predictor los reordena para la red.],
  [Resolución], [Ancho y alto de la cuadrícula.], [Una foto de 1280 × 720 tiene 921 600 píxeles. La resolución de almacenamiento puede diferir del tensor que entra al modelo.],
  [Tensor], [Un arreglo de varias dimensiones.], [Una entrada se representa como B × C × H × W. B es lote, C canales, H alto y W ancho. El modelo opera sobre números en punto flotante, con entrada escalada dividiendo por 255 en inferencia.],
  [Mapa de características], [Una imagen de respuestas.], [Un canal interno destaca patrones que activan ciertos filtros. La capa 4 genera 256 mapas por foto, cada uno con una malla más gruesa que la original.],
)

== Inteligencia artificial, aprendizaje y red neuronal

*Inteligencia artificial* agrupa sistemas que realizan tareas como reconocer patrones o tomar decisiones. *Aprendizaje automático* ajusta un modelo a partir de datos. *Aprendizaje profundo* usa redes con varias transformaciones entrenables. *Visión por computador* aborda problemas a partir de imágenes o video. Aquí el aprendizaje es supervisado: cada foto de entrenamiento llega acompañada por polígonos que describen las grietas de referencia.

Una *neurona artificial* combina entradas con pesos, añade un sesgo cuando corresponde y aplica una función de activación. Puede imaginarse como un detector que se activa ante ciertas combinaciones de señales. Una *capa* aplica muchas transformaciones, a menudo en paralelo. Encadenar capas permite que la red combine respuestas locales para representar textura, trazados y contexto. Los *parámetros* son valores del modelo. Entre ellos están los pesos de los filtros y los parámetros aprendibles de normalización. Los *hiperparámetros*, como tamaño de imagen y tasa de aprendizaje, configuran el proceso de entrenamiento.

Una *convolución* desliza filtros pequeños sobre la imagen o un mapa interno. Cada filtro calcula productos y sumas con el vecindario. El mismo filtro se reutiliza en todas las posiciones. En un ejemplo didáctico, comparar intensidad a izquierda y derecha revela bordes. En YOLO los filtros se ajustan con los datos. Un *stride* de 2 toma posiciones cada dos píxeles del mapa de entrada y, aproximadamente, reduce a la mitad cada eje. Una red convolucional mezcla mapas, reduce resolución para ampliar el contexto y conserva rutas de mayor resolución para recuperar información espacial útil.

== Entrenar, predecir e inferir

Una *predicción* es la salida calculada por la red con los pesos que tiene en ese momento. Durante el *entrenamiento*, una función de pérdida convierte desacuerdos con la referencia en valores que el optimizador intenta reducir. La *retropropagación* aplica la regla de la cadena para calcular cuánto cambiaría la pérdida si se modifica un peso. El optimizador usa esos gradientes y su estado para actualizar los pesos. La *inferencia* aplica pesos ya ajustados a una entrada. En el uso local solo se ejecutan la pasada hacia adelante y las operaciones para convertir salidas en resultados. [E4, R5]

#art("07-activaciones-reales.png", [Activaciones reales del checkpoint en la misma foto de validación. Se muestra un canal por bloque con contraste ajustado por separado. Colores más claros representan activaciones mayores dentro de cada mapa. La visualización sirve para observar la pérdida progresiva de resolución y la diversidad de representaciones.])
#src[Inspección local con hooks en capas 0, 4, 10 y 16. Los canales ilustran el flujo. Atribuirles un rasgo físico específico requeriría una intervención o un estudio de activaciones.]

== Qué tareas puede resolver la visión por computador

#art("09-tareas-vision.svg", [Ejemplo didáctico de tareas de visión usando dos trazos esquemáticos. El panel de seguimiento representa identidades persistentes entre cuadros.])
#gridtable((.87fr, 1.25fr, 1.48fr), ([Tarea], [Salida típica], [Relación con Crack Pattern]),
  [Clasificación], [Una etiqueta para toda la imagen.], [Serviría para filtrar fotos con sospecha de grietas. Por sí sola carece de geometría.],
  [Detección], [Caja, clase y confianza por objeto.], [El head predice cajas y las usa para localizar y recortar instancias. La caja abarca mucho fondo en una grieta larga o diagonal.],
  [Segmentación semántica], [Una clase por píxel.], [Una unión de máscaras binaria se parece a una salida semántica de grieta. La unión se obtiene después de segmentar instancias.],
  [Segmentación de instancias], [Máscara individual para cada objeto.], [Tarea principal. Facilita medir cada observación y detectar solapes o duplicados.],
  [Pose], [Puntos clave asociados a una entidad.], [El esqueleto es una transformación geométrica posterior. No existen etiquetas ni head de pose para estas grietas.],
  [Seguimiento], [Identidad persistente en el tiempo o entre imágenes.], [El orden de fotos y los hashes resuelven orden y duplicados exactos. La identidad de grieta entre imágenes sigue abierta.],
  [Regresión], [Valor continuo, como ancho o distancia.], [El head regresa cajas con distribuciones de distancias. El ancho se mide sobre máscaras mediante un algoritmo posterior.],
)

= YOLO y la versión del proyecto <yolo>

== De la idea original a YOLO11-seg

YOLO significa _You Only Look Once_. El trabajo original de Redmon y colaboradores planteó predecir localización y clases con una evaluación principal de una sola red para cada imagen. El modelo local conserva esa filosofía de predicción densa en una única pasada principal. Durante la pasada se calculan múltiples mapas y ramas en paralelo lógico. Después se filtran las propuestas y se reconstruyen las máscaras. La arquitectura del artículo de 2016 tiene valor histórico y difiere del checkpoint actual. [E2, E3]

Una aproximación clásica con umbrales o bordes puede funcionar con iluminación y contraste controlados, pero puede marcar vetas y sombras. Un detector de dos etapas genera regiones candidatas y las refina después. Una red semántica como U-Net puede delimitar todo el material agrietado y requerir un método adicional para separar instancias. YOLO11-seg entrega la combinación de clase, caja y máscara a partir de features compartidos. Sus limitaciones incluyen competencia entre instancias cercanas, reducción espacial, máscaras limitadas por cajas y dependencia de anotaciones y condiciones de captura. Esta comparación motiva experimentos. La historia local no registra una selección frente a U-Net ni frente a un detector de dos etapas.

== Identidad, pesos y personalización

El checkpoint publicado es `202630/artifacts/yolo11s-ecc/best.pt`, de la corrida `vicente_yolo11s_1024`. La escala `s` aplica multiplicadores 0,50 de profundidad y 0,50 de ancho con tope base de 1024 canales en el YAML. `n` usa ancho 0,25 y se entrenó de forma separada. La biblioteca es *Ultralytics 8.4.226*, sobre *PyTorch 2.10.0+cu128* en el entrenamiento registrado. El modelo arranca con pesos oficiales `yolo11s-seg.pt` y el log registra 555 de 561 elementos tensoriales transferidos. Ese conteo corresponde a entradas del estado del modelo, no a 555 capas. El ajuste de pesos con los polígonos ECC es _transfer learning_ y _fine-tuning_. [R4, R5, E3]

Se conserva la topología YOLO11s-seg estándar de Ultralytics. La configuración cambia el número de clases a una y ajusta los pesos al dominio ECC. El trabajo específico del proyecto está en la preparación, el entrenamiento reproducible, la evaluación, la selección del umbral, la inferencia local y la medición por máscaras. Se eligió conservar 1024 por AP50–95 de máscara frente a las otras resoluciones probadas con el mismo checkpoint. La motivación original para elegir la variante `s` carece de un registro explícito. Hay evidencia para contrastar el rendimiento de `n` y `s` bajo protocolos concretos.

#art("01-arquitectura-conceptual.svg", [Arquitectura conceptual del checkpoint local. Se lee siguiendo las flechas, en dos filas. El trabajo geométrico posterior se muestra en el capítulo 9.])
#src[Checkpoint, YAML serializado e inspección local. Ultralytics v8.4.226, yolo11-seg.yaml y Segment. [R4, E3]]

= Arquitectura exacta de YOLO11s-seg <arquitectura>

== Topología verificada

#art("05-arquitectura-tecnica.svg", [Grafo de los 24 módulos de primer nivel. Las formas proceden de una pasada cuadrada de prueba B=1, 1024 × 1024. Las conexiones siguen los índices registrados en el checkpoint. La figura SVG contiene el mismo grafo a resolución vectorial.])
Cada bloque del backbone usa la salida anterior. Las entradas laterales del neck son 6→12, 4→15, 13→18 y 10→21. Cada `Concat` concatena la entrada inmediatamente previa y la lateral por canales. El head reúne 16, 19 y 22. En YOLO11, P3, P4 y P5 designan mapas con saltos de 8, 16 y 32 píxeles respecto a la entrada. P3 aporta la malla más densa de las tres, P5 resume contexto a mayor escala y P4 queda en un nivel intermedio. Todas las ramas se optimizan conjuntamente. [E3, R4]

#gridtable((.75fr,1.08fr,1.25fr,1.14fr), ([Índices], [Entrada], [Operación], [Salida C × H × W]),
  [0, 1, 2], [RGB / previo], [Conv, Conv, C3k2], [32×512², 64×256², 128×256²],
  [3, 4], [Previo], [Conv, C3k2 · P3], [128×128², 256×128²],
  [5, 6], [Previo], [Conv, C3k2 · P4], [256×64², 256×64²],
  [7–10], [Previo], [Conv, C3k2, SPPF, C2PSA · P5], [512×32² cada uno],
  [11–13], [10, 11+6, 12], [Upsample, Concat, C3k2], [512×64², 768×64², 256×64²],
  [14–16], [13, 14+4, 15], [Upsample, Concat, C3k2], [256×128², 512×128², 128×128²],
  [17–19], [16, 17+13, 18], [Conv, Concat, C3k2], [128×64², 384×64², 256×64²],
  [20–22], [19, 20+10, 21], [Conv, Concat, C3k2], [256×32², 768×32², 512×32²],
  [23], [16+19+22], [Segment], [37×21 504 + prototipos 32×256²],
)

== Parámetros, escalas y coste

#gridtable((1.04fr,1.86fr), ([Dato], [Valor y forma de obtención]),
  [Tamaño del checkpoint], [20 551 524 bytes, 20,55 MB decimales o 19,60 MiB. Tamaño en disco de la copia publicada.],
  [Parámetros], [10 082 675 en el checkpoint sin fusión. Backbone 5 441 984, neck 3 166 400 y head 1 474 291. Suma de parámetros por módulo.],
  [Gradientes], [El log de entrenamiento registra 10 082 659 parámetros con gradiente y 16 congelados en DFL. En el checkpoint publicado cargado para inferir todos tenían requires_grad desactivado.],
  [Profundidad], [24 bloques de primer nivel, 203 módulos hoja según el resumen Ultralytics y 355 objetos de módulo si se incluyen contenedores. El criterio de conteo debe acompañar la cifra.],
  [Coste estimado], [THOP vía get_flops, B=1, modelo sin fusión. 33,19 GFLOPs a 640² y 85,47 GFLOPs a 1024², con factor de dos sobre MACs. El cálculo aproxima las operaciones del modelo y no incluye lectura, posprocesamiento ni mediciones.],
  [Entrada rectangular real], [En el caso de 1280×720, la foto se reduce a 1024×576 y ya es múltiplo de 32. P3 72×128, P4 36×64, P5 18×32. Hay 12 096 posiciones y prototipos de 144×256.],
  [Salida cruda cuadrada], [64 logits de caja por posición, un logit de clase y 32 coeficientes de máscara. Tras decodificar cajas y aplicar sigmoide al score, hay 4 + 1 + 32 = 37 valores por posición.],
)
#src[Modelo cargado directamente con YOLO y hooks de PyTorch, y estimación get_flops de la versión instalada. El benchmark oficial para 80 clases y tamaño 640 no es el número de operaciones del checkpoint ECC. [R4, R5, E3]]

== Módulos del backbone y el neck

*Conv.* En los bloques de reducción, una convolución 3×3 con stride 2 procesa el vecindario, sigue con BatchNorm y activa con SiLU. BatchNorm estabiliza escalas de activaciones mediante estadísticas aprendidas durante entrenamiento. Al inferir se usan estadísticas acumuladas. SiLU, $x dot sigma(x)$, permite modelar interacciones no lineales. Reemplazar una reducción por stride 1 mantendría más muestras, aumentaría cómputo y exigiría revisar las uniones entre escalas.

*C3k2.* Es una variante de la familia CSP/C2f. Una proyección separa canales y parte de ellos se transforma en un bloque interno. Luego concatena rutas conservadas y procesadas y aplica una proyección final. La escala `s` convierte las repeticiones nominales de dos en una. Usa variantes con _Bottleneck_ en 2, 4, 13, 16 y 19, y con C3k en 6, 8 y 22. Las sumas residuales operan dentro de los bloques internos que las habilitan cuando coinciden los canales. Las conexiones largas del neck concatenan. Reducir C3k2 puede bajar coste y capacidad de mezclar rasgos. Una ablación con configuración equivalente puede evaluar esa compensación. [E3]

*SPPF, bloque 9.* Agrupa contexto usando max-pooling de 5×5 repetido en serie a stride 1, concatena las respuestas y proyecta canales. Las sucesivas operaciones alcanzan vecindarios efectivos equivalentes a 5, 9 y 13 muestras de la malla bajo la configuración estándar. El mapa permanece en P5. Puede sostener reconocimiento de trazos en contexto, aunque un máximo local puede privilegiar una textura fuerte. Removerlo exige una comparación con el mismo presupuesto y un banco de casos con fondos difíciles.

*C2PSA, bloque 10.* Proyecta, divide canales y procesa una parte con un PSABlock. En esa rama opera autoatención espacial con consultas, claves y valores, proyección y capa de alimentación hacia adelante con rutas residuales. El bloque conserva la otra parte y fusiona con una proyección. En `s` procesa 256 canales de la rama y usa 4 cabezas en ese PSABlock (256 // 64). En el tensor cuadrado, la atención opera sobre una malla 32×32, 1024 posiciones, para moderar el costo. Puede vincular trazos distantes o contexto repetitivo. La evidencia disponible cuantifica la red completa. Pesos de atención y capacidad de localización requieren evaluación adicional. [E3]

*Upsample y Concat, bloques 11–15.* El vecino más cercano duplica H y W. La concatenación agrega mapas del backbone que ya están en esa resolución. Replicar la malla profunda no restaura detalle perdido, pero mezclarla con el mapa lateral incorpora información de mayor resolución. Una variación posible es interpolación bilineal en la subida. Debe contrastarse en bordes delgados y sobre el cómputo.

*Fusión descendente, bloques 17–22.* Dos convoluciones con stride 2 y concatenaciones reenvían rasgos ya fusionados hacia P4 y P5. La topología combina una ruta descendente en resolución y una ascendente, con un diseño afín a FPN/PAN. Un cambio de escala afecta objetos alargados por dos razones: cada objeto tiene longitud y grosor, y una grieta muy larga puede ocupar una caja grande y seguir siendo delgada en P3. Una comparación estratificada por ancho y longitud es más informativa que una división basada solo en área de caja.

== Head, DFL y composición de máscaras

El módulo `Segment` usa las tres escalas. Las ramas de caja estiman cuatro distribuciones de 16 bins sobre distancias a los lados. El módulo DFL aplica softmax por lado y calcula su esperanza con los índices 0 a 15. Con el punto de referencia de la celda y el stride se obtiene la caja en coordenadas de entrada. Son puntos en una malla. La red carece de un conjunto de tamaños de caja ancla predefinidos para esta predicción. La rama de clase entrega un score para `Crack`. La rama de máscara entrega 32 coeficientes por candidato. La rama `Proto` recibe P3, usa convoluciones y una convolución transpuesta de stride 2, y genera 32 mapas compartidos, con 128 canales internos en este modelo. [E3, E5, E6]

Para una instancia $i$, la salida continua en cada posición del mapa es
$ ell_i (u,v) = sum_(k=1)^32 a_(i k) P_k (u,v). $
Aquí $P_k$ es un prototipo compartido y $a_(i k)$ es el coeficiente de esa instancia. El posprocesamiento escala la máscara y la caja a la foto, binariza el logit y recorta con la caja. La biblioteca alterna implementación densa y por regiones según cantidad de predicciones y tamaño. Un borde de caja estrecho puede truncar un trazo bien representado en los prototipos. Varios objetos parecidos pueden compartir señal y quedar demasiado unidos. Aumentar bases, añadir un nivel P2 o refinar localmente los bordes son hipótesis a medir. [R6, E3, E5]

#note[Para una entrada cuadrada la red analiza 128² + 64² + 32² = 21 504 posiciones. Son lugares desde los que se generan candidatos. El conjunto final es mucho menor después de confianza, supresión y descarte de máscaras vacías.]

= Encoder, neck y decodificación <encoder>

== Qué se codifica y qué se decodifica

Codificar significa transformar la entrada a una representación con la que sea más útil operar. Imagina resumir una foto en varias capas transparentes que destacan bordes, texturas y recorridos. Cada capa retiene información distinta y las hojas de menor resolución dicen menos del borde exacto. Un _decoder_ toma una representación y la convierte a un formato de salida, como etiquetas por píxel o una secuencia. Algunos modelos nombran dos módulos formales `Encoder` y `Decoder` y conectan sus etapas. Aquí los nombres formales de la arquitectura son *backbone*, *neck* y *head*. No hay módulos llamados Encoder ni Decoder en el grafo inspeccionado. El backbone cumple una función de encoder. La fusión del neck y el head contribuyen a la decodificación en sentido funcional, que termina al componer cada máscara y escalarla a la foto.

#art("02-encoder-decodificacion.svg", [Equivalentes funcionales del encoder y el mecanismo de decodificación. El cuello conserva y mezcla las conexiones laterales. Los prototipos se generan dentro del head y se convierten en instancias en el predictor.])
#gridtable((.86fr,1.18fr,1.18fr,1.32fr), ([Bloque], [Entrada → salida], [Fortaleza], [Límite y experimento]),
  [Backbone · función de encoder], [RGB → mapas P3–P5 con textura y contexto.], [Parámetros reutilizados en toda la imagen, contexto con SPPF y C2PSA.], [Reducción espacial puede ocultar una apertura estrecha. Comparar P2, SPPF o C2PSA con identidad y entrenar con mismo protocolo.],
  [Neck · fusión], [Mapas laterales y profundos → pirámide fusionada.], [Combina localización y contexto y distribuye evidencia entre escalas.], [Upsample replica muestras. Uniones de mapas pueden mezclar ruido. Ablación de ramas o interpolación con mediciones por ancho.],
  [Head + predictor · decodificación], [Pirámide → caja, score, coeficientes y máscaras nativas.], [Prototipos compartidos dan una máscara por instancia con coste acotado.], [Caja recorta y bases comparten resolución. Comparar resolución de Proto, umbral de recorte, NMS y refinamiento de bordes.],
)
Para evaluar el extractor, se pueden congelar pesos y medir la capacidad de un head idéntico sobre sus mapas, o reentrenar con una sola modificación estructural. Para evaluar el head, conviene mantener el backbone y su extracción constantes y contrastar recall fino, IoU/Dice y error de ancho. Una prueba con cajas de referencia y máscaras generadas separa de forma diagnóstica el error de recorte del error de delineado. Otra puede aplicar la medición geométrica a máscaras manuales y luego a máscaras predichas. En el proyecto no hay ablaciones controladas de encoder, neck ni head. Los valores de AP son de todo el modelo y su evaluación.



= Dataset, etiquetas y calidad <datos>

== Qué datos se usaron

El export alternativo se identifica como *ECC Cracks v4 BernardoV1*, licenciado CC BY 4.0 y atribuido en los README a Roboflow Universe, espacio Particle Tracking Velocimetry. El TXT del export declara 675 imágenes y fecha 3 de diciembre de 2026. Los nombres de origen incluyen capturas de septiembre de 2024 y junio de 2026. Los nombres indican una fecha probable de captura, pero el inventario no contiene los ajustes de óptica, iluminación, distancia, operador, fase de carga o protocolo de trazado. La página pública muestra otras versiones y métricas de un modelo publicado. Se tomó el export local como evidencia del contenido usado en esta corrida. [R3, E7]

#gridtable((1.24fr,.67fr,.57fr,.58fr,1.25fr), ([Copia], [Train], [Val], [Test], [Observaciones]),
  [ZIP original], [648], [22], [5], [675 JPG. Etiquetas con clases 0 «3» y 1 Crack. Fuente alterna.],
  [dataset/ versionado], [644], [22], [5], [671 JPG con TXT pareado. Las cuatro ausentes en train tienen polígonos defectuosos en el ZIP.],
  [Derivado de entrenamiento], [618], [22], [5], [645 JPG. Se excluyeron 26 etiquetas vacías sin confirmar. Las seis filas clase «3» duplicaban polígonos Crack y se retiraron.],
  [Instancias Crack derivadas], [4052], [240], [43], [Clase única ID 0. Los totales cuentan polígonos, incluidas variantes aumentadas.],
  [Orígenes por nombre], [215], [22], [5], [Nombre anterior a .rf. normalizado. Es un sustituto de identidad de foto, no de probeta.],
  [Independiente], [—], [—], [98], [101 rutas físicas en cinco Dogbones de 2026, 98 hashes únicos. Todas pendientes de etiqueta.],
)
#art("12-dataset.svg", [Distribuciones auditadas del derivado principal. Los nombres de origen aproximan cuántas fotos iniciales aportan las variantes. Las instancias son anotaciones por foto y pueden representar variantes de una misma toma.])

El train derivado contiene 21 tamaños de imagen: anchos 1144–1280 px y altos 642–720 px · 221 imágenes tienen 1280×720. Validación y test usan 1280×720. El export declara autoorientación y retiro de EXIF, junto con variaciones de flip horizontal, rotaciones de 90°, recorte de 0–20 % y cizallamiento de ±10°. Son aumentos del export. Los aumentos del entrenamiento en tiempo de ejecución se aplican además a las parejas imagen–etiqueta.

== Qué significa una anotación

Cada JPG se asocia por nombre relativo con un TXT. Una línea lleva primero el ID de clase y luego vértices $(x,y)$ normalizados dividiendo por ancho y alto. Por ejemplo, un fragmento real del TXT de validación empieza con `0 0.0380859375 0.6298833333333334 0.0390625 0.6308597222222222 …`. La primera pareja representa aproximadamente $(49,454)$ en una foto de 1280 × 720. El evaluador vuelve a escala píxel, redondea y rellena el polígono con `cv2.fillPoly`. La máscara resultante es el *ground truth operativo* de esa instancia. Un polígono es una anotación visual de referencia. La apertura física precisa exige una medición adicional.

La longitud mediana de los polígonos es 45 vértices en train, 59 en validación y 74 en test, con máximos 1803, 1391 y 1060. Los conteos muestran polígonos de distinta complejidad y orientan la inspección de casos con muchos vértices. La validación de formato comprueba clase, coordenadas finitas y normalizadas, al menos tres pares y geometría no degenerada. Cuatro etiquetas de train en el ZIP contienen filas con menos de tres pares. Una validación de formato por sí sola no estima la consistencia de límites, uniones, grosor ni rotulado cruzado entre operadores. [R3, R7, E7]

== Particiones, sesgos y riesgo de fuga

El flujo actual conserva las particiones de Roboflow y rechaza cruces entre particiones por nombre de origen, SHA-256 y Dogbone si se identifica. El manifiesto derivado tiene 98 filas vinculadas por nombre o hash con registros de 2026. El vínculo disponible varía por foto. Se reservan `(8)_DB1`, `(8)_DB2`, `(8)_DB3`, `(9)_DB1` y `(9)_DB2`. El inventario tiene 101 rutas: 20, 22, 20, 19 y 20 respectivamente. Tres hashes aparecen dos veces dentro de la reserva. Se conservan una vez para AP global y con atribución de Dogbone pendiente. La ausencia de identificadores de probeta para las fotos de 2024 impide demostrar independencia por espécimen en los splits históricos. Una secuencia con nombres distintos puede compartir zona, textura y momento de captura. El split alternativo aleatorio 80/10/10 de `prepare_data.py` se usa para datasets planos. El derivado auditado conservó sus splits existentes.

Quedan tres vacíos especialmente relevantes. Primero, los 26 fondos vacíos excluidos pueden contener negativos útiles o grietas sin marcar. Incluirlos requiere verificación. Segundo, el ancho fino de referencia se define sobre la máscara rasterizada. Val y test tienen cero referencias con mediana ≤ 4 px bajo ese procedimiento. Su rendimiento sobre ese estrato está indeterminado. Tercero, el material, la cámara y el estado del ensayo podrían confundir el efecto de la geometría. Un futuro dataset debería registrar esas variables, etiquetar fondos difíciles y separar por probeta y campaña. El artefacto con las 98 fotos solo se convierte en un split evaluable cuando se completan polígonos por hash o se confirman fondos, según `derive_data.py`.

= Entrenamiento y funciones de pérdida <entrenamiento>

== Cómo se ajustan los pesos

Una *época* recorre las muestras del train. En cada *batch* se transforman las fotos y sus polígonos de forma coherente y se calcula una predicción. El asignador elige posiciones positivas en función de clase y localización para supervisar caja, categoría y máscara. La pérdida produce gradientes a través de las ramas y del extractor compartido. AdamW combina estimaciones de momentos de gradientes con decaimiento desacoplado de pesos. La *tasa de aprendizaje* determina el tamaño de los pasos. La acumulación de gradientes puede unir señal de varios lotes antes de una actualización. Batch físico y batch nominal cumplen funciones distintas. Periódicamente se calcula rendimiento sobre validación. El mejor checkpoint se selecciona por _fitness_ de Ultralytics, media del AP50–95 de caja y de máscara en esta versión. El punto F2 congelado se elige después, mediante otro protocolo. [R5, R7, E4]

#art("04-entrenamiento.svg", [Entrenamiento y selección del checkpoint. La evaluación operativa posterior reusa pesos fijos y utiliza un criterio específico de máscaras.])

#gridtable((1.02fr,.97fr,1.94fr), ([Parámetro], [Configuración real], [Efecto técnico y prueba posible]),
  [Inicialización], [yolo11s-seg.pt oficial], [Transferencia COCO. Comparar con inicialización aleatoria o fine-tuning parcial mediante el mismo split y presupuesto.],
  [Épocas / paciencia], [150 máx. / 30], [Se ejecutaron 122 épocas y best fue la 92. Una paciencia mayor consume cómputo y podría capturar ganancia tardía.],
  [Entrada / lote], [1024 / batch 2], [Más resolución preserva detalle y sube memoria. Batch físico 2. nbs=64 parametriza acumulación y escalado del optimizador.],
  [Optimizador / LR], [auto → AdamW 0,002], [El log registra 0,9 de momento y weight decay 0,0005 para el grupo correspondiente. El lr0=0,01 de args fue sobreescrito. La tasa aplica warmup y descenso con lrf=0,01 y cos_lr=false.],
  [Warmup], [3 épocas], [Adapta el arranque, incluidas tasas y estados. Ajustar solo si hay inestabilidad o cambio de batch/memoria.],
  [Semilla / AMP], [42, deterministic, AMP], [AMP activo en registro. Reduce memoria y puede mejorar rendimiento. Determinismo facilita repetición dentro de un entorno controlado.],
  [Trabajadores / fracción], [2 / 1,0], [Dos trabajadores de carga. Se usan todas las imágenes del conjunto. Cambios de workers afectan principalmente el tiempo.],
  [Geométricos], [15°, trasl. 0,1, scale 0,3, flips 0,5], [Rotación, traslación, escala y flips de 50 % en ambos ejes. Validar que recortes y transformaciones preserven grietas estrechas y el contexto de captura.],
  [Mosaico], [0,5 · cierre en últimas 15 épocas nominales], [Combina imágenes y puede aumentar diversidad o alterar continuidad. La corrida terminó por paciencia en 122, antes del cierre nominal de mosaico al comenzar el tramo final de 15 épocas.],
  [Aumentos de color], [HSV 0,015 / 0,3 / 0,3], [Variación de matiz, saturación y brillo. Conviene compararla con variaciones registradas en el laboratorio. MixUp, CutMix y Copy-Paste tienen valor 0.],
  [Máscaras objetivo], [overlap_mask=true, mask_ratio=4], [Controla la construcción y resolución de máscaras de supervisión. Medir el efecto en franjas delgadas y contornos al cambiar la resolución.],
)
#src[train.py:86–154 y 157–187. Args.yaml, provenance.json, results.csv y logs de 202630/outputs/monitoring. [R5]]

Durante una corrida se escriben `best.pt`, `last.pt`, `args.yaml`, `results.csv` y `provenance.json`. Si se quiere continuar una corrida interrumpida, `--resume` exige su `last.pt`, estado de optimizador y misma identidad de datos. Si se desea cambiar configuración o partir del checkpoint final, `--initial-weights` inicia una corrida nueva. Las pérdidas de train registradas son agregados de optimización sobre entrenamiento, mientras los AP por época provienen de validación. Una red con pérdidas altas y AP bajo puede tener ajuste insuficiente. Una caída continua de train sin mejora de validación puede indicar saturación o sobreajuste. Atribuir este último a memorizar fotos requiere particiones independientes y repetir el experimento.

== Qué error mide cada pérdida del checkpoint

La versión instalada enlaza `SegmentationModel.init_criterion` con `v8SegmentationLoss` para un head `Segment`, pese al nombre histórico de la clase de la biblioteca. El código usa el asignador TaskAligned en esta ruta, combina clase y localización para seleccionar supervisión y reserva la rama de máscara para positivos. En la configuración auditada la ganancia caja/máscara es 7,5, la de clasificación 0,5 y la de DFL 1,5. La pérdida semántica opcional de otras variantes figura como columna cero para estas corridas. El head tiene una rama de clase y una de caja más los coeficientes de máscara. Carece de un logit separado de _objectness_ para esta ruta. [R5, E3, E6]

#gridtable((.87fr,1.42fr,1.38fr), ([Pérdida], [Qué calcula], [Por qué importa y cómo se lee]),
  [Caja · CIoU], [1 − CIoU entre caja supervisada y estimada, con pesos de asignación. CIoU considera solape, distancia de centros y relación de aspecto.], [Un valor menor refleja mejor localización de caja en esa supervisión. Una caja puede cubrir bien una grieta y delimitar mal su apertura.],
  [Clasificación · BCE], [Entropía cruzada binaria sobre logits y objetivos de clase blandos del asignador, normalizada por la suma de scores objetivo.], [Penaliza score alto en negativos y score bajo en positivos. Una pérdida baja no vuelve a la confianza una probabilidad calibrada.],
  [Cajas · DFL], [Clasificación entre bins vecinos a la distancia objetivo, ponderando por su distancia al valor continuo. Reg_max=16.], [Ayuda a localizar bordes de cajas con resolución sub-bin. Si el borde cae en 3,25, se distribuye peso 0,75 al bin 3 y 0,25 al bin 4, como ejemplo.],
  [Segmentación · BCE], [Compone logits de máscara con prototipos y coeficientes · BCE píxel a píxel, recortada por caja de referencia y normalizada por área.], [Penaliza interior omitido y fondo añadido. El área y la topología cambian aunque dos máscaras tengan pérdidas parecidas.],
)
La forma básica de BCE es $-y log(p) - (1-y) log(1-p)$, con objetivo $y$ y probabilidad $p$ derivada del logit. La implementación con logits evita problemas numéricos. La pérdida es diferenciable y guía la actualización · AP, F2 y precisión se calculan tras ordenar y emparejar predicciones bajo criterios de solape · F2 y la precisión operativa también aplican un corte de confianza. Son comparaciones discretas que sirven para evaluar el comportamiento final. Cambiar una ganancia puede reducir su propio término y empeorar otra salida. Para decidir conviene mirar mAP de máscara, recall fino, cobertura y el error geométrico a la vez.

= Sistema de extremo a extremo <flujo>

#art("03-flujo-sistema.svg", [Flujo real del sistema local, desde la foto hasta los reportes. Cada fila se lee según la dirección de sus flechas. La escala de ancho físico exige un procedimiento de calibración adicional.])

== Adquisición, reconocimiento y medición

#gridtable((.86fr,1.64fr,1.33fr), ([Etapa], [Transformación y salida], [Responsable y riesgo]),
  [Adquisición], [Fotos de la zona visible de la probeta, organizadas por mezcla y Dogbone.], [Campaña de laboratorio. Distancia, iluminación, desenfoque y perspectiva pueden cambiar la visibilidad.],
  [Descubrimiento], [Lista archivos soportados, omite directorios de resultados, calcula hash y posición si se conoce el orden.], [infer.py:26–52. Un duplicado exacto se agrupa. Un casi duplicado distinto sigue siendo otra foto.],
  [Lectura], [Bytes → OpenCV BGR. Conserva ancho y alto originales y marca error si no decodifica.], [mask_io.py:15–27. Si falla la lectura, no hay máscara ni medición.],
  [Preprocesamiento], [Letterbox conserva proporción, rellena si es necesario, BGR→RGB, HWC→CHW y divide por 255.], [Predictor Ultralytics. Compresión o reducción pueden eliminar indicios finos.],
  [Red y propuestas], [Backbone → neck → Segment. Salida densa con caja, clase y componentes de máscara.], [Checkpoint R4. El score indica un orden de confianza en ese dominio y configuración.],
  [Filtrado], [Confianza y NMS por IoU de caja. Reconstrucción y binarización de máscaras nativas.], [mask_io.py:30–50, infer.py:99–116. NMS puede dejar duplicados o suprimir una instancia cercana.],
  [Geometría], [Esqueleto, transformada de distancia, área por instancia y unión por foto.], [crack_measurement.py:7–25, infer.py:104–123. Máscara recortada o gruesa afecta ambas medidas.],
  [Entrega], [PNG binario opcionalmente superpuesto, CSV por detección y resúmenes por foto, Dogbone y mezcla.], [infer.py:124–132 y organizar_resultados_local.py:164 en adelante. Sin seguimiento, una grieta puede observarse en varias fotos.],
)
#src[La secuencia de operaciones proviene de los scripts locales. La etapa de adquisición se infiere de la estructura y de la convención documentada. [R2, R6]]

== Cómo se convierte una máscara en ancho

El esqueleto es un conjunto de píxeles de un trazo de un píxel de grosor que resume la topología de la región. Para cada píxel interior, la transformada de distancia encuentra aproximadamente su distancia euclidiana al fondo más cercano. El código añade un borde de fondo de un píxel y usa `DIST_L2` con máscara de 5. Sobre el esqueleto estima el ancho con dos veces esa distancia. Las salidas son media, mediana y máximo de esas muestras en px, área de máscara en px² y número de píxeles del esqueleto. El recuento del esqueleto es un descriptor de longitud discreta. Una trayectoria diagonal requiere una corrección geométrica si se espera una longitud euclidiana. [R6, E9]

$ w(s) = 2 D(s), quad D(s) = min_(b in "fondo") space d(s,b), quad A_i = |M_i|. $
El esqueleto puede desplazarse en bifurcaciones, una máscara engrosada eleva $D(s)$ y el borde añadido reduce artificialmente la distancia cuando una grieta cruza el marco. Incluso una línea binaria de un píxel puede recibir diámetro de dos píxeles con esta convención de centros. El ancho medio por instancia pondera los puntos del esqueleto. El máximo responde a un solo punto y conviene contrastarlo con percentiles robustos. La longitud del esqueleto y las mediciones de ancho no se convierten automáticamente a magnitudes físicas.

La unión por foto cuenta cada píxel una sola vez, incluso si dos predicciones ocupan el mismo lugar. Para grupos, se suman las áreas de unión y se dividen por los píxeles totales de las fotos procesadas. Es una razón por área fotografiada. El solape entre fotos y el fondo fuera de la probeta pueden alterar el denominador.
$ A_"unión" = | union.big_i M_i |, quad "porcentaje" = 100 dot (sum_j A_("unión",j))/(sum_j H_j W_j). $

== Ejemplo real seguido desde la foto hasta el CSV

La foto `WIN_20240923_12_57_26_Pro` de validación tiene 1280 × 720 y 27 anotaciones. Se cargaron los pesos publicados y se ejecutó una sola pasada ilustrativa con entrada efectiva 1024 × 576 y confianza congelada. El informe preexistente `infer-threshold-boundary` y la inspección actual encontraron 30 máscaras y una unión de 69 290 px², aproximadamente 7,52 % de la imagen. El criterio de coincidencia de la inspección produjo 16 TP, 14 FP y 11 FN en esa imagen. La activación de los bloques 0, 4, 10 y 16 aparece en @fundamentos. Las salidas cuantitativas siguientes proceden del registro del ejemplo y de la inspección actual. [R6, R7]

#art("06-caso-real.png", [La misma fotografía con sus polígonos de referencia y con la unión de las predicciones. Las máscaras de los paneles intermedio y derecho representan fuentes distintas.])
#art("08-medicion-real.png", [La primera predicción conserva una máscara estrecha dentro de una caja más amplia. El esqueleto se superpone en amarillo. La unión se muestra en blanco y respeta la resolución original.])
#gridtable((1.3fr,1.75fr), ([Campo], [Dato real del caso]),
  [Caja de la instancia 0], [x1≈48,49, y1≈449,02, x2≈152,51 y y2=720 px. Score ≈0,84259.],
  [Medición de la instancia 0], [Archivo histórico: ancho medio 9,331 px, mediana 9,994 px, máximo 14 px, 2730 px² de máscara y 269 píxeles de esqueleto. Inspección actual: 9,326 px y 2729 px².],
  [Superficie fotografiada], [1280×720 = 921 600 px². Área de unión 69 290 px². En la inspección, sumar las áreas de las 30 instancias habría dado 149 104 px² por contar solapes.],
  [Identidad y posición], [Foto de val. Al inferir un archivo aislado no se asignó Dogbone ni posición longitudinal. La salida individual deja las columnas milimétricas vacías.],
)
Las diferencias pequeñas de score y de alguna máscara entre el registro y la inspección deben registrarse al reproducir un umbral exacto. Una corrida puede variar en el límite incluso con el mismo peso si cambia la ruta, la precisión numérica o el contexto del predictor. En el registro archivado una predicción estaba exactamente en el umbral. La revisión no atribuye la diferencia a un único mecanismo.

= Inferencia y posprocesamiento <inferencia>

== Tres umbrales que conviene distinguir

#gridtable((.97fr,.84fr,1.8fr), ([Umbral], [Valor], [Uso]),
  [Confianza operativa], [0,079220928…], [Recorta las detecciones del peso s a 1024. Infer usa el float32 anterior como piso interno y vuelve a filtrar con comparación inclusiva para retener el caso de igualdad.],
  [IoU de NMS], [0,50 en predict], [Suprime candidatos por solape de cajas en la misma clase. Ultralytics 8.4.226 usa ese valor por defecto en predict para esta ruta. max_det=300.],
  [IoU del cotejo operativo], [≥ 0,50], [Compara máscara predicha con máscara anotada para contar TP, FP y FN. No usa la caja para decidir un acierto.],
  [Piso de confianza AP], [0,001], [Con model.val calcula AP con propuestas de score muy bajo incluidas. En val de la biblioteca, IoU NMS por defecto 0,70. El AP existe con independencia del corte operativo congelado.],
  [Ancho fino], [Mediana ≤ 4 px], [Comparación del ancho de la máscara de referencia rasterizada. Val/test históricos no contienen casos que cumplan este criterio.],
)
#src[Inferencia local: mask_io.py:30–50, infer.py:55–123. Validación: evaluate.py:18–20, 121–156. Por defecto de librería: ultralytics/utils/__init__.py, engine/predictor.py y engine/validator.py. [R6, R7, E3]]

*Caja y NMS.* Una caja es un rectángulo que delimita una instancia. Se ordenan propuestas por confianza, se guarda la más alta y se suprimen otras cajas suficientemente solapadas, repitiendo el proceso sobre las restantes. El head auditado tiene `end2end=False`. La supresión está en el predictor y trabaja sobre cajas, incluso para segmentación. Dos cajas pueden solaparse mucho aunque las grietas estén separadas. Dos fragmentos del mismo trazo pueden tener cajas que no se solapan lo suficiente para suprimirlos.

*Recuperación de coordenadas.* La biblioteca compensa la escala y el relleno de letterbox para recuperar cajas $x_1,y_1,x_2,y_2$. Con `retina_masks=True` reconstruye a la forma de la imagen original. La versión inspeccionada compone logits, reescala, binariza en torno a cero de logit y recorta por caja, con una rama optimizada por región cuando la pila densa sería grande. El wrapper verifica forma y número de máscaras y convierte el mapa disponible a binario. El tamaño original de una máscara exportada se refiere a sus dimensiones de archivo. La información visual disponible sigue limitada por lo que llegó a la red y a Proto.

*Consecuencia del umbral.* Subir la confianza quita candidatos débiles, puede eliminar FP y también TP. El recall no aumenta si el conjunto es un prefijo de las mismas propuestas. La precisión puede moverse en ambas direcciones. El umbral s a 1024 se escogió con un compromiso entre precisión y omisiones en validación. La confianza individual no es una probabilidad calibrada de acierto. Un valor de 0,07922 indica un punto de corte empírico en ese modelo y protocolo, no una afirmación de que la grieta tenga una probabilidad física de 7,9 %.

*Dónde queda el avance de 5 mm.* Con `--step-mm 5` la posición estimada es inicio + índice × 5 por carpeta, si queda entre 0 y 100 mm. No se convierte el ancho por esa vía. La inferencia deduplica SHA-256. Si una copia aparece en Dogbones distintos, borra su atribución a probeta y posición. Si las mezclas también difieren, la mezcla queda sin atribuir. El organizador distingue fotos procesadas, sin detección, con error y alias duplicados. Las fotos sin detección aportan área de imagen y cero área de grieta. Los errores se registran y quedan fuera del denominador de fotos procesadas. [R6]

== El flujo Roboflow que sigue presente

`crack.py` descubre imágenes y consulta un workflow HTTP con `requests` · `--model-id` permite una ruta alternativa de inferencia directa. La configuración histórica menciona `ecc-cracks-v2-logic`. El programa extrae listas o campos escalares del JSON, rasteriza polígonos cuando hay puntos y usa el estimador de distancia sobre la máscara. Hay respaldos con campos explícitos y el lado corto de la caja como aproximación. Si se aporta calibración el flujo histórico puede generar milímetros y micrómetros. Cada método debe rastrearse al CSV que lo generó. El repositorio no trae el grafo activo del servicio remoto ni prueba que corresponda al `best.pt` local. [R2]

`organizar_resultados_crack.py` decide su ruta según el esquema del CSV: datos locales con máscaras se delegan a `organizar_resultados_local.py`. Los históricos usan su procesamiento de calibración y agregación. En la tabla histórica, los 5 mm asociados al ancho completo de una imagen de 1280 px implican 3,90625 µm/px como escala asumida. Es distinto del avance entre fotografías. El modo alternativo de estimación por registro de fotos existe, pero la nota documenta que se descartó en el reporte principal por elevación de anchos y sensibilidad a encuadre y textura. El reporte histórico suma áreas de máscaras disponibles sin poder unir polígonos superpuestos si carece de los polígonos. El local sí calcula unión dentro de cada imagen. [R2, R8]



= Métricas y protocolo de evaluación <metricas>

== Qué se evalúa y con cuál referencia

Se usan dos recorridos. *AP de máscara* sale de `model.val` con confianza mínima 0,001. Ultralytics empareja a varios IoU, ordena las predicciones por score y construye la curva precisión–recall y calcula la envolvente de precisión. El *punto operativo* usa `predict_instances` a escala original, rasteriza cada referencia, ordena instancias por score descendente y asigna a la mejor referencia libre de la misma clase si el IoU es al menos 0,50. Los empates tienen un orden determinado por índice. Al trabajar con el prefijo de una lista ordenada por score, un umbral descarta la cola y preserva el emparejamiento de los candidatos de mayor score. Las dos rutas tienen preprocesamiento, parámetros de NMS y lógica de evaluación propios. Por eso las curvas de un barrido operativo y el AP de `model.val` no son intercambiables. [R7, E3, E8]

Una predicción que cumple coincidencia uno a uno es un *TP*, verdadero positivo. Una predicción sin coincidencia o redundante es *FP*, falso positivo. Una referencia que queda sin pareja es *FN*, falso negativo. Para detección de instancias no hay un conjunto natural de todos los lugares donde el sistema podría haber inventado una grieta. Por ello no se cuentan *TN*, verdaderos negativos, del mismo modo. La *accuracy* $(T P + T N) / (T P + T N + F P + F N)$ por píxel sería posible si se define fondo, pero una foto con 99 % de fondo obtendría 99 % prediciendo fondo en toda la imagen y omitiría todas las grietas. Val y test usan como unidad una instancia anotada por imagen. La métrica metrológica de ancho debe usar secciones o puntos con referencia de medición independiente.

#art("11-tp-fp-fn.svg", [Tres resultados posibles para una instancia, en un ejemplo didáctico. El punto operativo usa coincidencia uno a uno. Una segunda predicción de la misma referencia puede convertirse en falso positivo.])
#art("10-iou.svg", [Explicación didáctica de la intersección sobre unión. Las tres escenas usan dos máscaras de ocho celdas. Una predicción desplazada puede pasar IoU 0,50 y fallar 0,75.])
$ "IoU"(G,M) = (|G inter M|)/(|G union M|) = I/(A_G + A_M - I). $
$G$ es la referencia, $M$ la predicción, $I$ su número de píxeles comunes y $A_G$, $A_M$ sus áreas. El IoU va de 0 a 1. Con 8 píxeles por máscara y 6 compartidos, vale 6 / (8 + 8 − 6) = 0,60. En grietas finas, desplazar unos pocos píxeles puede bajar mucho el IoU. Una caja puede conservar un IoU alto mientras su máscara es deficiente.

== Precisión, recall, F1 y F2

$ P = (T P)/(T P+F P), quad R = (T P)/(T P+F N), quad F_beta = ((1+beta^2) P R)/(beta^2 P + R). $
Precisión responde «de lo que marqué, ¿cuánto coincide?». Recall o sensibilidad responde «de lo que estaba anotado, ¿cuánto recuperé?». Por ejemplo, si de 100 grietas anotadas se predicen 10 y 9 son correctas, la precisión es 90 % y el recall 9 %. La precisión favorece reducir revisión innecesaria. El recall favorece encontrar grietas antes de que se pierdan de los recuentos y distribuciones. Ambas son mejores cuando suben bajo el mismo protocolo. Deben acompañarse de los conteos y del criterio de asignación.

F1 usa $beta=1$ y equilibra precisión y recall. F2 usa $beta=2$, con mayor peso para recall. Equivalentemente, aquí $F_2 = 5 T P / (5 T P + F P + 4 F N)$. Con 148 TP, 144 FP y 92 FN, $P=148/292=0,50685$, $R=148/240=0,61667$, $F_1=296/532=0,5564$ y $F_2=740/1252=0,5911$. F1 se incluye como derivación didáctica. El evaluador propio guarda F2. Cuando no hay positivos predichos, el código representa precisión como cero. Cuando no hay referencias finas guarda recall fino vacío. La rutina de AP de Ultralytics reporta sus propios P y R en el punto que selecciona su curva F1, lo que explica diferencias con el punto F2. [R5, R7, E3]

== AP50 y AP50–95

*AP* promedia precisión efectiva al recorrer niveles de recall para una clase a un umbral IoU dado. El código genera una envolvente de precisión no creciente y promedia 101 niveles de recall de 0 a 1. Usa la precisión de la primera detección que alcanza cada nivel y cero por encima del recall máximo, conforme a compute_ap de la versión instalada. *mAP* promedia clases y, en AP50–95, los diez IoU de 0,50 a 0,95 con incremento de 0,05. Con una sola clase Crack, mAP50 coincide con AP50 para esa clase. En un ejemplo didáctico, un modelo con AP50=0,70 que cae progresivamente hasta AP95=0,10 puede promediar 0,40 en los diez IoU aun con recuperaciones razonables a 0,50. Los rangos altos evalúan contornos alineados con mayor exigencia.

$ "mAP50–95" = (1/(10 K)) sum_(c=1)^K sum_(j=0)^9 "AP"_(c,0.50 + 0.05 j). $
$K$ es el número de clases evaluadas. Con $K=1$, el promedio es sobre los diez criterios de solape de Crack. En validación del checkpoint publicado, AP50 de máscara es 56,86 % y AP50–95 27,17 %. En test histórico son 40,82 % y 15,50 %. El descenso al aplicar criterios más estrictos es coherente con dificultades de delineado. También participan omisiones y falsas alarmas en el área bajo la curva. AP sirve para comparar ranking y geometría promedio a través de scores. Usarlo como porcentaje de grietas acertadas en operación confunde dos preguntas. [R7, E8]

== Validación del ancho, área y tiempo

Sea $e_i = hat(w)_i-w_i$ para el ancho estimado y el de referencia de la misma sección. En $n$ secciones comparables, el *MAE* mide magnitud de error media en la propia unidad. El *sesgo* distingue tendencia a sobrestimar o subestimar. MSE promedia cuadrados y RMSE vuelve a la unidad original, penalizando más diferencias grandes. Por ejemplo, con errores $+2,-1,+3$ px, MAE=2 px, sesgo=1,33 px, MSE=4,67 px² y RMSE=2,16 px. Si un ancho de referencia de 10 px se estima como 12 px, el error absoluto relativo es 20 %. Cerca de cero el denominador amplifica ruido, y si es cero el cociente no está definido.
$ "MAE"=(sum_i |e_i|)/n, quad "sesgo"=(sum_i e_i)/n, quad "RMSE"=sqrt((sum_i e_i^2)/n). $

El organizador implementa comparación manual en la sección definida por centro $(x,y)$ y dirección $(d_x,d_y)$, con muestreo cada 0,25 px. Mide la corrida contigua que cruza el centro en la máscara. Solo se empareja si una máscara lo permite. Con cero candidatas marca ausencia y con varias ambiguas excluye el caso del MAE. Un ancho por sección de referencia difiere del ancho medio por instancia, que deriva del esqueleto. Backtest de áreas puede usar error absoluto y sesgo de fracción agrietada por foto con una región de interés de referencia. Reportar cobertura junto al MAE evita celebrar una cifra calculada en pocos casos fáciles. [R6]

Para medir rendimiento computacional, latencia es tiempo entre lectura y reporte para una entrada. Rendimiento por lote es fotos por segundo bajo carga. El inverso de milisegundos por foto multiplicado por mil aproxima FPS solo si el recorrido es serial y se incluye lo que se quiere medir. El log final de validación s registra 0,6 ms preproceso, 5,6 ms de red y 1,8 ms posproceso por imagen en la GPU de la corrida. El n registra 0,4, 4,3 y 2,1 ms respectivamente. Son tiempos del val de Ultralytics, sin la escritura de máscaras ni la medición completa. Para una prueba de capacidad reportar mediana, P95, resolución, batch, CPU/GPU, calentamiento y uso máximo de VRAM con y sin exportación PNG. [R5]

== Por qué estas métricas aportan y qué falta

#gridtable((.77fr,.83fr,.95fr,1.09fr,1.08fr,1.07fr), ([Objetivo], [Error], [Métrica], [Por qué], [Resultado s], [Siguiente prueba]),
  [Encontrar grietas], [Omisión], [Recall y F2], [Sensibilidad a grietas perdidas.], [61,67 % / 0,5911 val · 48,84 % / 0,4393 test.], [Recall por ancho y por probeta.],
  [Controlar revisión], [FP o duplicado], [Precisión y FP/foto], [Carga para quien revisa.], [50,68 % val · 31,34 % test · 9,2 FP/foto test.], [Informar negativos reales y FP/foto con IC.],
  [Delinear grietas], [Máscara corrida o cortada], [AP50–95 máscara], [Exige diferentes grados de solape.], [27,17 % val · 15,50 % test.], [AP estratificado, Dice y F1 de borde con tolerancia en px.],
  [Recuperar grietas finas], [Pérdida de aperturas bajas], [Recall fino], [Relevancia física y sensibilidad al stride.], [Sin referencias de ancho mediano ≤4 px.], [Anotar estratos y auditar rasgos de captura.],
  [Medir apertura], [Ancho sesgado], [MAE, sesgo y cobertura], [Cuantifica error en una sección medida.], [Implementados. Sin resultado manual verificable.], [Referencia repetida y patrón de escala coplanar.],
  [Comparar área], [Solapes, fondo o doble recuento], [Error de fracción por ROI], [Valida el indicador de área visible.], [Unión implementada. Sin ground truth metrológico.], [ROI acordada. Área manual. Analizar solapes entre fotos.],
  [Procesar lotes], [Tiempo, memoria y fallos], [Latencia P95, fotos/s, VRAM], [Dimensiona si la revisión es practicable.], [5,6 ms red en log val. Sin benchmark total.], [Medir proceso normal en GPU y CPU con lotes.],
)
El objetivo práctico combina capacidad de encontrar grietas y exactitud de la medición. F2 orienta una primera selección cuando es costoso omitir grietas. Mantener un piso de precisión en val limita el esfuerzo de revisión en ese conjunto. Para comparar mezclas, interesa además el sesgo dependiente de ancho, textura o probeta. Se puede tener un AP relativamente bueno y medir anchos sistemáticamente altos, o medir bien las grietas visibles más fáciles y excluir las más pequeñas. En ambos casos el patrón de ancho resultante puede inducir conclusiones equivocadas.

Una alternativa complementaria es Dice, $2|G inter M|/(|G|+|M|)$, que en máscaras binarias está ligado a IoU por $2 "IoU"/(1+"IoU")$. Para una grieta estrecha conviene añadir F1 de borde con tolerancia en píxeles y un índice de continuidad como clDice que compara esqueletos. Deben acompañar a las métricas de instancia si la continuidad influye en el ancho o en el recuento. Para comparar estimaciones físicas, elegir tolerancias a priori y añadir errores por ancho, intervalos por probeta y un gráfico de diferencias frente a magnitud. [R6, R7]

= Resultados y estado actual <resultados>

== Aprendizaje durante las corridas completas

#art("13-curvas-entrenamiento.svg", [Curvas por época de ambas corridas. Izquierda, pérdida de máscara en entrenamiento y validación. Derecha, AP de máscara en validación. Los puntos indican las épocas seleccionadas 93 (n) y 92 (s).])
#art("14-curvas-perdidas.svg", [Pérdidas de caja, segmentación, clase y DFL de train y val de ambas corridas. Los valores son los términos ponderados guardados por Ultralytics.])
#gridtable((1fr,.83fr,.96fr,1.41fr), ([Corrida], [Ejecutadas / best], [AP M50–95 de época best], [Otros datos del entrenamiento]),
  [YOLO11n 1024], [123 / 93], [27,83 %], [Caja AP50–95 40,88 % en época 93. VRAM reservada 4584 MiB. El contador de pared llega a 25,123 h y no se usa como benchmark de cómputo efectivo.],
  [YOLO11s 1024], [122 / 92], [27,13 %], [Caja AP50–95 40,58 % en época 92. VRAM reservada 4352 MiB y asignada 2212,7 MiB. Log de 1,320 h de pared.],
)
La pérdida s de segmentación de train bajó de 1,92984 a 1,30525 y la de val de 1,65346 a 1,46612 entre primera y última época. La mejora inicial de AP y su posterior oscilación son coherentes con aprendizaje útil seguido de rendimientos decrecientes en el split. En las últimas épocas s entrenó con pérdida de máscara decreciente, mientras el AP de val quedó bajo el pico. La divergencia es compatible con saturación del criterio de validación. Las augmentaciones, la selección por fitness, la varianza de 22 fotos y las condiciones del split motivan prudencia al atribuirla únicamente a sobreajuste.

El log de revalidación final del s da AP50–95 de caja 40,6 % y de máscara 27,1 %, con precisiones 70,9 % para caja y 60,4 % para máscara en su reporte. Es otra ruta de validación. La evaluación publicada s 27,17 % se toma de `evaluate.py`, no de la última fila de `results.csv`. El modelo tiene una sola clase en la corrida completa. Por tanto el valor agregado de máscara es el valor por clase Crack. Los datos de las pruebas de integración no se promedian con los de una corrida completa. [R4, R5, R7]

== Comparación n/s y reconfiguración del punto operativo

#gridtable((1.17fr,.60fr,.67fr,.71fr,.73fr,.67fr,.88fr), ([Modelo / split], [Corte], [AP50 M], [AP50–95 M], [P / R], [F2], [TP/FP/FN]),
  [n · val, libre], [0,02843], [57,62 %], [27,94 %], [38,19 / 68,75], [0,5927], [165/267/75],
  [s · val, libre], [0,05452], [56,86 %], [27,17 %], [44,88 / 67,50], [0,6132], [162/199/78],
  [s · val, publicado], [0,07922], [56,86 %], [27,17 %], [50,68 / 61,67], [0,5911], [148/144/92],
  [n · test, libre], [0,02843], [31,57 %], [12,89 %], [17,36 / 48,84], [0,3584], [21/100/22],
  [s · test, libre], [0,05452], [40,82 %], [15,50 %], [25,61 / 48,84], [0,4134], [21/61/22],
  [s · test, publicado], [0,07922], [40,82 %], [15,50 %], [31,34 / 48,84], [0,4393], [21/46/22],
)
#src[M = máscara. P y R están en %. Val 22/240 fotos/instancias. Test 5/43. «Libre» indica selección F2 en val sin piso de precisión. Los cortes de test fueron elegidos en val. Fuentes R7, informes metrics.json de ambos modelos y refinement.]

#art("16-validacion-prueba.svg", [AP50–95 de máscara por modelo y split. El orden de los modelos se invierte entre validación y prueba histórica. El test de cinco imágenes aporta evidencia preliminar.])
A igual tamaño 1024, n tiene AP50–95 de val 0,77 puntos porcentuales mayor. s tiene AP50–95 de test 2,61 puntos porcentuales mayor. Con los umbrales libres de cada uno, el test arroja 21 aciertos para ambos y 39 falsas alarmas menos en s. El número de casos y la falta de agrupación histórica impiden una clasificación estable de tamaños. Comparar precisión operativa con criterios distintos de calibración requiere explicitar la diferencia. El ajuste del s a 0,07922 redujo FP en test de 61 a 46 con 21 TP y 22 FN en ambos cortes. En val bajó TP de 162 a 148 y FP de 199 a 144. Su AP permanece fijo porque los pesos, el conjunto y el cálculo de AP no cambian. El piso de 50 % selecciona umbrales en validación y el test observado queda en 31,34 %.

== Resolución de inferencia con los mismos pesos s

#gridtable((.73fr,.84fr,.76fr,.78fr,.71fr,.74fr,.94fr), ([Tamaño], [Confianza], [AP50 M], [AP50–95 M], [P / R (%)], [F2], [TP/FP/FN]),
  [1024], [0,07922], [56,86 %], [27,17 %], [50,68 / 61,67], [0,5911], [148/144/92],
  [1280], [0,08922], [57,65 %], [26,17 %], [51,52 / 63,75], [0,6086], [153/144/87],
  [1536], [0,10722], [53,73 %], [22,94 %], [51,80 / 60,00], [0,5816], [144/134/96],
)
#art("15-barridos-resolucion.svg", [Izquierda, precisión y recall operativos con un corte mínimo de precisión de 0,50 representado por línea discontinua. Puntos de color marcan la selección F2 por tamaño. Derecha, AP50–95 por model.val.])
1280 recuperó cinco grietas adicionales con los mismos FP. A igual número de 148 TP, la revisión del artefacto documenta 126 FP a 1280, frente a 144 a 1024. Se conservó 1024 por mantener el mejor AP50–95 de máscara de los tres tamaños. El experimento cambió la entrada de inferencia de pesos entrenados a 1024. Para evaluar entrenamiento a 1280 se necesita otra comparación. La resolución sola no garantiza mejor contorno por las variaciones en escala relativa, el head y el NMS. [R4, R7]

== Pruebas de integración y mediciones históricas

La prueba versionada CPU en `outputs/smoke_test` usó YOLO11n-seg una época, 8 fotos train, 4 val y 5 test. Su reporte mostró AP50 de caja 0,0006, AP50–95 de caja 0,0002 y AP de máscara 0 a la precisión impresa. Hubo overlays en las cinco fotos con umbral visual 0,01. En los _smokes_ CUDA n, s y n reanudado, AP50–95 de test de máscara fue 0,00264, 0,00582 y 0,00147. Son pruebas reducidas de integración y reanudación y muestran que se generaron resultados con el código y el entorno. Su escala de entrenamiento difiere de la usada en los modelos definitivos.

#art("18-salida-lote-yolo11n.svg", [Salida del lote local archivado con YOLO11n a 1024 y confianza 0,02843 sobre 202610. Los conteos son observaciones predichas. Se generaron a partir de fotos sin referencia agregada de área.])

#gridtable((.72fr,.94fr,.97fr,.97fr,.97fr,1.13fr), ([Mezcla], [Fotos Roboflow], [Obs. Roboflow], [Área Roboflow], [Fotos local n], [Obs. / área local n]),
  [(1)], [41], [18], [0,275 %], [41], [53 / 1,791 %],
  [(2)], [62], [76], [0,631 %], [61], [459 / 1,293 %],
  [(8)], [62], [49], [0,369 %], [59], [242 / 2,724 %],
  [(9)], [39], [65], [0,843 %], [39], [319 / 2,662 %],
)
#src[Tablas area_agrietada_por_mezcla.csv archivadas y lote outputs/inference/vicente_yolo11n_1024. Proporciones históricas por área de fotos. Hay también otro denominador nominal de ensayo. [R8]]
El lote local n encontró 204 archivos, 200 hashes únicos, 1073 detecciones, 82 fotos sin detecciones y cuatro alias duplicados. Las cuatro fotos de atribución incierta según Dogbone se conservan en los resúmenes de mezcla conocida. Los resultados históricos Roboflow tienen 208 filas con medición por máscara, más fotos sin fila de método. Una comparación directa requeriría controlar modelo, umbral, deduplicación, agregación y escala. Las diferencias de porcentaje por mezcla, ni las 1073 observaciones locales frente a 208 históricas, demuestran un cambio físico ni superioridad. Para s se verificó la inferencia de la foto individual y se dispone de evaluaciones en val/test. Los reportes de lote citados corresponden a n, por su propio hash y metadatos.

= Errores, límites y decisiones <errores>

== Errores observados en la validación s

El archivo `diagnosis/errors.csv` registra 144 predicciones FP y 92 referencias omitidas para el escenario publicado s a 1024. De los FP, 79 tienen máximo IoU con alguna referencia en [0,15, 0,50). Otros 12 son duplicados de referencias ya asignadas e IoU ≥ 0,50 · 53 tienen solapamiento bajo, inferior a 0,15. Un solape intermedio señala una predicción espacialmente cerca de la referencia pero insuficiente para el criterio, compatible con desplazamiento, corte, extensión distinta o divergencia de anotación. Un solape bajo puede corresponder a textura, sombra o grieta no etiquetada. La taxonomía cuantifica patrones geométricos y no adjudica causa física. [R7]

#art("17-errores-reales.png", [Recortes de fotos, polígonos y máscaras archivadas del mismo punto operativo. Celeste indica referencia, verde un acierto y rojo un falso positivo. Se muestra una predicción o referencia seleccionada por panel.])
#gridtable((1fr,1.31fr,1.66fr), ([Caso de diagnóstico], [Archivo por prefijo], [Qué se puede sostener]),
  [Solape intermedio], [WIN_20240913_15_08_40], [Predicción 2, confianza 0,7866 e IoU máximo 0,4598. El score alto puede coexistir con solapamiento insuficiente.],
  [Duplicado], [WIN_20240913_15_09_53], [Predicción 5, IoU máximo 0,5833 y confianza 0,2064. Otra predicción ya había consumido esa coincidencia según la taxonomía archivada.],
  [Solape bajo], [WIN_20240913_15_11_45], [Predicción 11, confianza 0,0891 e IoU máximo 0. Revisar imagen y anotación antes de atribuir la causa.],
  [Omisión], [WIN_20240913_15_08_40], [Referencia 1 de la misma foto del primer caso, ancho mediano 15,98 px en máscara de referencia. Es una omisión fuera del estrato fino ≤4 px.],
)
#src[Ejemplos numéricos del CSV de diagnóstico. Cada panel señala el caso de la fila correspondiente. El acierto adicional (IoU ≈ 0,82) corresponde a la instancia 0 de la foto del capítulo 9. [R7]]

== Cómo se propagan errores

- *Captura y anotación.* Iluminación lateral, brillo, baja resolución, desenfoque, oclusión parcial, superficies con fibras y perspectiva pueden alterar contraste y geometría. Aquí se plantean como causas posibles que exigen etiquetado de condiciones o experimentos controlados.
- *Escalas internas.* Redimensionar a 1024 reduce una foto de 1280×720 en un factor 0,8. Ejemplo didáctico: una apertura de 3 px queda representada aproximadamente por 2,4 px tras el escalado. El stride de P3 y la generación de prototipos pueden comprometer el borde delgado. El test histórico carece de soporte para cuantificar este fenómeno en ≤4 px.
- *Instancias y cajas.* Si una instancia se fragmenta tras NMS o se agrupa con otra, pueden subir el recuento y el grosor previsto, o perderse extremos de grietas. Una caja desplazada trunca una máscara que el head podría reconstruir parcialmente.
- *Geometría.* Un FP añade área o una muestra de ancho. Un FN resta una observación. El sesgo por omitir aperturas estrechas puede desplazar el histograma hacia arriba. Una sombra gruesa sobre la máscara puede elevar área y ancho. Unir máscaras evita contar dos veces el mismo píxel dentro de la foto, pero aún suma fotos solapadas y conserva observaciones repetidas en los histogramas.
- *Comparación física.* Si la cámara tiene perspectiva o hay confusión entre avance y escala, multiplicar píxeles por un factor produce una unidad física inconsistente. No se acreditó calibración espacial y repetibilidad en la ruta local. Una prueba de metrología debe tratar errores de escala y de segmentación por separado.

== Juicio técnico de las decisiones

#gridtable((.95fr,1.40fr,1.55fr), ([Decisión], [Aporte comprobado], [Debilidad o comparación pendiente]),
  [YOLO11-seg estándar], [Caja, clase y máscara por instancia con infraestructura mantenida.], [Sin línea base binaria clásica ni instancia de dos etapas bajo el mismo split. La idoneidad para grietas muy finas sigue abierta.],
  [n y s], [Comparación documentada y misma entrada nominal. S mejora AP y FP en test histórico a puntos libres respectivos.], [Test pequeño, calibración distinta en puntos operativos. Coste medido en val no es latencia completa.],
  [Backbone / neck / head], [Fusión multiescala y reconstrucción de máscara con geometría inspeccionable.], [No se midió contribución individual. C2PSA, P3 y recorte por caja son hipótesis de ablation.],
  [Dataset y augmentations], [Pareado, hashes, fondo confirmado y reserva separada por nombres de Dogbones 2026.], [Probetas 2024 ambiguas, negativos pendientes, poco soporte para geometría fina y sesgo por protocolo.],
  [Entrenamiento y reproducibilidad], [Versiones principales, procedencia, batch efectivo, pesos, historial y reanudación verificados.], [Algunos paquetes no están fijados, los artefactos pesados son mayormente locales, los valores auto dependen de versión y dataset.],
  [Umbral y posproceso], [Regla congelada con SHA. Exportación de máscaras nativas y unión por foto.], [Piso de precisión no se sostiene en test · NMS por caja y cortes de confianza pueden sesgar métricas derivadas.],
  [Medición y escala], [Geometría transparente en px y comparación manual implementada.], [Faltan protocolos de escala, cobertura y medidas de error. Área fotografiada no equivale automáticamente a ROI ni área física cubierta.],
  [Organización y escalabilidad], [Scripts por etapa, reportes auditables, artefactos versionados del s.], [Scripts y salidas de dos campañas comparten raíz. La ruta de organizador se infiere del CSV. Coste de PNG, rasterización y postproceso debe medirse a escala.],
)



= Propuestas de mejora priorizadas <mejoras>

== Corto plazo

*P1 · Completar una prueba independiente.* El principal límite es que el resultado más independiente disponible tiene cinco fotos históricas y no certifica separación por probeta 2024. Completar por hash las 98 fotos únicas reservadas, registrar negativos confirmados, auditar duplicados y confirmar atribuciones. El equipo de laboratorio debe definir grieta, tramo, unión y borde ambiguo y anotar una fracción por duplicado. Incorporar a `derive_data.py` los TXT y hashes de fondo, añadir la versión de protocolo al manifiesto y evaluar con `evaluate.py --threshold` sin recalibrar. Resultado esperado: estimación externa con rango de incertidumbre y sin fuga conocida. Recursos: anotadores, revisión de desacuerdos y conjunto reservado. Riesgo: solo cinco Dogbones de dos mezclas. Dificultad media, prioridad máxima. Validar AP50–95, recall de instancia y FP/foto por probeta, con intervalos por grupos y análisis descriptivo de cada espécimen.

*P2 · Validar ancho con referencias independientes.* Prepare secciones medidas por un operador o microscopía calibrada, con repetición de operador, coordenadas y dirección sobre la foto. Use el CSV de `organizar_resultados_local.compare_manual`. Emplee además las máscaras de referencia para comparar el estimador por distancia y el perfil transversal. Mantenga la referencia de ancho y la geometría de segmentación vinculadas por ID. Recursos: tiempo de laboratorio y patrón coplanar. Riesgos: secciones ambiguas y selección de fotos fáciles. Dificultad media, prioridad máxima. Resultado esperado: MAE, sesgo e incertidumbre por rango, más una cobertura que permita juzgar representatividad. Probar secciones en fotos con y sin detección y estimar error de conversión física aparte.

*P3 · Auditar negativos, casos finos y particiones.* Rotular los fondos vacíos verificables, grietas de ancho bajo, bordes con sombra, desenfoque y oclusión. Agregar inventario por campaña, Dogbone y sesión, con versiones de cámara y ROI. Si no se recupera el Dogbone de 2024, conservar su histórico como benchmark preliminar y armar un split por grupos con capturas nuevas. Modificar el manifiesto de `derive_data.py` y los estratos de `evaluate.py`. Resultado esperado: mejor diagnóstico del dominio y separación verificable. Recursos: anotación más revisión asistida con búsquedas por nombre, hash y similitud visual. Riesgo: reusar fotos auditadas para ajustar y luego evaluar. Dificultad media, prioridad alta. Controlar cobertura por ancho, acuerdo entre anotadores y desempeño en fondos negativos.

*P4 · Protocolizar umbral y exportar un informe de referencia.* Conservar un punto para detección sensible y, si el uso lo exige, otro para revisión rápida, documentando coste de omitir vs. revisar. Añadir versiones de Ultralytics/PyTorch, `iou` operativo explícito, hashes, latencia y criterio de exclusión de errores a reportes de `evaluate.py` e `infer.py`. Empaquetar métricas, args y manifiesto reducidos junto a cada peso con rutas portátiles. Recursos: revisión de código y pruebas de regresión de integridad. Riesgo: elegir cortes sobre una validación muy pequeña. Dificultad baja–media, prioridad alta. Comparar errores a igual recall o igual FP/foto, revisar el punto de igualdad y comprobar que a validación fija se obtienen los mismos resultados dentro de tolerancias declaradas.

== Mediano plazo

*P5 · Comparar resolución, recortes y calibración de captura.* Explorar 1024 vs. 1280 con mismo peso y entrenamientos a resoluciones respectivas, además de teselas solapadas o recorte de ROI. Un recorte enfoca resolución en material y reduce fondo. Hay que fusionar máscaras en coordenadas de foto, evitar recuentos dobles y definir fotos una vez por grupo. Ajustar `infer.py`, `mask_io.py` y `evaluate.py` para registrar coordenadas. Fijar escala con patrón coplanar e iluminación estable. Recursos: GPU, blancas de escala y registro de cámara. Riesgo: bordes de tesela cortan grietas y aumenta coste. Dificultad media, prioridad media-alta. Evaluar recall fino, AP50–95, error de ancho, tiempo por foto y FP de borde en un set fijo.

*P6 · Refinar posprocesamiento y medición.* Comparar supresión por máscara, fusión de fragmentos y refinamiento de borde en ROI. Introducir una máscara de probeta para el denominador de área. Comparar diámetro por esqueleto con ancho transversal y cuantiles robustos. Incorporar opciones experimentales en `mask_io.py`, `crack_measurement.py` y `organizar_resultados_local.py`, guardando método y origen de cada medida. Recursos: conjunto de pares cercanos y anotación geométrica. Riesgo: fusionar grietas que sí eran distintas o ajustar a una textura. Dificultad media, prioridad media. Probar errores de fragmentación/reunión, AP de máscara, sesgo y MAE con cobertura constante, además del efecto en tasa de revisión.

*P7 · Ajustar entrenamiento con un comparador reproducible.* Establecer una base visual clásica, por ejemplo realce multiescala y umbral más componentes conectados, y una base entrenada estándar n/s bajo el mismo protocolo. Evaluar augmentación del export y de entrenamiento, proporción de fondos, pesos de pérdida y transfer learning con backbone inicialmente congelado frente a libre. Mantener el control de familia de foto y comparar presupuesto de entrenamiento. Cambios en `train.py`, manifiesto y plantilla de args. Recursos: GPU y tiempo para semillas repetidas. Riesgo: un barrido grande aumenta la selección sobre val. Dificultad media, prioridad media. Usar mAP50–95, recall por ancho, FP/foto, latencia y errores geométricos. Fijar reglas de promoción antes de medir test independiente.

== Largo plazo

*P8 · Ablaciones del encoder, neck y decoder funcional.* Solo cuando los estratos de error lo justifiquen, añadir ruta P2/4 para rasgos finos, modificar Proto o probar una fusión lateral sin un módulo concreto. Para C2PSA y SPPF usar reemplazos con forma equivalente y registrar coste respecto al baseline. Mantener el cálculo de medición, splits y política de tuning. Recursos: YAML de variante, presupuesto GPU y varias semillas. Riesgos: parámetros y cómputo confunden el efecto. Cambiar el head puede invalidar transferencias previas. Dificultad alta, prioridad media-baja. Éxito si la ganancia en estratos de ancho o contorno persiste en probetas independientes y cabe en el presupuesto de latencia y memoria.

*P9 · Escalar la inferencia y vincular observaciones de una grieta física.* Medir primero el pipeline por etapa. Probar batch, formatos de exportación o cuantización únicamente con un escenario de latencia y tolerancia de error definidos. Para deduplicar observaciones físicas, estimar correspondencias entre fotos con escala y posición verificadas y conservar incertidumbre de identidad. Cambios en las entradas de `infer.py`, registro de sesiones y agregador. Recursos: fotos solapadas con correspondencias manuales, perfilador y espacio para salidas. Riesgo: el registro puede juntar grietas vecinas o perder una misma grieta de un cuadro a otro. Dificultad alta, prioridad posterior. Medir P95, fotos/s, memoria, error de conteo único y estabilidad de métricas en el modelo exportado.

#gridtable((1.24fr,.65fr,.65fr,.60fr,.78fr,.88fr), ([Acción], [Impacto], [Esfuerzo], [Riesgo], [Viabilidad], [Prioridad]),
  [P1 Test por Dogbone], [Alto], [Medio], [Medio], [Alta], [1 · inmediata],
  [P2 Referencia de ancho], [Alto], [Medio], [Medio], [Media], [2 · inmediata],
  [P3 Fondos y finas], [Alto], [Medio], [Medio], [Alta], [3 · corta],
  [P4 Umbral y trazabilidad], [Alto], [Bajo], [Bajo], [Alta], [4 · corta],
  [P5 Resolución/captura], [Medio/alto], [Medio], [Medio], [Alta], [5 · media],
  [P6 Posprocesamiento], [Medio], [Medio], [Medio], [Alta], [6 · media],
  [P7 Entrenamiento], [Medio], [Medio], [Medio], [Media], [7 · media],
  [P8 Arquitectura], [Incierto], [Alto], [Alto], [Media], [8 · larga],
  [P9 Producción y registro], [Medio], [Alto], [Alto], [Media], [9 · larga],
)
La siguiente secuencia concreta es cerrar el protocolo de anotación, etiquetar la reserva sin usarla para seleccionar umbral, medir secciones con referencias reproducibles y publicar un informe base con hashes y cobertura. Este orden permite decidir si el primer cuello de botella es el dominio de fotos, la delineación del modelo o la medición que sucede después.

= Experimentos y validación científica <experimentos>

== Diseño común

Usar unidad primaria *Dogbone* o campaña cuando el número de probetas lo permita. La unidad de emparejamiento para AP sigue siendo instancia por foto. Una partición bloqueada por Dogbone evita que referencias de la misma pieza se repartan entre entrenamiento y evaluación aunque cambie el archivo. Hacer tuning en validación o validación cruzada agrupada, congelar pesos y umbrales, y evaluar el conjunto independiente al final. Mantener versión de datos, semilla, preprocesamiento, formación del conjunto y presupuesto. Para comparaciones de rendimiento, usar los mismos pesos/escenario y correr en condiciones de GPU reproducibles.

Estimar incertidumbre con remuestreo pareado por Dogbone, conservar todas sus fotos, e informar valores por probeta. Con cinco probetas conviene reportar resultados individuales y evitar generalizaciones fuertes aun cuando un intervalo parezca estrecho. Guardar *antes* del estudio el umbral de cambio relevante en recall, ancho y latencia. Analizar varias semillas para arquitecturas entrenadas y declarar cuál variante se ajustó sobre qué validación. Los siguientes proyectos de experimento son propuestas.

#gridtable((.84fr,1.33fr,1.26fr,1.34fr), ([Prueba], [Hipótesis y variable], [Control y configuración], [Métricas e interpretación]),
  [Base y tamaño], [n, s y referencia clásica. Comparar un m si cabe en GPU.], [Mismos casos, aumento y coste registrado. Calibrar la regla operativa en la misma val.], [AP50–95, P/R a igual restricción, recall fino y latencia. Estima cuál resuelve mejor ese dominio y presupuesto.],
  [Resolución], [Aumentar resolución o tiles preserva apertura fina.], [Primero mismo s a 1024/1280/1536 y mosaico. Después reentrenar con presupuesto equiparado.], [Recall fino, IoU por ancho, MAE y P95. Distingue efecto de inferencia de efecto de entrenar.],
  [Encoder SPPF/PSA], [El contexto reduce confusiones por textura.], [Quitar un bloque por vez, conservar salidas y nivel de cómputo comparables. Misma lista y semillas.], [FP sobre fondos difíciles, AP por estrato y GFLOPs. El efecto es condicional a la variante medida.],
  [Neck P2 / laterales], [Una escala más fina o una lateral preserva bordes.], [Cambiar ruta individual. Mantener head comparable, o documentar la interacción inevitable.], [Recall ≤4 px, Dice y latencia. Una mejora a costa de memoria puede ser admisible según objetivo.],
  [Proto y recorte], [Más resolución, bases o caja relajada mejoran delineado.], [Usar pesos y backbone fijos para probar reescalado/caja. Reentrenar al cambiar número de bases.], [Precisión de borde, AP75/95, MAE y área. Con cajas oracle se estima cuánto se pierde por recorte.],
  [Augmentación y optimizador], [Aumentos orientados al laboratorio y pesos de máscara podrían mejorar la generalización.], [Cambiar una familia por vez. Mismo split y épocas. Registrar LR efectivo y semillas.], [Curvas, AP y precisión por iluminación. La mejora debe mantenerse con fotos nuevas.],
  [Confianza y supresión], [Ajustar NMS por caja/máscara reduce duplicados sin perder vecinas.], [Mismo checkpoint y formas. Barrer confianza y NMS en val y congelar antes del test.], [FP por motivo, F2, recall bajo restricción y ancho. Separar límite de confianza de IoU de evaluación.],
  [Robustez], [Desenfoque, contraste y perspectiva podrían explicar parte de la caída.], [Fotos pareadas con degradación controlada más campañas independientes. Factor por vez.], [Curvas de degradación, AP y MAE por nivel. Las perturbaciones aisladas no representan todos los cambios de dominio.],
  [Medición], [El perfil transversal mejora sesgo en bifurcaciones.], [Medir mismos puntos con máscaras anotadas y predichas. Dos operadores y escala coplanar.], [MAE, sesgo, RMSE y cobertura por rango. Separa error geométrico del segmentador y repetibilidad.],
  [Eficiencia], [Optimizar exportación o batch sube rendimiento sin afectar medidas.], [GPU/CPU fijas, calentamiento y mismo lote, registrar perfil y variaciones de software.], [Mediana/P95, FPS, VRAM, diferencias de máscara y ancho. Comparar ruta completa y tiempo de red.],
)
Una validación fuerte requiere negativos reales y positivos de varios grosores, además de referencias manuales sobre secciones comparables. Si un método mejora AP pero reduce cobertura de grietas delgadas o eleva el sesgo de ancho, la decisión debe seguir el propósito del ensayo y el presupuesto de revisión. Considerar el resultado como un paquete de métricas, no un podio de AP.

= Mapa del código e historial <codigo>

#block(width:100%, fill:paper, inset:9pt)[
```text
Summer_CT-ECC/
  Crack Pattern/
    crack.py, INSTRUCCIONES_CRACK.md             Roboflow histórico
    crack_measurement.py                        ancho y área compartidos
    organizar_resultados_crack.py               organizador y despacho
    organizar_resultados_local.py               informes locales y validación manual
    202610/                                     fotos e informes de campaña
    202630/
      dataset/, Dataset_YOLOv11_test01.zip       export de Roboflow
      prepare_data.py, derive_data.py             validación y copia anotada
      train.py, evaluate.py, infer.py             entradas principales locales
      mask_io.py, local_paths.py                   lectura, máscaras e identidad
      derived/, runs/, outputs/                    inventarios, corridas e informes
      artifacts/yolo11s-ecc/                       peso y umbral publicados
    (1)/, (2)/, (8)/, (9)/, resultados_crack_global/ copias de trabajo locales
  Modelos_Fusion/                                modelos de ensayo 3D
  Papers/, Papers mios/                          bibliografía de materiales
```
]
#gridtable((1.18fr,2.05fr), ([Punto de entrada o código], [Responsabilidad, datos y dependencias]),
  [prepare_data.py:113–220, 239–318], [Empareja fotos/TXT, extrae ZIP, valida geometría e imágenes y conserva splits o divide dataset plano. PIL/YAML en preparación.],
  [derive_data.py:19–162, 164–197], [Construye una copia portátil y documenta procedencia, clases y holdout. Usa prepare_data y local_paths.],
  [train.py:23–75, 86–187], [Verifica CUDA, identidad de dataset y tarea del checkpoint. Dirige el entrenamiento o la reanudación con Ultralytics y PyTorch.],
  [evaluate.py:18–103, 110–226], [Obtiene AP de Ultralytics, calcula F2 operativo con OpenCV y NumPy, valida firma del umbral en test y exporta evidencias.],
  [infer.py:26–132, 135–162], [Aplica el modelo a archivo o carpeta. Hash, posición, lotes, lectura, binarios, CSV y metadatos.],
  [mask_io.py:15–50. Crack_measurement.py:7–25], [Conecta el predictor con OpenCV. NumPy y scikit-image calculan geometría.],
  [organizar_resultados_local.py:18–107, 110–199], [Reconstruye resúmenes, une máscaras, grafica distribuciones y permite medir contra referencia manual. Pandas y Matplotlib.],
  [crack.py:161–210, 301–450. Organizar_resultados_crack.py:1170–1370], [Cliente remoto, interpretación de respuesta y medición histórica. Rama de agregación calibrada y despacho local. Requests, OpenCV, pandas, Matplotlib y openpyxl.],
  [local_paths.py:9–32], [Resuelve y restringe salidas del pipeline local a 202630. Protege 202610 y calcula hashes.],
)
#src[Referencias de línea de la revisión 3bfab09. [R1–R8]]
El historial útil comienza con `919db69`, que dejó el dataset preparado y el smoke CPU. Luego `8cc6a3a` añadió la copia portátil · `daba0ba` fijó entrenamiento/reanudación con CUDA · `5d095ae` incorporó evaluación por partición e inferencia local. Y `3bfab09` añadió calibración con piso de precisión y publicó el peso s. Las carpetas `runs/`, `derived/` y la mayor parte de `outputs/` se ignoran en Git y sí estaban presentes localmente. Los checkpoints iniciales COCO y varios smokes son auxiliares. Los pesos publicados s y smoke CPU son los dos .pt versionados en la rama. La guía PDF previa y el prompt tutor son material de aprendizaje local. El código y los artefactos de corrida dirimen discrepancias. No se encontraron notebooks en la rama auditada. [R1]

Las adaptaciones del proyecto coordinan datos, instrumentos de evaluación y reportes. La arquitectura de red, las pérdidas, el optimizador y el predictor principal provienen de Ultralytics y PyTorch. En la raíz, el README histórico asocia 5 mm al ancho de la foto para reportes de Roboflow y menciona Python 3.14. El README local usa Python 3.12 y conserva píxeles como unidad de medida. Ambos se refieren a entradas operativas diferentes. El ZIP declara 675 fotos, el checkout contiene 671 y la copia utilizable del protocolo tiene 645. Las métricas históricas de Universe pertenecen a fichas externas y no identifican la evaluación del checkpoint local.



= Guía para preparar la presentación <presentacion>

== Secuencia sugerida

Cada fila describe una posible diapositiva para que la construyas. Usa la primera parte para explicar el problema y la segunda para defender lo medido. Conserva el diagrama técnico como respaldo y presenta el conceptual en el recorrido principal.

#gridtable((.97fr,1.14fr,1.29fr,1.13fr), ([Título y objetivo], [Indispensable en pantalla], [Explicación oral y respaldo], [Transición sugerida]),
  [1. Qué necesita el laboratorio. Enmarcar el problema.], [Foto real sin marcas, probeta ECC y pregunta sobre su patrón de grietas. Imagen 06, panel izquierdo.], [Qué se pierde con revisión manual fatigada. En respaldo, alcance superficial y relación experimental con permeabilidad.], [«Para analizar una foto necesitamos delimitar cada grieta».],
  [2. Imagen, caja y máscara. Mostrar la tarea.], [Ejemplo de detección y de segmentación por instancia. Imagen 09 o 06.], [Qué se gana al medir píxeles de una máscara. En respaldo, diferencia entre semántica, pose y tracking.], [«Veamos cómo la red produce esa máscara».],
  [3. Una pasada de YOLO. Dar el recorrido conceptual.], [Imagen 01 y versión YOLO11s-seg, 1 clase.], [La red combina escalas y genera propuestas. En respaldo, tamaño, pesos y salida de 37 valores por posición.], [«La red primero codifica rasgos y después compone salidas».],
  [4. Encoder y decodificación. Aclarar los términos.], [Imagen 02, backbone, neck, Segment y máscaras.], [Un mapa interno es una representación intermedia. Deja la tabla de 24 módulos y atención como respaldo.], [«¿De dónde vienen los ejemplos que ajustaron esos pesos?».],
  [5. Datos y entrenamiento. Explicar procedencia.], [Imagen 12 y splits 618/22/5, 98 independientes pendientes.], [Un polígono por instancia y transferencia desde COCO. En respaldo, augmentations, AdamW y early stopping.], [«Con pesos congelados, el sistema ya puede procesar fotos».],
  [6. Del píxel al ancho. Describir el aporte propio.], [Imágenes 03 y 08. Máscara, esqueleto, ancho en px y área en px².], [Cómo la transformada mide dos veces la distancia al fondo. En respaldo, unión, escala física y caso con 69 290 px².], [«Ahora hay que verificar si la máscara corresponde a una grieta».],
  [7. Cómo evaluamos. Enseñar el criterio.], [Visual IoU y TP/FP/FN, imágenes 10 y 11.], [Precisión y recall en términos de falsas alarmas y omisiones. En respaldo, F2, AP50–95 y calibración del corte.], [«Con esa definición contamos aciertos y omisiones».],
  [8. Resultados. Interpretar el valor más importante.], [Tabla compacta val/test de s con N fotos, TP/FP/FN y AP50–95. Imagen 16 si comparas tamaños.], [Usar 21 de 43 en test y 46 falsas alarmas. En respaldo, umbral, comparación 1024/1280/1536 e intervalos pendientes.], [«Los conteos ayudan a elegir qué errores revisar primero».],
  [9. Cuándo falla. Mostrar evidencia real.], [Imagen 17 y uno o dos errores visibles · 79 FP con solape parcial.], [El contorno y el ancho pueden fallar aunque el centro esté cerca. En respaldo, 12 duplicados y 53 de bajo solape.], [«Eso define los próximos experimentos».],
  [10. Siguiente validación. Cerrar con prioridades.], [Anotación de los cinco Dogbones reservados y referencia de ancho.], [Qué se probará y con qué métricas. En respaldo, tabla de mejoras, coste y diseño por probeta.], [«El sistema ya segmenta y mide en píxeles. Lo siguiente es cuantificar cuánto podemos confiar en esas medidas».],
)
*Indispensable:* problema, instancia vs. medida, diagrama conceptual, encoder/decoder funcional, IoU, precisión/recall, resultados y límites. *Complementario:* curvas y barrido, comparación con n, paso a paso de esqueleto y área. *Respaldo técnico:* grafo de 24 bloques, detalles de Proto y DFL, hiperparámetros, extracción de hashes y protocolo independiente. Para intercalar un diagrama técnico sin perder a la audiencia, señala primero las tres rutas de escala y resalta solamente P3→Proto y P3/P4/P5→Segment.

== Errores frecuentes al exponer

- Evita interpretar 27,17 % AP50–95 como 27 % de grietas encontradas. El recall operativo medido en val es 61,67 %.
- Evita atribuir al encoder o al módulo C2PSA un valor medido para el modelo completo. Lleva la propuesta de ablación como respaldo.
- Menciona junto a cada cifra el split, su número de fotos, modelo y criterio. Un gráfico sin esos datos facilita comparaciones incorrectas.
- Distingue ancho aparente en px, paso longitudinal en mm y escala espacial en µm/px. Si muestras histogramas históricos, señala qué escala se asumió y qué ruta los produjo.
- Evita presentar la prueba histórica como certificación de generalización o lenguaje de diagnóstico estructural. El dominio y el tamaño de prueba son limitados.
- Presenta un error visible además de un caso convincente. Si un resultado queda pendiente, especifica el experimento faltante.

= Preguntas para la defensa oral <defensa>

#qa([¿Cuál es el problema que quieren resolver?],
[Queremos describir las grietas visibles de probetas con fotos y mediciones que el laboratorio pueda revisar.],
[La tarea informática de la red es segmentación de instancias. El sistema posterior calcula ancho aparente y área, y agrega observaciones por foto y grupo. Evidencia: infer.py, crack_measurement.py y organizador local.])
#qa([¿Por qué interesan las grietas finas en ECC?],
[El patrón de grietas es parte del comportamiento del material y puede relacionarse con resultados de laboratorio como la permeabilidad.],
[La bibliografía estudia esa relación bajo ensayos definidos. Este proyecto caracteriza superficie visible en 2D. La estimación de permeabilidad requeriría variables y protocolos adicionales. [E1, R6]])
#qa([¿Qué diferencia hay entre una IA y un programa convencional aquí?],
[La red aprende qué configuraciones visuales suelen ser grietas. Las mediciones siguen reglas geométricas.],
[Se ajustan filtros y ramas por pérdida supervisada. Después, la transformada de distancia y el recuento de píxeles son deterministas dada una máscara. [R5, R6]])
#qa([¿Por qué YOLO y por qué la variante s?],
[YOLO entrega una máscara por grieta y nos permite medirla. La variante s publicada tuvo menos falsas alarmas que n en el test histórico con los cortes originales.],
[Se eligió s a 1024 y se registró su umbral. n obtiene 27,94 % AP50–95 en val frente a 27,17 % de s. En test s obtiene 15,50 % frente a 12,89 %. El motivo inicial de elección de arquitectura no quedó registrado. [R4, R7]])
#qa([¿YOLO hace todo en una sola operación?],
[Una pasada principal calcula propuestas. Después necesitamos filtrar y reconstruir las máscaras.],
[Las tres escalas salen en la misma evaluación de red, con una rama Proto. NMS, escalado y binarización son operaciones posteriores. [E2, E3, R6]])
#qa([¿Qué es el encoder en este modelo?],
[El backbone transforma la foto en mapas de rasgos a distintas escalas. Es el extractor con función de encoder.],
[Los bloques 0 a 10 reducen resolución · P3, P4 y P5 salen hacia el neck. Hay C3k2, SPPF y C2PSA. La topología no declara un módulo Encoder separado. [R4, E3]])
#qa([¿Cuál es el decoder?],
[El head y la reconstrucción traducen rasgos en cajas y máscaras. Esa es la función de decodificación.],
[DFL traduce distribuciones de lados a cajas. Segment predice coeficientes y prototipos. El predictor los combina, escala y recorta. La ruta carece de un decoder formal tipo Transformer o U-Net. [E3]])
#qa([¿Qué hace el neck y por qué tiene tres escalas?],
[Combina detalle espacial con contexto de diferentes profundidades.],
[Upsample, concatenaciones laterales y dos reducciones generan P3, P4 y P5 para el head. Strides 8, 16 y 32. La longitud y apertura de una grieta pueden requerir escalas distintas. [R4, E3]])
#qa([¿Para qué está la atención?],
[C2PSA permite que regiones profundas del mapa intercambien contexto espacial.],
[Aplica atención parcial dentro de P5 a 32×32 para entrada cuadrada de 1024. No se ha medido su efecto de forma independiente. Proponemos sustituir C2PSA con forma y presupuesto comparables. [E3, R4]])
#qa([¿Cómo aprende el modelo y cómo sabe que se equivocó?],
[Compara sus predicciones con polígonos anotados y ajusta pesos usando el error.],
[TaskAligned asigna positivos. CIoU, BCE de clase, DFL y BCE de máscara producen gradientes. El optimizador efectivo fue AdamW con LR base elegido de 0,002. [R5, E3]])
#qa([¿Usaron datos o pesos externos?],
[Empezamos con pesos oficiales y los ajustamos con el export local de fotos ECC.],
[Se transfirieron 555/561 elementos de estado. La copia derivada usa una clase y conserva los splits. El README atribuye el export v4 BernardoV1 a Roboflow Universe, CC BY 4.0. [R3, R5]])
#qa([¿Qué hace falta para afirmar que no memoriza?],
[Necesitamos evaluar probetas ajenas al entrenamiento, con el umbral fijado antes de verlas.],
[Los hashes y nombres reducen fugas evidentes. Faltan identidades de probeta de 2024 y 98 fotos de la reserva están por anotar. La brecha de splits tampoco identifica por sí sola la causa. [R3, R7]])
#qa([¿Qué diferencia hay entre precisión y recall?],
[Precisión dice cuántas marcas fueron correctas. Recall dice cuántas grietas anotadas logramos encontrar.],
[Para s en val, 148/292 y 148/240 dan 50,68 % y 61,67 % con IoU de máscara ≥0,50. Los denominadores miden problemas distintos. [R4]])
#qa([¿Qué mide IoU?],
[Cuánto se solapan dos regiones respecto de todo el espacio que cubren juntas.],
[Aquí el IoU de máscara decide el acierto operativo y el IoU de caja gobierna NMS. Una máscara desplazada de 6 de 10 celdas de unión tiene IoU 0,60. [R6, R7]])
#qa([¿Qué indica el mAP?],
[Resume la calidad de las predicciones al variar el score y la exigencia de solape.],
[AP50–95 promedia diez IoU. Con una sola clase, el promedio entre clases equivale al AP de Crack. El valor del s es 27,17 % en val y 15,50 % en test histórico. [R7, E8]])
#qa([¿Un AP alto prueba que el ancho es correcto?],
[Para comprobar ancho necesitamos comparar el mismo punto con una medida de referencia.],
[Un IoU suficiente puede tolerar bordes desplazados y el algoritmo de esqueleto añade su propia convención. MAE, sesgo y cobertura se evalúan con secciones emparejadas. [R6]])
#qa([¿Por qué F2 y un piso de precisión?],
[Queremos recuperar grietas y limitar cuántas falsas alarmas debe revisar una persona.],
[F2 pondera más el recall y el piso de 0,50 solo admite puntos elegibles en validación. En test histórico la precisión observada fue 31,34 %. [R4, R7]])
#qa([¿Por qué la confianza es tan baja?],
[Es el corte que funcionó con el criterio de validación para ese peso y tamaño.],
[El valor 0,07922 proviene del barrido. No es una probabilidad calibrada. Para cambiarlo conviene fijar un coste de FP/FN y verificar generalización. [R4, R7]])
#qa([¿Por qué conservaron 1024 si 1280 obtuvo mejor F2?],
[Conservaron el tamaño con mayor AP50–95 de máscara. A 1280 se recuperaron más aciertos en ese punto.],
[1024 da AP50–95 27,17 % y F2 0,5911. 1280 da 26,17 % y 0,6086. Son perfiles distintos de la misma red sobre 22 fotos. [R4]])
#qa([¿Qué ocurre con sombras y grietas muy finas?],
[Sombras y texturas pueden confundir la red. Aún nos falta medir el desempeño de las grietas de menor ancho en test.],
[El diagnóstico separa FP por solape, no por causa de captura. En val y test hubo cero referencias con mediana ≤4 px en la rasterización registrada. [R7]])
#qa([¿Qué significa 69 290 px² en la foto del ejemplo?],
[Es el número de píxeles que cubre al menos una de las máscaras predichas en esa foto.],
[Suma lógica OR de 30 máscaras, aproximadamente 7,52 % sobre 921 600 píxeles. Sumar las áreas individuales contó solapes y subió a 149 104 px² en la inspección. [R6]])
#qa([¿Se pueden convertir los px a micrómetros?],
[Sí, cuando tenemos una escala espacial medida para esa captura.],
[Un factor µm/px convierte ancho y su cuadrado convierte áreas bajo escala isotrópica. El flujo local conserva px. Los 3,90625 µm/px históricos provienen de 5 mm asumidos para el ancho completo de 1280 px. [R2, R6, R8]])
#qa([¿Cuántas grietas físicas se detectaron en las cuatro mezclas?],
[Los reportes cuentan observaciones por foto. Una grieta puede aparecer en dos imágenes.],
[El lote n generó 1073 detecciones sobre 200 fotos únicas. Deduplicar por hash evita copias exactas de archivos, y el registro de continuidad física entre fotos está pendiente. [R8]])
#qa([¿Qué parte del sistema programaron ustedes?],
[Los scripts de datos, evaluación, inferencia, medición y reportes conectan la red con el ensayo.],
[Ultralytics implementa YOLO11 y el predictor. El proyecto controla particiones, F2 por máscara, identidad de umbral y geometría. [R3–R8]])
#qa([¿Cómo demostrarían que cambiar el encoder mejora la solución?],
[Modificaríamos un bloque, repetiríamos la evaluación en las mismas probetas y mediríamos si mejora sin aumentar demasiado coste.],
[Un reemplazo de forma comparable controla el resto de la red. Varias semillas y test bloqueado, con recall fino, AP50–95, latencia y error de ancho, hacen falsable la hipótesis.])
#qa([¿Puede usarse en condiciones reales?],
[Puede ayudar a revisar fotos de laboratorio como prototipo. La exactitud metrológica y el desempeño externo siguen en evaluación.],
[Se completó un flujo local con artefactos e inferencia real. La prueba de cinco fotos dio 21 TP, 46 FP y 22 FN. Pendientes 98 fotos independientes y comparaciones manuales. [R4, R6, R7]])
#qa([¿Qué harían primero si tuvieran más tiempo?],
[Anotaríamos la prueba independiente y mediríamos el ancho real en secciones seleccionadas antes de cambiar la arquitectura.],
[Eso separa rendimiento en nuevas probetas de error geométrico. Permite decidir entre invertir en datos, umbrales, resolución, head o calibración. [R3, R6]])

= Conclusiones <conclusiones>

El problema del proyecto es convertir fotografías de grietas ECC en observaciones útiles para un análisis experimental reproducible. El flujo local prepara un dataset anotado de una clase, entrena YOLO11 y reconstruye una máscara por instancia. El backbone extrae representaciones, el neck intercambia información entre P3–P5 y Segment genera cajas, scores, coeficientes y prototipos. La inferencia local mide el ancho aparente y la unión de áreas mediante geometría trazable. Este trabajo conectó el checkpoint y su umbral con el código real, las corridas y una foto reproducida de extremo a extremo.

La evidencia actual permite afirmar que s a 1024 es un checkpoint funcional para el dominio histórico analizado. En validación recuperó 148 de 240 referencias con 144 falsas alarmas. En la prueba histórica recuperó 21 de 43 con 46 falsas alarmas. Elevar el umbral en validación redujo 15 falsos positivos en test con igual número de aciertos. A 1280 se recuperaron más instancias en validación al piso de precisión, pero bajó el AP50–95. Los indicadores describen las fotos y protocolos medidos. La magnitud de error en grietas muy finas, la exactitud del ancho físico y la generalización a nuevas probetas requieren validación directa.

La prioridad es completar la reserva independiente, crear referencias de medición con escala trazable y medir la propagación de errores sobre ancho, área y recuento. Después, la comparación controlada de resolución, de umbrales y de variantes del extractor, fusión y salida permitirá elegir mejoras según el objetivo de laboratorio. El proyecto está en una etapa de prototipo experimental con inferencia y evaluación reproducibles y una validación metrológica pendiente.

= Glosario <glosario>

#gridtable((1.04fr,2.66fr), ([Término], [Significado en el proyecto]),
  [Ablación], [Experimento que modifica o suprime una parte para medir su contribución bajo controles.],
  [AdamW], [Optimizador adaptativo con decaimiento desacoplado de pesos.],
  [AMP], [Automatic mixed precision. Usa precisiones numéricas distintas para operaciones de entrenamiento.],
  [AP, mAP], [Average Precision. Área/interpolación de la curva P–R. Mean AP promedia las clases y, si se especifica, criterios IoU.],
  [Backbone], [Red que transforma la imagen de entrada en diferentes mapas útiles para la predicción.],
  [Batch / época], [Lote de entradas procesadas juntas / recorrido del conjunto de entrenamiento.],
  [BCE / CIoU], [Entropía cruzada binaria / Complete IoU, función que agrega centros y aspecto para comparar cajas.],
  [Bounding box], [Caja que localiza y circunscribe una propuesta o instancia.],
  [Checkpoint], [Archivo de pesos y metadatos. last.pt reanudable puede incluir estado del optimizador.],
  [COCO], [Dataset de visión general y referencia de protocolos de evaluación. Los pesos oficiales parten de ese dominio.],
  [Confianza], [Score usado para ordenar y filtrar predicciones. Depende de modelo y configuración.],
  [C3k2 / C2PSA], [Bloque convolucional con rutas parciales y agregación / bloque con atención espacial parcial.],
  [DFL], [Distribution Focal Loss. Supervisa distribuciones discretas de distancias. La integral DFL reconstruye distancias continuas.],
  [Dogbone], [Probeta con extremos ensanchados y zona central de ensayo más estrecha. Unidad para separar campañas.],
  [ECC], [Engineered Cementitious Composites. Material cementicio diseñado para alta capacidad de deformación con múltiples fisuras finas.],
  [Encoder / decoder], [Transformación a representación interna / transformación de esa representación a una salida interpretable. Aquí se usan equivalentes funcionales.],
  [Esqueleto], [Trazo delgado obtenido de una máscara, usado para muestrear distancias al fondo.],
  [F1 y F2], [Medias armónicas ponderadas de precisión y recall · F2 da mayor peso a recall.],
  [Fine-tuning], [Ajuste de pesos preentrenados usando datos del dominio ECC.],
  [FLOPs / VRAM], [Estimación de operaciones de coma flotante / memoria de la GPU.],
  [FP, FN, TP], [Predicción sin correspondencia / referencia omitida / predicción con correspondencia, respectivamente.],
  [Ground truth], [Referencia anotada. En segmentación, polígono rasterizado. Para ancho, medición externa en una sección.],
  [Head / neck], [Cabezal de salida / red intermedia que fusiona mapas de varias escalas.],
  [Holdout], [Conjunto retenido fuera del ajuste, usado para una evaluación independiente.],
  [Inferencia], [Aplicación de pesos congelados para calcular salidas de una imagen.],
  [IoU], [Intersection over Union. Solape dividido por la unión. Puede medirse en cajas o en máscaras.],
  [Letterbox], [Redimensionamiento conservando aspecto y agregando relleno cuando hace falta.],
  [MAE, MSE, RMSE], [Errores medio absoluto, medio cuadrático y raíz del error medio cuadrático.],
  [Máscara / prototipo], [Región binaria de una instancia / mapa base que el head combina con coeficientes.],
  [NMS], [Non-Maximum Suppression. Supresión de candidatos redundantes según score y solape.],
  [P3, P4, P5], [Mapas de pirámide con saltos de 8, 16 y 32 respecto de la entrada.],
  [Precisión / recall], [Parte correcta de las predicciones / parte recuperada de las referencias.],
  [ROI], [Region of interest. Región relevante para medir o evaluar, por ejemplo, superficie útil de la probeta.],
  [SHA-256], [Huella que identifica bytes de un archivo. Detecta copias exactas y enlaza pesos, datos y umbrales.],
  [SPPF], [Spatial Pyramid Pooling Fast. Agrega contexto con max-pooling repetido.],
  [Stride], [Salto espacial de una operación o paso efectivo de un mapa respecto a la entrada.],
  [Tensor], [Arreglo numérico con varias dimensiones. La entrada de la red tiene forma B×C×H×W.],
  [Transfer learning], [Reutilización de pesos aprendidos en un dominio para inicializar el ajuste en otro.],
  [YOLO], [You Only Look Once. Familia de modelos de predicción densa, con YOLO11-seg como variante de instancia usada aquí.],
)

= Referencias técnicas y anexos <referencias>

== Fuentes primarias del proyecto

Las rutas siguientes son relativas a `Crack Pattern/` salvo indicación. Las referencias R se refieren a la evidencia local. Las E respaldan la teoría, la biblioteca o el export. Los artefactos locales ignorados estaban disponibles en el entorno de auditoría, aunque no viajan automáticamente con un clon.

- *R1.* Git en `3bfab092e711539fc7569dc05ab44a0661eacfca`, rama `vicente/yolo11-crack-seg` · `202630/README.md`, `202630/.gitignore`, `Guia_Crack_Pattern_VS_Code_YOLO.pdf` y `PROMPT_TUTOR_CRACK_PATTERN.md`. La guía anterior tiene nueve páginas y describe aprendizaje y uso. Se conserva como antecedente.
- *R2.* `crack.py:55–124, 161–210, 284–450, 580–740` · `INSTRUCCIONES_CRACK.md` · `organizar_resultados_crack.py:84–285, 527–655, 1170–1370`. `ecc-cracks-v2-logic-agent-prompt.md` documenta intenciones de integración histórica y no certifica qué workflow remoto estaba desplegado.
- *R3.* `202630/dataset/data.yaml`, `README.dataset.txt`, `README.roboflow.txt`, el ZIP `Dataset_YOLOv11_test01.zip`, `derive_data.py:19–161`, `prepare_data.py:94–220` y `derived/ecc-v4-crack/{data.yaml,manifest.csv,independent_inventory.csv,independent_pending.csv}`.
- *R4.* `202630/artifacts/yolo11s-ecc/{README.md,best.pt,threshold.json}`. Arquitectura, formas, configuración y parámetros inspeccionados directamente con el código Ultralytics 8.4.226 instalado.
- *R5.* `202630/train.py:23–75, 86–187`, `202630/requirements.txt`, `runs/segment/vicente_yolo11{n,s}_1024/{args.yaml,results.csv,provenance.json}`, `outputs/monitoring/{yolo11n.stdout.log,vicente_yolo11s_1024.stdout.log,comparacion_modelos.csv}` y `outputs/smoke_test/`. El historial de ejecución y sus límites se documentan en el capítulo de resultados.
- *R6.* `202630/infer.py:26–132`, `202630/mask_io.py:15–50`, `crack_measurement.py:7–25`, `organizar_resultados_local.py:18–199` y `202630/outputs/yolo11s-refinement/infer-threshold-boundary/`. Se repitieron la inferencia y la agregación del archivo de ejemplo con el checkout actual. En el punto de entrada del proyecto ambas coincidieron con las cifras archivadas del caso.
- *R7.* `202630/evaluate.py:18–103, 110–254`, `outputs/evaluation/vicente_yolo11{n,s}_1024/{val,test}/metrics.json`, `outputs/yolo11s-refinement/{val-1024,val-1280,val-1536,test-1024,baseline-replay}/` y `outputs/yolo11s-refinement/diagnosis/errors.csv`. Los recortes de diagnóstico se reconstruyeron desde las fotos, los polígonos y las máscaras exportadas en val-1024.
- *R8.* `202610/resultados_crack_global/`, `202610/(1)/resultados_crack/NOTA_CALIBRACION.txt` y `202630/outputs/inference/vicente_yolo11n_1024/`. Las copias locales de resultados fuera de 202610 se trataron como antecedentes de la ruta histórica. Los CSV agregados y sus notas se usaron para verificar magnitudes.

== Bibliografía pública

- *E1.* Liu, H., Zhang, Q., Gu, C., Su, H. y Li, V. C. (2016). _Influence of micro-cracking on the permeability of engineered cementitious composites_. Cement and Concrete Composites 72, 104–113. Contexto de comportamiento y permeabilidad bajo ensayo. #link("https://doi.org/10.1016/j.cemconcomp.2016.05.016")[Artículo y DOI.]
- *E2.* Redmon, J., Divvala, S., Girshick, R. y Farhadi, A. (2016). _You Only Look Once: Unified, Real-Time Object Detection_. CVPR. Origen de la pasada unificada. #link("https://openaccess.thecvf.com/content_cvpr_2016/html/Redmon_You_Only_Look_CVPR_2016_paper.html")[CVF Open Access.]
- *E3.* Ultralytics. Modelos YOLO11 y fuentes de v8.4.226. La documentación general describe variantes, mientras el código etiquetado precisa la ruta estudiada. #link("https://docs.ultralytics.com/models/yolo11/")[YOLO11] · #link("https://github.com/ultralytics/ultralytics/blob/v8.4.226/ultralytics/cfg/models/11/yolo11-seg.yaml")[YAML YOLO11-seg] · #link("https://github.com/ultralytics/ultralytics/blob/v8.4.226/ultralytics/nn/modules/head.py")[Detect y Segment] · #link("https://github.com/ultralytics/ultralytics/blob/v8.4.226/ultralytics/nn/modules/block.py")[Bloques] · #link("https://github.com/ultralytics/ultralytics/blob/v8.4.226/ultralytics/utils/loss.py")[Pérdidas] · #link("https://github.com/ultralytics/ultralytics/blob/v8.4.226/ultralytics/utils/metrics.py")[Métricas].
- *E4.* PyTorch. _Autograd mechanics_ y _AdamW_. #link("https://docs.pytorch.org/docs/stable/notes/autograd.html")[Autograd] · #link("https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html")[AdamW].
- *E5.* Bolya, D., Zhou, C., Xiao, F. y Lee, Y. J. (2019). _YOLACT: Real-Time Instance Segmentation_. Analogía técnica de prototipos y coeficientes. #link("https://arxiv.org/abs/1904.02689")[Artículo.]
- *E6.* Li, X. y colaboradores (2020). _Generalized Focal Loss: Learning Qualified and Distributed Bounding Boxes for Dense Object Detection_. Marco teórico de DFL. #link("https://arxiv.org/abs/2006.04388")[Artículo.]
- *E7.* Roboflow Universe, Particle Tracking Velocimetry, _ECC Cracks_ · Ultralytics, _YOLO Instance Segmentation Dataset Format_. La licencia CC BY 4.0 y el nombre exacto de la versión se verificaron en el README del export. #link("https://universe.roboflow.com/particle-tracking-velocimetry/ecc-cracks")[Colección pública] · #link("https://docs.ultralytics.com/datasets/segment/")[Formato].
- *E8.* COCO API, `cocoeval.py`, y fuente de Ultralytics 8.4.226. Convención de IoU de 0,50 a 0,95 y métricas del val de la biblioteca. #link("https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/cocoeval.py")[COCOeval] · #link("https://github.com/ultralytics/ultralytics/blob/v8.4.226/ultralytics/models/yolo/segment/val.py")[Val de segmentación].
- *E9.* OpenCV y scikit-image. Operaciones de transformada de distancia y esqueleto. #link("https://docs.opencv.org/4.x/d7/d1b/group__imgproc__misc.html")[OpenCV distanceTransform] · #link("https://scikit-image.org/docs/stable/api/skimage.morphology.html#skimage.morphology.skeletonize")[scikit-image skeletonize].

== Anexo A · Identidad reproducible

#gridtable((.99fr,2.37fr), ([Huella], [SHA-256, dividido en dos líneas visuales]),
  [Peso best.pt publicado], [`25536a1049b8e631117e09bf61b076ae` \ `dcd925446ba6d6f89c8407abcf4de4d1`],
  [Validación congelada], [`acc449e1cb86ca60c3a1f0640275b2c5` \ `bbcebb16444509d5633f0de5cd39c946`],
  [Contenido del derivado], [`ece5e2ed8f3c58f71c99364ba6add4cb` \ `1a7e4c2ab149f9843311815f3bea9f66`],
  [Manifiesto del derivado], [`eb874f33848659f7e5cf7b15c7ea22c9` \ `0e52134b135711d77e7fbd0f94566515`],
)
Las huellas se concatenan sin espacios. El nombre del archivo de peso identifica la publicación dentro del repositorio, mientras el SHA verifica los bytes. La firma de validación incorpora clase, nombres de archivo y hashes de imagen/etiqueta. El `threshold.json` guarda tamaño, IoU de máscara, ancho de referencia fino y piso AP, y el test comprueba esta identidad. Inferencia solo verifica peso y resolución para aplicar el corte. Se recalcularon hashes del peso, la validación y el derivado durante la auditoría. [R3, R4, R7]

== Anexo B · Reproducir una inferencia corta y ubicar salidas

Desde `Crack Pattern/202630`, con el entorno del proyecto ya disponible, estos comandos usan el peso publicado con una foto derivada concreta y una ruta de salida nueva. La reproducción de la auditoría se hizo con GPU local. Para ejecutar en otro equipo sin CUDA, `--device cpu` es una opción de inferencia y evaluación. El entrenamiento del script principal verifica CUDA. Las cifras exactas en la frontera del umbral dependen también del entorno.

```powershell
$py = '.\.venv\Scripts\python.exe'
$w = '.\artifacts\yolo11s-ecc\best.pt'
$t = '.\artifacts\yolo11s-ecc\threshold.json'
$foto = (Get-ChildItem '.\derived\ecc-v4-crack\val\images\WIN_20240923_12_57_26*').FullName
$out = '.\outputs\caso-estudio-' + [guid]::NewGuid().ToString('N')
& $py .\infer.py --source $foto --weights $w --threshold $t --imgsz 1024 --output $out --overlays
& $py ..\organizar_resultados_crack.py --global-dir $out
```

Comprobar `inference.json`, `mediciones_crack.csv`, `masks/`, `overlays/` y los resúmenes. Para val el script acepta `--split val --min-precision 0.50`. Para test, `--split test --threshold` y el mismo tamaño. En un clon nuevo puede faltar la copia derivada y se genera a partir de `derive_data.py --source .\dataset`, con un directorio de salida disponible. Los detalles del entorno y las opciones están en el README local. [R1, R4, R6, R7]

== Anexo C · Estado comprobado e información faltante <faltantes>

#gridtable((1.08fr,2.46fr), ([Estado], [Qué puede afirmarse]),
  [Implementado y comprobado], [Checkpoint s y hash, grafo de 24 módulos, una clase, entrenamiento n/s, AP de val/test y umbral publicados, inferencia individual, geometría y generación de resúmenes.],
  [Implementado con validación insuficiente], [Medición manual comparativa, estimación de ancho desde máscara, ROI implícita por foto y agregación. Falta validación de ancho y área en nuevas probetas.],
  [Interpretación apoyada por el código], [El backbone cumple función de encoder, y la combinación de head y predictor decodifica instancias. Las escalas podrían favorecer diferentes anchuras. Falta ablación.],
  [Pendiente de implementar o medir], [Seguimiento entre fotos, calibración física local verificada, cuantificación de incertidumbre del ancho, ROI explícita, tolerancias y tiempos de extremo a extremo.],
  [Propuestas futuras], [Anotar holdout, validar con secciones manuales, negativos y finas. Comparar posprocesamiento, resolución, arquitecturas y eficiencia bajo control.],
  [Información sin verificar], [Despliegue exacto de Roboflow, decisiones iniciales de diseño, identidades de probetas históricas de 2024, geometría y condiciones completas de captura, protocolo y acuerdo de anotación, motivos de errores por condición y resultados de test independiente.],
)
Faltan además resultados en el estrato fino de val y test, MAE, sesgo, cobertura medida y un benchmark formal de cómputo de la ruta completa. Las inferencias nuevas de esta revisión se limitaron a una inspección con tensor sintético y un caso real con el peso publicado. Se usaron los historiales existentes para evaluar entrenamientos y se consultaron documentos del repositorio y fuentes públicas. El contexto privado de otras conversaciones no formó parte de la auditoría. Las estimaciones, propuestas y analogías de este documento están identificadas en su contexto y se pueden contrastar con sus fuentes.

