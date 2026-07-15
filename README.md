# TFM - Deteccion de intrusiones en redes 5G mediante Graph Neural Networks

Trabajo de Fin de Master centrado en la deteccion y clasificacion de ataques de red sobre el
dataset **5G-NIDD**, modelando el trafico como distintos tipos de grafos (conexiones IP,
perfiles de comportamiento agregados) y clasificando cada flujo/arista mediante arquitecturas
basadas en **Graph Neural Networks** (GCN, GATv2, GATConv).

## Estructura del repositorio

```
.
├── Datasets/                      # Datos de entrada (no versionados, ver "Datos")
│   ├── Combined.csv                   # Dataset 5G-NIDD combinado
│   ├── ablation_k_results.csv         # Resultados del barrido de K (K-Means)
│   └── IP/                            # Datos por estacion base (BS1, BS2)
├── Output/                        # Figuras generadas por los notebooks (curvas, matrices, etc.)
│   ├── behavioural/
│   └── ip/
└── src/
    ├── eda/                        # Analisis exploratorio de datos
    │   ├── EDA.ipynb                   # EDA sobre Combined.csv
    │   └── EDA_ip_port.ipynb           # EDA sobre datos de IP/puerto por estacion base
    └── graph_methodology/          # Construccion de grafos y modelos GNN
        ├── NetworkTopologyVisualization.ipynb   # Mapa del testbed y ejemplos de grafo
        ├── Conexion/
        │   ├── ConexionGraph.ipynb         # Grafo origen->destino (ip -> ip:port), GATv2
        │   └── Normalizacion.py            # Normalizacion de campos QoS (DSCP/CoS)
        ├── IP/
        │   └── IPGraph.ipynb               # Grafo de IPs con esparsificacion consciente de clase
        └── behavioural/
            └── BehavioralProfileGraph_GAT.ipynb  # Perfiles de comportamiento (K-Means) + GATConv
```

## Metodologia

El repositorio explora tres formas distintas de construir el grafo a partir de los flujos de red,
cada una en su propio notebook standalone (reproducible de principio a fin sin checkpoints):

1. **Conexion (`Conexion/ConexionGraph.ipynb`)**: nodos IP -> IP:puerto, clasificacion de aristas
   con GATv2.
2. **IP (`IP/IPGraph.ipynb`)**: grafo de IPs con features de nodo/arista calculadas sobre el
   split de entrenamiento y esparsificacion consciente de clase para controlar el tamano del grafo.
3. **Perfiles de comportamiento (`behavioural/BehavioralProfileGraph_GAT.ipynb`)**: los nodos son
   perfiles de comportamiento obtenidos mediante K-Means (K optimo via silhouette + restriccion de
   densidad), enriquecidos con estadisticos por cluster y una feature gravitacional; encoder-decoder
   con GATConv y estudio de ablation (configuraciones A-H) para justificar cada decision de diseno.

Todos los notebooks siguen el mismo principio anti-fuga de datos: particion estratificada
70/10/20 (train/val/test), ajuste de encoders/scalers unicamente sobre train, y separacion entre
el grafo que ve el encoder (solo aristas de train) y el grafo completo usado por el decoder.

## Datos

El dataset utilizado es **5G-NIDD** (5G Network Intrusion Detection Dataset). Los ficheros de
`Datasets/` (`Combined.csv` e `IP/`) pesan varios cientos de MB y **no se versionan en git**
(ver `.gitignore`); deben colocarse manualmente en `Datasets/` respetando la estructura indicada
arriba antes de ejecutar los notebooks. Los datos pueden obtenerse de este enlace : https://etsin.fairdata.fi/dataset/9d13ef28-2ca7-44b0-9950-225359afac65

## Entorno y dependencias

Los notebooks se han ejecutado con **Python 3.10** y, entre otras, las siguientes librerias:

- `torch` 2.5.1 (CPU) + `torch_geometric` 2.7.0
- `pandas` 2.3.3, `numpy` 2.2.6, `scipy` 1.15.3, `scikit-learn` 1.7.2
- `matplotlib` 3.10.9, `seaborn` 0.13.2, `networkx` 3.4.2, `plotly` 6.8.0

Se recomienda crear un entorno virtual e instalar estas dependencias antes de abrir los notebooks
con Jupyter/JupyterLab.

## Ejecucion

Cada notebook esta pensado para ejecutarse de forma independiente y secuencial (celda a celda),
partiendo de los ficheros en `Datasets/`. Las figuras de evaluacion (curvas de entrenamiento,
matrices de confusion, atencion, ablation) se guardan en `Output/`.
