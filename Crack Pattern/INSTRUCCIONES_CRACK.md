# Analisis de grietas con Roboflow

## 1. Instalar dependencias

En VS Code, selecciona **Python 3.14 (64-bit)** y abre una terminal nueva.
Desde la carpeta `Crack Pattern`, comprueba la versión e instala las dependencias.
El script llama a la API REST de Roboflow directamente.

```powershell
python --version
python -m pip install -r requirements.txt
```

## 2. Configurar la API key

En PowerShell:

```powershell
$env:ROBOFLOW_API_KEY="TU_API_KEY"
```

Comprueba la clave y el workflow con una sola imagen sintética:

```powershell
python crack.py --check-api
```

## 3. Verificar carpetas detectadas

```powershell
python crack.py --dry-run
```

## 4. Procesar todas las fotos

Primero se ejecuta Roboflow sobre todas las fotos:

```powershell
python crack.py --output resultados_crack_global
```

Luego se organizan los resultados por mezcla usando la escala anterior: 5 mm
asociados al ancho completo de la imagen:

```powershell
python organizar_resultados_crack.py --global-dir resultados_crack_global --calibration-mode image-width --image-width-mm 5 --test-length-mm 100
```

La escala de ancho en micrometros queda:

```text
um/px = image_width_mm * 1000 / image_width_px
```

En estas imagenes: `5 mm * 1000 / 1280 px = 3.90625 um/px`.

Nota: las fotos fueron tomadas cada 5 mm a lo largo del ensayo de 100 mm.
Ese avance se usa para ubicar la posicion longitudinal de la foto. No se usa
como escala principal del ancho de grieta porque el registro entre fotos
consecutivas puede sobreestimar la escala cuando hay solape, textura repetida
o cambios de encuadre.

## 5. Archivos generados

`resultados_crack_global/mediciones_crack.csv` es el archivo fuente de la
inferencia y permite regenerar las figuras sin volver a ejecutar Roboflow. El
organizador vuelve a generar los CSV globales de calibracion, comparabilidad,
resumenes y distribuciones, ademas de las tablas de cada mezcla. Los conteos
usan todas las fotografias disponibles y no se normalizan a una cantidad fija.

Los histogramas quedan en:

- `(1)/resultados_crack/histogramas/histograma_ancho_grieta_por_dogbone_um.png`
- `(2)/resultados_crack/histogramas/histograma_ancho_grieta_por_dogbone_um.png`
- `(8)/resultados_crack/histogramas/histograma_ancho_grieta_por_dogbone_um.png`
- `(9)/resultados_crack/histogramas/histograma_ancho_grieta_por_dogbone_um.png`

La figura comparativa con las cuatro mezclas en un unico grafico queda en
`resultados_crack_global/histogramas_por_mezcla/histograma_comparativo_4_mezclas_por_dogbone_um.png`.
Usa una familia de colores por mezcla: amarillos para
`RDC-0.25-SS`, rojos para `RDC-0.3-SS`, azules para `RDC-0.3-RS` y verdes para
`RDC-0.35-RS`. Los tonos dentro de cada familia identifican los Dogbones, las
diez series se agrupan dentro de cada intervalo de ancho y la leyenda se resume
a un color representativo para cada mezcla.

La version con intervalos uniformes de 30 um y un ultimo bin para los anchos
mayores que 120 um esta en
`resultados_crack_global/histogramas_por_mezcla/histograma_comparativo_4_mezclas_por_dogbone_hasta_120_um.png`.

Convencion de limites:

- En el histograma original, `10-30` significa `10 <= w < 30`, y lo mismo se
  aplica a los intervalos interiores. El ultimo bin es `w >= 150`.
- En el histograma de intervalos uniformes, los bins son `<30`, `30-60`,
  `60-90`, `90-120` y `>120`. Los intervalos interiores se cierran por la
  izquierda y se abren por la derecha; `90-120` incluye el valor 120 y el
  ultimo bin contiene exclusivamente `w > 120`.
- No existen vacios ni solapes entre intervalos.

La tabla de publicacion se conserva como imagen en
`resultados_crack_global/histogramas_por_mezcla/tabla_resumen_patron_grietas.png`.
Incluye las fotos analizadas, el numero total de grietas observado y el
porcentaje de area agrietada de cada mezcla.

Las tablas del calculo de area se guardan en:

- `resultados_crack_global/area_agrietada_por_imagen.csv`
- `resultados_crack_global/area_agrietada_por_dogbone.csv`
- `resultados_crack_global/area_agrietada_por_mezcla.csv`
- `resultados_crack_global/resumen_area_agrietada_por_mezcla.xlsx`

El archivo Excel tiene una mezcla por fila y una variable por columna. Incluye
formatos numericos, filtros, encabezados fijos, anchos legibles y una hoja
separada con la metodologia.

Se informan dos cocientes complementarios:

```text
ratio_imagenes = suma(area_mascara_px2) / suma(area_imagen_px2)
area_ensayo_nominal = 100 mm * altura_fisica_mediana_de_imagen
ratio_ensayo = suma(area_grietas_mm2) / suma(area_ensayo_nominal_mm2)
```

El primer denominador es toda la superficie efectivamente fotografiada. El
segundo representa la banda nominal de ensayo de 100 mm de cada Dogbone y es el
que aparece en la tabla de publicacion. El largo puede cambiarse con
`--test-length-mm`. Con la calibracion principal, las areas en mm2 se obtienen
multiplicando los pixeles cuadrados por `(0.00390625 mm/px)^2`.

## 6. Histogramas por Dogbone

Cada mezcla tiene un histograma propio. Cada color corresponde a un Dogbone y
la leyenda usa `DB1`, `DB2` o `DB3`. Los titulos son:

- `RDC-0.25-SS`
- `RDC-0.3-SS`
- `RDC-0.3-RS`
- `RDC-0.35-RS`

En las figuras se muestra solamente el nombre `RDC-...`, sin el numero de
mezcla. La leyenda contiene solo `DB1`, `DB2` y `DB3`, y el eje Y se denomina
`Number of Cracks`.

Cada barra representa el numero de grietas realmente observado en todas las
fotos del Dogbone. Por tanto, se conservan sin reescalar los Dogbones de 19,
20, 21 y 22 fotografias.

Una deteccion se identifica por mezcla, Dogbone, imagen e indice de prediccion.
Si esa clave aparece repetida, se cuenta una sola vez. El CSV actual no contiene
claves duplicadas. Como la inferencia no se guardo con poligonos, no es posible
calcular la union espacial de dos mascaras diferentes ni decidir si dos
predicciones con indices distintos y ubicadas en fotos solapadas representan
la misma grieta fisica. Para resolver ese caso seria necesario conservar las
mascaras o poligonos en una futura inferencia.

## Nota sobre el workflow actual

El script usa `ecc-cracks-v2-logic` de forma predeterminada. Puedes usar un
modelo directo pasando `--model-id`:

```powershell
python crack.py --model-id "TU_MODELO/VERSION" --image-width-mm 5 --output resultados_crack
```
