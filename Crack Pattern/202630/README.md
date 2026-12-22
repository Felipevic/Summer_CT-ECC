# YOLO11-seg para ECC Cracks en Windows

El dataset principal sale de los pares anotados en `202630/dataset`. La preparación conserva sus particiones y genera una copia bajo `derived`. El ZIP de ECC Cracks v4 BernardoV1 (CC BY 4.0) es una entrada alternativa. `202610` se usa como fuente de lectura para cruzar identidades, inventariar la prueba independiente o inferir.

## Instalar y preparar

Desde la carpeta donde quieras clonar el repositorio:

```powershell
git clone --branch vicente/yolo11-crack-seg https://github.com/Felipevic/Summer_CT-ECC.git
Set-Location -LiteralPath '.\Summer_CT-ECC\Crack Pattern\202630'
py -0p
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
py -3.12 -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install 'torch==2.10.0+cu128' 'torchvision==0.25.0+cu128' --index-url 'https://download.pytorch.org/whl/cu128'
if ($LASTEXITCODE) { throw 'Fallo la instalacion de PyTorch.' }
& $python -m pip install -r .\requirements.txt
if ($LASTEXITCODE) { throw 'Fallo la instalacion de requisitos.' }
& $python -m pip check
if ($LASTEXITCODE) { throw 'Requisitos incompatibles.' }
& $python -c "import torch; assert torch.cuda.is_available(), 'CUDA no disponible'; x=torch.ones(4, device='cuda:0'); print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name(0), x.sum().item())"
if ($LASTEXITCODE) { throw 'Corrige CUDA antes de continuar.' }
& $python .\derive_data.py --source .\dataset
if ($LASTEXITCODE) { throw 'Fallo la preparacion.' }
$data = '.\derived\ecc-v4-crack\data.yaml'
& $python .\train.py --data $data --dry-run
if ($LASTEXITCODE) { throw 'Fallo la validacion.' }
```

Para preparar desde el ZIP usa `& $python .\derive_data.py --zip .\Dataset_YOLOv11_test01.zip --output '.\derived\ecc-v4-desde-zip'`. Las 26 variantes del export con etiqueta vacía quedan registradas como fondos pendientes. Para incluir un fondo verificado, proporciona su SHA-256 con `--confirmed-backgrounds`, un hash por línea. La versión derivada tiene 618 imágenes de entrenamiento, 22 de validación y 5 de prueba histórica. La asignación de probetas de 2024 es desconocida.

## Entrenar y reanudar

```powershell
& $python .\train.py --data $data --model-size n --imgsz 1024 --batch 2 --epochs 1 --fraction 0.025 --run-name smoke_n_cuda
if ($LASTEXITCODE) { throw 'Fallo la prueba GPU.' }
& $python .\train.py --data $data --model-size n --imgsz 1024 --batch 2 --epochs 150 --workers 2 --run-name vicente_yolo11n_1024
if ($LASTEXITCODE) { throw 'Fallo YOLO11n-seg.' }
& $python .\train.py --data $data --model-size s --imgsz 1024 --batch 2 --epochs 150 --workers 2 --run-name vicente_yolo11s_1024
if ($LASTEXITCODE) { throw 'Fallo YOLO11s-seg.' }
```

Si YOLO11s-seg excede la VRAM, repite con `--batch 1 --run-name vicente_yolo11s_1024_b1` y registra la diferencia. Revisa `args.yaml` y `effective_batch` en `provenance.json`. Las dos corridas usan semilla 42, modo determinista, AMP y paciencia 30.

Para una corrida nueva a partir de un checkpoint de segmentación YOLO11n:

```powershell
$ownWeights = '.\runs\segment\vicente_yolo11n_1024\weights\best.pt'
& $python .\train.py --data $data --model-size n --initial-weights $ownWeights --imgsz 1024 --batch 2 --epochs 150 --run-name vicente_yolo11n_finetune
```

Para continuar la misma corrida interrumpida, usa su `last.pt` que conserva el optimizador. Ultralytics elimina el estado del optimizador al terminar una corrida normalmente.

```powershell
& $python .\train.py --data $data --resume '.\runs\segment\vicente_yolo11n_1024\weights\last.pt'
```

Cada corrida escribe `weights/best.pt`, `weights/last.pt`, `results.csv`, `args.yaml` y `provenance.json` bajo `runs/segment/<corrida>/`. Para compartir el modelo usa `best.pt` de la corrida completa y acompáñalo con `args.yaml`, `provenance.json`, `results.csv`, el YAML y manifiesto de datos, y los reportes de evaluación.

### Variante con atención cruzada P4/P5

`--cross-attention` activa la fusión experimental en la capa 12. P4 aporta las consultas y P5 a su resolución original aporta las claves y valores. El bloque aplica atención multicabeza, conexiones residuales, `LayerNorm` y un MLP. Luego concatena el mapa P4 resultante con P5 ampliado, conservando las dimensiones de salida de la capa. Se transfieren los pesos compatibles del inicializador y el bloque nuevo se ajusta durante el entrenamiento. [Implementación](cross_attention.py)

```powershell
$run = 'vicente_yolo11s_cross_attention_1024'
& $python .\train.py --data $data --model-size s --cross-attention --imgsz 1024 --batch 2 --epochs 150 --workers 2 --run-name $run
if ($LASTEXITCODE) { throw 'Fallo el entrenamiento con atencion cruzada.' }
$weights = ".\runs\segment\$run\weights\best.pt"
& $python .\evaluate.py --data $data --weights $weights --split val --imgsz 1024 --min-precision 0.50
```

`--resume` recupera la arquitectura desde el checkpoint. Los checkpoints de la variante se abren con `evaluate.py` e `infer.py` desde el repositorio, que incluye la clase de la capa. Para usar el umbral durante la inferencia, selecciona el `threshold.json` obtenido con ese peso en validación. Para comparar la variante con YOLO11s-seg, usa el mismo inicializador, las mismas particiones, la misma resolución y el mismo criterio de evaluación.

En la prueba CUDA con PyTorch 2.10.0, el *backend* de atención eficiente en memoria avisó que el cálculo de gradientes puede variar entre corridas con la misma semilla.

La corrida `vicente_yolo11s_cross_attention_1024` se detuvo en la época 68. El [checkpoint de la época 62](runs/segment/vicente_yolo11s_cross_attention_1024/weights/best-mask.pt) logró 26,36 % de mAP50–95 de máscara en validación. En las cinco fotos de prueba obtuvo 21 aciertos y 35 falsos positivos, frente a 21 y 46 del modelo base. La carpeta de [evaluación](outputs/evaluation/vicente_yolo11s_cross_attention_1024) contiene los umbrales, métricas, máscaras, superposiciones y curvas. El [monitor](outputs/monitoring/entrenar_cross_attention.py) registra el criterio de parada y guarda el mejor checkpoint según mAP de máscara.

## Evaluar y congelar el umbral

```powershell
foreach ($run in 'vicente_yolo11n_1024', 'vicente_yolo11s_1024') {
    $weights = ".\runs\segment\$run\weights\best.pt"
    & $python .\evaluate.py --data $data --weights $weights --split val --imgsz 1024 --overlays
    if ($LASTEXITCODE) { throw "Fallo la evaluacion val de $run." }
    & $python .\evaluate.py --data $data --weights $weights --split test --imgsz 1024 --overlays
    if ($LASTEXITCODE) { throw "Fallo la evaluacion test de $run." }
}
```

Los reportes quedan en `outputs/evaluation/<corrida>/{val,test,independent}/`. El mAP usa un piso de confianza de 0,001. El umbral operativo maximiza F2 en validación con coincidencia uno a uno a IoU de máscara ≥ 0,50. Con `--min-precision 0.50`, solo participan los umbrales con aciertos y precisión de al menos 50 %. Si ninguno cumple, se guarda el barrido y `operating_point` queda vacío. En el modo por defecto, si ningún umbral logra un acierto se utiliza 0,25 con F2 = 0. Las superposiciones muestran aciertos en verde, falsos positivos en rojo y referencias omitidas con un contorno celeste. El recall fino usa las referencias cuyo ancho mediano sobre el esqueleto es ≤ 4 px y queda vacío cuando no hay referencias finas. El test histórico de cinco fotos es preliminar.

El [checkpoint YOLO11s evaluado y su umbral](artifacts/yolo11s-ecc/README.md) incluyen los comandos para reproducir la comparación entre resoluciones y la prueba histórica.

`derived/ecc-v4-crack/independent_pending.csv` contiene las rutas exactas, hashes y nombres esperados para la prueba de 98 fotos únicas. Para incorporar sus anotaciones, prepara un directorio bajo `202630` con `<sha256>.txt` en formato YOLO-seg de una clase y una lista separada de hashes de fondos confirmados. Después genera una copia nueva y aplica el umbral ya congelado:

```powershell
& $python .\derive_data.py --source .\dataset --output '.\derived\ecc-v4-independent' --independent-labels '.\derived\anotaciones' --confirmed-backgrounds '.\derived\fondos_confirmados.txt'
$run = 'vicente_yolo11n_1024'
$weights = ".\runs\segment\$run\weights\best.pt"
$threshold = ".\outputs\evaluation\$run\val\threshold.json"
& $python .\evaluate.py --data '.\derived\ecc-v4-independent\independent.yaml' --split test --weights $weights --threshold $threshold --imgsz 1024
```

Las tres fotos compartidas entran una vez por hash en el mAP global. Su asignación por Dogbone requiere confirmación de origen.

## Inferir, medir y generar histogramas

```powershell
$run = 'vicente_yolo11n_1024'
$weights = ".\runs\segment\$run\weights\best.pt"
$threshold = ".\outputs\evaluation\$run\val\threshold.json"
$output = Join-Path $PWD 'outputs\inference\vicente_yolo11n_1024'
& $python .\infer.py --source '..\202610' --weights $weights --threshold $threshold --output $output --step-mm 5 --test-length-mm 100 --overlays
if ($LASTEXITCODE) { throw 'Revisa el estado de las fotos en mediciones_crack.csv.' }
& $python ..\organizar_resultados_crack.py --global-dir $output
```

El CSV contiene las rutas de fotos y máscaras, detecciones y estados por foto. Las máscaras PNG binarias están en `masks/` a resolución original. Los histogramas y tablas de distribución en píxeles quedan en `histogramas_por_mezcla/`. El área por foto usa la unión de máscaras. Los anchos quedan en px y las áreas en px². Los 5 mm se aplican al avance de fotos ordenadas por nombre dentro de cada Dogbone, desde 0 mm hasta el límite del ensayo de 100 mm. La posición queda vacía si falta una posición dentro de ese intervalo. Los conteos son observaciones por foto y las fotos de atribución incierta cuentan solo en el resumen de mezcla conocida.

Las referencias manuales se pueden entregar al organizador con `--reference-csv`. Se requieren `ruta_relativa,referencia_id,x_px,y_px,dx,dy,ancho_referencia_px`. Las coordenadas identifican el centro de la sección medida y `dx,dy` indican su dirección. Se informa MAE, sesgo firmado, emparejamientos y cobertura. Una sección que toca varias máscaras queda marcada como ambigua.
