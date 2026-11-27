# Grafici per la presentazione

Queste figure sono ricavate dalla campagna sperimentale definitiva:
72 esperimenti, 24 configurazioni e 3 ripetizioni per configurazione.

Sono esportate in PNG (2880 × 1620 pixel, formato 16:9) e SVG.
I grafici originali in `results/plots/` non vengono modificati.

## Grafici principali

| File | Didascalia proposta |
|---|---|
| `main/01_dp_cells` | La crescita delle celle nominalmente richieste mette in evidenza il costo pseudopolinomiale della DP. Per gap_max = 1, da 8 a 12 bit il numero mediano di celle aumenta di 72,45 volte. La linea tratteggiata indica il limite di 1.000.000 di celle. |
| `main/02_backtracking_nodes` | Il numero mediano di nodi visitati cresce rapidamente negli attacchi completati. Da 24 a 128 bit tutti gli attacchi osservati raggiungono il limite di 100.000 nodi; il punto arancione è un'interruzione, non una soluzione. |
| `main/03_attack_success` | La DP completa 10 esperimenti su 72 (13,89%), il backtracking 36 su 72 (50%). Le percentuali valgono entro i rispettivi budget e non rappresentano una misura di sicurezza. |

## Grafici di riserva

| File | Didascalia proposta |
|---|---|
| `backup/04_crypto_times` | Mediane sui nove esperimenti disponibili per ogni dimensione. Le operazioni legittime restano nell'ordine dei microsecondi. |
| `backup/05_dp_times` | Per gap_max = 1, i tempi della DP vengono confrontati con Enc() e Dec() soltanto per le configurazioni in cui tutti gli attacchi DP sono conclusi. |
| `backup/06_attack_memory` | Il picco massimo delle allocazioni Python tracciate distingue gli attacchi completati da quelli interrotti. La DP interrotta non alloca la tabella. |
| `backup/07_key_sizes` | Per gap_max = 1, la crescita mediana delle dimensioni binarie delle chiavi è coerente con un costo di rappresentazione quadratico. |
| `backup/08_ciphertext_expansion` | Il rapporto di espansione mediano tende a diminuire al crescere di n; i valori dipendono dal parametro gap_max. |

## Rigenerazione

Dalla root del progetto, con il virtual environment attivo e le dipendenze
del progetto installate:

```fish
python scripts/generate_presentation_plots.py
```

Lo script legge i file definitivi `results/benchmark.csv` e
`results/summary.csv` ed esporta le figure in questa directory.
È dedicato alla campagna da 72 esperimenti descritta nella relazione.

Il formato SVG consente il ridimensionamento vettoriale, mentre il PNG
è disponibile come alternativa compatibile.
