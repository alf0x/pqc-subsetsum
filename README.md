# PQC-SubsetSum

### Algoritmi Avanzati — Progetto universitario

Implementazione e analisi sperimentale del crittosistema storico di **Merkle–Hellman**, basato sul problema **SubsetSum**, con un confronto tra programmazione dinamica e backtracking e un'introduzione a **Learning With Errors (LWE)**.

**Python 3.11+ · 327 test superati · 72 esperimenti · 9 grafici**

> [!WARNING]
> Il progetto ha finalità esclusivamente didattiche. Merkle–Hellman è un crittosistema insicuro e non deve essere utilizzato per proteggere dati reali. La dimostrazione di LWE non implementa un crittosistema post-quantistico completo.

**[Consulta la relazione finale](docs/report.md)**

## Obiettivi

Il progetto studia il rapporto tra complessità computazionale e crittografia a chiave pubblica attraverso tre attività:

- Implementazione di Merkle–Hellman mediante le funzioni `Gen()`, `Enc()` e `Dec()`, sfruttando sequenze supercrescenti e aritmetica modulare.
- Analisi di due algoritmi generici per il recupero del messaggio a partire dalla chiave pubblica e dal cifrato: programmazione dinamica e backtracking con potatura.
- Dimostrazione del ruolo del rumore in Learning With Errors, un problema alla base di diversi schemi di crittografia post-quantistica.

Per un messaggio binario $m$ e una chiave pubblica $PK=(p_1,\ldots,p_n)$, il cifrato di Merkle–Hellman è

$$
C = \sum_{i=1}^{n} m_i p_i.
$$

Recuperare il messaggio dai soli pesi pubblici e dal cifrato equivale a trovare una soluzione della corrispondente istanza di SubsetSum.

## Installazione

**Requisiti:** Python 3.11 o superiore, Git e pip.

Dopo aver clonato la repository dal pulsante **Code** di GitHub, entrare nella directory del progetto e creare un ambiente virtuale.

```bash
python -m venv .venv
```

Attivazione su Linux con Fish:

```fish
source .venv/bin/activate.fish
```

Oppure, con Bash o Zsh:

```bash
source .venv/bin/activate
```

Installare il progetto e le dipendenze di sviluppo:

```bash
python -m pip install -e .
python -m pip install -r requirements-dev.txt
```

Il core crittografico e gli algoritmi di attacco utilizzano la libreria standard Python. Matplotlib è utilizzato per i grafici e pytest per i test.

## Utilizzo

L'interfaccia a riga di comando è accessibile tramite:

```bash
pqc-subsetsum --help
```

| Comando | Funzionalità |
|---|---|
| `demo` | Generazione delle chiavi, cifratura e decifratura |
| `attack` | Attacchi mediante programmazione dinamica e backtracking |
| `lwe` | Dimostrazione di Learning With Errors |
| `benchmark` | Esecuzione della campagna sperimentale |
| `plot` | Elaborazione dei risultati e generazione dei grafici |

In alternativa, è possibile utilizzare `python -m pqc_subsetsum`.

### Merkle–Hellman

```bash
pqc-subsetsum demo --message 10110010 --seed 42
```

Esempio di risultato:

```text
Original message: 10110010
Ciphertext: 5154
Recovered message: 10110010
Correctness: PASS
```

Per generare un messaggio casuale di dimensione specificata:

```bash
pqc-subsetsum demo --size 32
```

### Attacchi SubsetSum

```bash
pqc-subsetsum attack --message 10110010 --gap-max 1
```

È possibile eseguire un singolo algoritmo o configurare i limiti di risorse:

```bash
pqc-subsetsum attack --size 8 --algorithm dp
pqc-subsetsum attack --size 20 --algorithm backtracking
pqc-subsetsum attack --size 32 --max-cells 1000000 --max-nodes 100000
```

| Stato | Significato |
|---|---|
| `found` | Soluzione individuata |
| `no_solution` | Nessuna soluzione esistente |
| `limit_reached` | Limite computazionale raggiunto |

### Learning With Errors

```bash
pqc-subsetsum lwe
```

La dimostrazione confronta un sistema lineare modulare privo di rumore con la sua versione perturbata:

```text
Noiseless status: unique
Noisy status: inconsistent
```

Nell'istanza dimostrativa, il solutore esatto recupera il segreto senza rumore. Quando vengono introdotti errori, il sistema ottenuto ignorandoli risulta inconsistente. L'esperimento illustra il ruolo del rumore, senza dimostrare la difficoltà computazionale di LWE.

## Analisi sperimentale

| Parametro | Configurazione |
|---|---|
| Dimensione del messaggio | 8, 12, 16, 20, 24, 32, 64, 128 bit |
| `gap_max` | 1, 16, 256 |
| Ripetizioni per configurazione | 3 |
| Seed principale | 42 |
| Configurazioni | 24 |
| Esperimenti | 72 |
| Limite DP | 1.000.000 celle |
| Limite backtracking | 100.000 nodi |

La campagna misura tempi di esecuzione, picchi delle allocazioni Python, dimensioni delle chiavi e del cifrato e risorse utilizzate dagli attacchi.

### Risultati principali

| Algoritmo | Istanze risolte | Istanze interrotte | Percentuale risolta |
|---|---:|---:|---:|
| Programmazione dinamica | 10 | 62 | 13,89% |
| Backtracking | 36 | 36 | 50,00% |

La programmazione dinamica raggiunge il limite di celle in tutte le istanze sperimentate da 16 bit. Il backtracking risolve tutte le istanze fino a 20 bit e raggiunge il limite di nodi in tutte quelle da 24 bit.

Questi risultati valgono per le istanze e i limiti sperimentali adottati. I due budget misurano risorse differenti e non costituiscono una misura di sicurezza crittografica.

#### Programmazione dinamica

![Celle richieste dalla programmazione dinamica](results/plots/04_dp_cells.png)

La tabella di raggiungibilità richiede nominalmente $(n+1)(C+1)$ celle. Il costo $O(nC)$ è pseudopolinomiale perché dipende dal valore numerico del cifrato $C$, non dalla sola lunghezza della sua rappresentazione binaria.

#### Backtracking

![Nodi visitati dal backtracking](results/plots/05_backtracking_nodes.png)

L'esplorazione per inclusione ed esclusione, pur sfruttando tecniche di potatura, mantiene una complessità temporale esponenziale nel caso peggiore, $O(2^n)$, e uno spazio ausiliario $O(n)$ in termini di stati di ricerca.

### Risultati e riproducibilità

- [Dataset sperimentale](results/benchmark.csv)
- [Statistiche aggregate](results/summary.csv)
- [Grafici completi](results/plots/)
- [Metodologia sperimentale](docs/benchmarking.md)

Per ripetere la campagna senza sovrascrivere i risultati originali:

```bash
pqc-subsetsum benchmark --output results/reproduced/benchmark.csv
pqc-subsetsum plot --input results/reproduced/benchmark.csv --summary results/reproduced/summary.csv --output-dir results/reproduced/plots
```

I seed rendono riproducibili le istanze generate. Tempi e misure di memoria possono variare in base all'ambiente di esecuzione.

## Test e qualità del codice

```bash
python -m pytest -q
python -m ruff check .
```

Risultato della verifica finale:

```text
327 passed
All checks passed!
```

La suite copre le operazioni crittografiche, gli algoritmi di attacco, la dimostrazione LWE, i benchmark, l'elaborazione statistica, i grafici e la CLI.

## Struttura della repository

```text
pqc-subsetsum/
├── README.md
├── pyproject.toml
├── requirements-dev.txt
├── docs/                    # Documentazione teorica e relazione finale
├── src/
│   └── pqc_subsetsum/
│       ├── cli.py
│       ├── crypto/          # Gen, Enc, Dec e teoria dei numeri
│       ├── attacks/         # DP, backtracking e LWE
│       └── benchmark/       # Runner e plotter
├── tests/
└── results/
    ├── benchmark.csv
    ├── summary.csv
    └── plots/
```

## Documentazione

| Documento | Contenuto |
|---|---|
| [Roadmap](docs/roadmap.md) | Pianificazione del progetto |
| [Theory](docs/theory.md) | Fondamenti matematici e crittografici |
| [Architecture](docs/architecture.md) | Progettazione del software |
| [Complexity Analysis](docs/complexity-analysis.md) | Analisi algoritmica |
| [Benchmarking](docs/benchmarking.md) | Metodologia sperimentale |
| [Report](docs/report.md) | Relazione finale e discussione dei risultati |

## Considerazioni sulla sicurezza

La NP-completezza della versione decisionale di SubsetSum non implica che ogni istanza del problema sia difficile da risolvere. La variante base di Merkle–Hellman fu violata da Adi Shamir nel 1982 con un attacco in tempo polinomiale.

Il progetto distingue quindi la correttezza matematica di un crittosistema dalla sua sicurezza effettiva. Anche il raggiungimento dei limiti computazionali degli attacchi implementati non dimostra la sicurezza classica o post-quantistica.

I riferimenti scientifici e gli approfondimenti sono disponibili nella [relazione finale](docs/report.md).

---

Progetto universitario realizzato nell'ambito del corso di **Algoritmi Avanzati**.
