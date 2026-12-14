# YOLO11s-seg para grietas ECC

El [checkpoint](best.pt) proviene de `vicente_yolo11s_1024`. El [umbral congelado](threshold.json) registra el SHA-256 del archivo y la identidad de la validación. La configuración elegida usa `imgsz=1024` y confianza ≥ 0,07922092825174332.

## Validación

Se usaron las mismas 22 fotos, con 240 instancias anotadas y emparejamiento uno a uno a IoU de máscara ≥ 0,50. Se maximizó F2 con precisión ≥ 50 % y se exigió mantener el mAP50–95 de máscara de la línea base. Las resoluciones se evaluaron con los mismos pesos en CUDA, sin reentrenar. La revisión previa encontró 79 falsos positivos con IoU en [0,15, 0,50) respecto de alguna referencia, 12 duplicados de referencias ya emparejadas y 53 con IoU < 0,15.

| Tamaño | Precisión | Recall | F2 | mAP50–95 de máscara | Aciertos | Falsos positivos | Omisiones |
|---|---:|---:|---:|---:|---:|---:|---:|
| **1024** | 50,68 % | 61,67 % | 0,5911 | **27,17 %** | 148 | 144 | 92 |
| 1280 | 51,52 % | 63,75 % | 0,6086 | 26,17 % | 153 | 144 | 87 |
| 1536 | 51,80 % | 60,00 % | 0,5816 | 22,94 % | 144 | 134 | 96 |

A 1280 se recuperaron cinco grietas adicionales con el piso de precisión. Al igualar exactamente los 148 aciertos de la línea base, esa resolución produjo 126 falsos positivos, 18 menos. Se conservó 1024 por su mayor mAP50–95.

## Prueba histórica

| Umbral elegido en validación | Precisión | Recall | F2 | mAP50–95 de máscara | Aciertos | Falsos positivos | Omisiones |
|---|---:|---:|---:|---:|---:|---:|---:|
| Anterior, 0,05452 | 25,61 % | 48,84 % | 0,4134 | 15,50 % | 21 | 61 | 22 |
| Congelado, 0,07922 | 31,34 % | 48,84 % | 0,4393 | 15,50 % | 21 | 46 | 22 |

El piso se aplica al elegir el umbral en validación. En la prueba de cinco fotos hubo 15 falsos positivos menos con los mismos 21 aciertos. Validación y prueba histórica tuvieron cero referencias con ancho mediano ≤ 4 px. Las 98 fotos independientes siguen pendientes de anotación. El error absoluto medio del ancho, el sesgo y la cobertura quedan pendientes de mediciones manuales de referencia.

## Reproducir en PowerShell

Ejecuta desde `Crack Pattern/202630` con el [entorno y el dataset derivado](../../README.md) preparados.

```powershell
$python = '.\.venv\Scripts\python.exe'
$data = '.\derived\ecc-v4-crack\data.yaml'
$weights = '.\artifacts\yolo11s-ecc\best.pt'
$threshold = '.\artifacts\yolo11s-ecc\threshold.json'
$output = '.\outputs\yolo11s-ecc-' + [guid]::NewGuid().ToString('N')
foreach ($imgsz in 1024, 1280, 1536) {
    & $python .\evaluate.py --data $data --weights $weights --split val --imgsz $imgsz --min-precision 0.50 --overlays --output "$output\val-$imgsz"
    if ($LASTEXITCODE) { throw "Falló la validación a $imgsz px." }
}
& $python .\evaluate.py --data $data --weights $weights --split test --imgsz 1024 --threshold $threshold --overlays --output "$output\test"
if ($LASTEXITCODE) { throw 'Falló la prueba histórica.' }
& $python .\infer.py --source '..\202610' --weights $weights --threshold $threshold --imgsz 1024 --step-mm 5 --test-length-mm 100 --overlays --output "$output\inference"
if ($LASTEXITCODE) { throw 'Falló la inferencia.' }
```
