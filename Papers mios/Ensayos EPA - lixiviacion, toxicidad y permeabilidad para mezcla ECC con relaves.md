# Ensayos de lixiviación, toxicidad y permeabilidad para mezcla ECC con relaves de cobre (procedimientos EPA)

Hay dos etapas distintas del material, con métodos EPA distintos para cada una: (1) el relave o la mezcla fresca/granular, antes o sin curar, para saber si es peligroso; y (2) la probeta ya endurecida, para permeabilidad y lixiviación de metales en condición de uso real.

## Etapa 1 — Caracterización del relave o la mezcla fresca/granular

### Método 1311 (TCLP — Toxicity Characteristic Leaching Procedure)

Es el método que define si un residuo es "hazardous" bajo RCRA por metales (códigos D004–D011). Requiere:

- Agitador rotatorio de extremo a extremo (end-over-end), 30 ± 2 rpm.
- Reducción de partícula a ≤9.5 mm (0.375 in) de dimensión mínima, o superficie ≥3.1 cm²/g (criterio pensado para materiales filamentosos; no aplica normalmente a materiales granulares como un relave).
- Determinación previa del fluido de extracción según el pH de la muestra en agua (secc. 7.1.4 del método):
  - Fluido de extracción **#1** (pH 4.93 ± 0.05: ácido acético + NaOH) si el pH medido es ≤5.0.
  - Fluido de extracción **#2** (pH 2.88 ± 0.05: solo ácido acético diluido) si el pH medido es >5.0.
- Relación líquido:sólido = 20:1 (peso del fluido de extracción = 20 × peso de la fase sólida).
- Agitación 18 ± 2 horas.
- Filtración del extracto con membrana de fibra de vidrio de 0.6–0.8 μm (filtro lavado con ácido si el interés son metales).
- Envase: se recomienda vidrio borosilicato para inorgánicos.

El extracto resultante (TCLP extract) se analiza y se compara contra los límites regulatorios de 40 CFR 261.24:

| Contaminante | Código | Límite regulatorio (mg/L) |
|---|---|---|
| Arsénico | D004 | 5.0 |
| Bario | D005 | 100.0 |
| Cadmio | D006 | 1.0 |
| Cromo | D007 | 5.0 |
| Plomo | D008 | 5.0 |
| Mercurio | D009 | 0.2 |
| Selenio | D010 | 1.0 |
| Plata | D011 | 5.0 |

### Método 1312 (SPLP — Synthetic Precipitation Leaching Procedure)

Misma lógica y aparataje que TCLP, pero usa agua de lluvia sintética en vez de ácido acético como fluido de extracción. Se usa cuando se quiere simular lixiviación ambiental "normal" (exposición a lluvia/infiltración) en vez del peor caso ácido tipo vertedero que simula TCLP.

### Método 1313 (LEAF — Liquid-Solid Partitioning as a Function of Extract pH)

Es el método más pertinente para este tipo de material: está pensado explícitamente para "industrial wastes, soils, sludges, combustion residues, sediments, stabilized materials, **construction materials, and mining wastes**". No es un método regulatorio (no determina por sí solo si el residuo es peligroso), pero entrega la curva de liberación de cada metal en función del pH del extracto.

- Relación líquido:sólido = 10 mL de extractante por gramo de muestra seca.
- Rango de pH cubierto: 2 a 13 (mediante distintas dosis de HNO₃ o KOH en agua reactivo).
- Requiere reducción de tamaño de partícula para homogeneizar y acelerar el equilibrio; el método define masa mínima y tiempo de contacto en función del diámetro de partícula (Tabla 1 del método).
- Muy útil para caracterizar el relave crudo o la matriz cementicia antes de decidir la dosificación, y para modelar geoquímicamente qué fases minerales controlan la liberación de metales.

### Análisis de los eluatos (cualquiera de los tres métodos anteriores)

- Metales: ICP-OES (SW-846 **Método 6010D**) o ICP-MS (SW-846 **Método 6020B**).
- Mercurio: SW-846 **Método 7470A** (residuos líquidos/extractos acuosos).

## Etapa 2 — Probeta ya endurecida: permeabilidad y lixiviación de metales

### Ensayo de permeabilidad

No existe un método EPA específico para esto; es un ensayo de materiales/geotécnico. Dos referencias directamente aplicables:

- **Li (2019), *Engineered Cementitious Composites (ECC)*, Cap. 7.3** (ya en la carpeta del proyecto): describe el montaje usado para ECC — probeta sellada en los bordes con epoxi para forzar flujo unidireccional, saturación en agua durante 14 días antes del ensayo, y dos configuraciones posibles:
  - **Cabeza variable (falling head)**: para materiales de baja permeabilidad.
  - **Cabeza constante (constant head)**: para materiales con permeabilidad demasiado alta para usar cabeza variable de forma práctica.
  - Ambos montajes usan placas de acrílico (Plexiglass) con reservorios de agua arriba y abajo de la probeta, y entregan el coeficiente de permeabilidad k en m/s.
- **ASTM D5084**: método normado alternativo, permeámetro de pared flexible (flexible-wall permeameter), típicamente usado en suelos pero aplicable a materiales cementicios de baja permeabilidad.

### Método 1315 (LEAF — Mass Transfer Rates of Constituents in Monolithic or Compacted Granular Materials, Semi-Dynamic Tank Leaching Procedure)

Este es el método EPA correcto para saber si la probeta ya curada lixivia metales en condición de uso real (como monolito, no como material granular):

- La probeta (cilindro o bloque, formada, cortada o moldeada) se sumerge en agua reactivo.
- El agua se renueva en **9 intervalos de tiempo predefinidos**, y se mide la concentración de cada analito en cada renovación.
- Los resultados se grafican como concentración liberada en función del tiempo, lo que permite estimar si el mecanismo de liberación es controlado por difusión (típico de un monolito cementicio) y calcular tasas de transferencia de masa.
- Se puede usar la misma probeta que ya se usó para el ensayo de permeabilidad, o una gemela curada en las mismas condiciones.
- Aplica tanto a materiales monolíticos (cemento, concreto, vidrio, ladrillos) como a materiales granulares compactados (compactación tipo Proctor).

El agua de cada renovación (o el agua que atravesó la probeta durante el ensayo de permeabilidad) se analiza con los mismos métodos de la Etapa 1: ICP-OES/ICP-MS (6010D/6020B) y Hg por 7470A.

## Nota sobre marco regulatorio local

Este resumen sigue procedimientos EPA/SW-846 (Estados Unidos), útiles como metodología técnica de caracterización. Para un proyecto con relaves en Chile (p. ej. contexto Codelco), conviene verificar en paralelo el marco regulatorio chileno — el DS 148 (clasificación de residuos peligrosos) no necesariamente exige TCLP tal cual para determinar si un residuo es peligroso; puede requerir otro procedimiento de lixiviación específico para efectos de cumplimiento normativo local, aunque los métodos EPA/LEAF sirven igualmente como caracterización técnica del material.

## Resumen de equipos/insumos necesarios

- Agitador rotatorio de extremo a extremo (30 ± 2 rpm) para TCLP/SPLP.
- Reactivos: ácido acético glacial, NaOH 1N, HCl 1N, HNO₃ y KOH diluidos (para 1313), agua reactivo tipo II.
- Filtros de fibra de vidrio 0.6–0.8 μm y equipo de filtración a presión/vacío.
- pH-metro calibrado.
- Celda de permeabilidad (armable con placas de acrílico y reservorios, según Fig. 7.13 de Li 2019) o permeámetro de pared flexible (ASTM D5084).
- Sellante epoxi para bordes de probeta.
- Recipiente de lixiviación tipo tanque para Método 1315, con capacidad de renovar el agua reactivo en los intervalos definidos.
- Acceso a laboratorio con ICP-OES/ICP-MS para análisis de metales en los eluatos y aguas de permeabilidad.

## Fuentes

- [EPA Method 1315 — Mass Transfer Rates of Constituents in Monolithic or Compacted Granular Materials](https://www.epa.gov/hw-sw846/sw-846-test-method-1315-mass-transfer-rates-constituents-monolithic-or-compacted-granular)
- [Regulatory Levels for the TCLP — TCEQ](https://www.tceq.texas.gov/downloads/assistance/waste/matrix/tclp-levels.pdf/@@download/file/tclp-levels.pdf)
- [40 CFR 261.24 — Toxicity characteristic (eCFR)](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-I/part-261/subpart-C/section-261.24)
- EPA Method 1311 (TCLP) y EPA Method 1313 — documentos ya presentes en la carpeta del proyecto (`EPA1311.pdf`, `EPA1313_Method.pdf`).
- Li, V.C. (2019). *Engineered Cementitious Composites (ECC): Bendable Concrete for Sustainable and Resilient Infrastructure*, Springer, Cap. 7.3 (Permeability of ECC).
