
# PQC-SubsetSum

### Algoritmi Avanzati — Progetto universitario

Implementazione e analisi sperimentale del crittosistema
storico di Merkle-Hellman, basato sul problema SubsetSum,
con approfondimenti sulla programmazione dinamica,
il backtracking e Learning With Errors (LWE).

**Python 3.11+ · 327 test superati · 72 esperimenti · 9 grafici**

> **Avvertenza:** il progetto ha finalità esclusivamente
> didattiche. Merkle-Hellman non è un crittosistema
> post-quantistico sicuro e non deve essere utilizzato
> per proteggere dati reali.

---

## Panoramica

Il progetto studia il rapporto tra complessità
computazionale e crittografia a chiave pubblica
attraverso la formalizzazione, l'implementazione
e l'analisi sperimentale di algoritmi relativi
al problema SubsetSum.

La costruzione utilizza una sequenza super-crescente
privata, trasformata modularmente per ottenere
la chiave pubblica.

Le operazioni crittografiche legittime vengono
confrontate con algoritmi generici di risoluzione
del problema SubsetSum.

Il progetto comprende inoltre una dimostrazione
di Learning With Errors, finalizzata a illustrare
il ruolo del rumore nella crittografia basata
sui reticoli.

## Relazione finale

La relazione completa comprende la formalizzazione
matematica, l'analisi delle complessità, la metodologia
sperimentale, i risultati e le considerazioni
critiche sulla sicurezza.

**[Consulta la relazione finale](docs/report.md)**

---

## Funzionalità

- Generazione di sequenze super-crescenti.
- Generazione delle chiavi mediante Gen().
- Cifratura mediante Enc().
- Decifratura mediante Dec().
- Calcolo dell'inverso modulare tramite
  algoritmo euclideo esteso.
- Attacco mediante programmazione dinamica.
- Attacco mediante backtracking e potatura.
- Gestione esplicita dei limiti computazionali.
- Dimostrazione Learning With Errors.
- Benchmark riproducibili mediante seed.
- Misurazione dei tempi e delle allocazioni di memoria.
- Esportazione dei risultati in formato CSV.
- Analisi statistica e generazione dei grafici.
- Interfaccia a riga di comando unificata.
- Suite automatica di test.

---

## Installazione

### Requisiti

- Python 3.11 o superiore.
- Git.
- pip.

Clonare la repository attraverso il pulsante
**Code** di GitHub ed entrare nella directory
del progetto.

### Creazione del virtual environment

    python -m venv .venv

Attivazione su Linux con Fish:

    source .venv/bin/activate.fish

Attivazione su Linux con Bash o Zsh:

    source .venv/bin/activate

### Installazione del progetto

    python -m pip install -e .
    python -m pip install -r requirements-dev.txt

Il core crittografico e gli algoritmi di
crittanalisi utilizzano la libreria standard Python.

Matplotlib viene utilizzato per la rappresentazione
grafica dei benchmark, mentre pytest viene utilizzato
per la verifica automatica.

---

## Utilizzo

Il progetto espone un'interfaccia unificata
attraverso il comando:

    pqc-subsetsum --help

In alternativa:

    python -m pqc_subsetsum --help

### Comandi disponibili

| Comando | Descrizione |
|---|---|
| demo | Dimostrazione del crittosistema |
| attack | Esecuzione degli attacchi SubsetSum |
| lwe | Dimostrazione Learning With Errors |
| benchmark | Esecuzione della campagna sperimentale |
| plot | Analisi statistica e generazione dei grafici |

### 1. Dimostrazione del crittosistema

    pqc-subsetsum demo --message 10110010 --seed 42

Il comando genera le chiavi, cifra il messaggio
e verifica la correttezza della decifratura.

Esempio di risultato:

    Original message: 10110010
    Ciphertext: 5154
    Recovered message: 10110010
    Correctness: PASS

È possibile generare un messaggio casuale
specificando la dimensione del blocco:

    pqc-subsetsum demo --size 32

### 2. Attacchi SubsetSum

Esecuzione simultanea degli attacchi mediante
programmazione dinamica e backtracking:

    pqc-subsetsum attack --message 10110010 --gap-max 1

Esecuzione del solo attacco DP:

    pqc-subsetsum attack --size 8 --algorithm dp

Esecuzione del solo attacco backtracking:

    pqc-subsetsum attack --size 20 --algorithm backtracking

Configurazione dei limiti computazionali:

    pqc-subsetsum attack --size 32 --max-cells 1000000 --max-nodes 100000

Gli stati restituiti dagli attacchi sono:

| Stato | Descrizione |
|---|---|
| FOUND | Soluzione individuata |
| NO_SOLUTION | Nessuna soluzione esistente |
| LIMIT_REACHED | Limite computazionale raggiunto |

Il raggiungimento di un limite non rappresenta
una prova di sicurezza crittografica.

### 3. Learning With Errors

    pqc-subsetsum lwe

La dimostrazione confronta la risoluzione di
un sistema lineare modulare privo di rumore
con quella di un sistema perturbato.

Risultato dell'istanza dimostrativa:

    Noiseless status: unique
    Noisy status: inconsistent

L'esperimento non implementa un crittosistema
LWE completo, ma illustra l'effetto del rumore
sulla consistenza delle equazioni.

---

## Analisi sperimentale

La campagna sperimentale comprende:

| Parametro | Configurazione |
|---|---|
| Dimensione del blocco | 8-128 bit |
| gap_max | 1, 16, 256 |
| Ripetizioni per configurazione | 3 |
| Seed principale | 42 |
| Esperimenti | 72 |
| Configurazioni | 24 |
| Limite DP | 1.000.000 celle |
| Limite backtracking | 100.000 nodi |

### Risultati principali

| Algoritmo | Completati | Interrotti | Successo |
|---|---:|---:|---:|
| Programmazione dinamica | 10 | 62 | 13,89% |
| Backtracking | 36 | 36 | 50,00% |

La programmazione dinamica raggiunge il limite
computazionale in tutte le istanze sperimentate
a partire da 16 bit.

Il backtracking completa tutte le istanze
fino a 20 bit, mentre raggiunge il limite
di 100.000 nodi in tutte le istanze
a partire da 24 bit.

Questi risultati dipendono dai parametri
e dai limiti sperimentali adottati.

### Crescita del fabbisogno di memoria della DP

![Dimensione della tabella DP](results/plots/04_dp_cells.png)

La dimensione nominale della tabella è

$$
(n+1)(C+1).
$$

Il costo della programmazione dinamica dipende
quindi dal valore numerico del ciphertext,
e non soltanto dalla lunghezza della sua
rappresentazione binaria.

### Complessità del backtracking

![Nodi visitati dal backtracking](results/plots/05_backtracking_nodes.png)

Il backtracking non richiede la costruzione
della tabella bidimensionale utilizzata dalla DP,
ma presenta una crescita esponenziale dello
spazio di ricerca nel caso peggiore.

### Consultazione dei risultati

- [Dataset sperimentale](results/benchmark.csv)
- [Statistiche aggregate](results/summary.csv)
- [Grafici completi](results/plots/)
- [Metodologia sperimentale](docs/benchmarking.md)
- [Discussione dei risultati](docs/report.md)

### Riproduzione della campagna sperimentale

Per generare una nuova campagna senza
sovrascrivere i risultati originali:

    pqc-subsetsum benchmark --output results/reproduced/benchmark.csv

Per elaborare i nuovi risultati:

    pqc-subsetsum plot --input results/reproduced/benchmark.csv --summary results/reproduced/summary.csv --output-dir results/reproduced/plots

Per visualizzare i parametri disponibili:

    pqc-subsetsum benchmark --help
    pqc-subsetsum plot --help

I seed consentono di riprodurre le istanze.
Le misure temporali possono variare in funzione
dell'hardware e delle condizioni di esecuzione.

---

## Verifica della correttezza

Eseguire la suite automatica mediante:

    python -m pytest -q

Risultato della verifica finale:

    327 passed

La suite copre le operazioni crittografiche,
le proprietà algebriche, gli algoritmi di attacco,
la dimostrazione LWE, i benchmark, l'analisi
statistica, la generazione dei grafici e la CLI.

---

## Struttura della repository

    pqc-subsetsum/
    ├── README.md
    ├── pyproject.toml
    ├── requirements-dev.txt
    ├── docs/
    │   ├── roadmap.md
    │   ├── theory.md
    │   ├── architecture.md
    │   ├── complexity-analysis.md
    │   ├── benchmarking.md
    │   └── report.md
    ├── src/
    │   └── pqc_subsetsum/
    │       ├── __init__.py
    │       ├── __main__.py
    │       ├── cli.py
    │       ├── crypto/
    │       │   ├── models.py
    │       │   ├── number_theory.py
    │       │   ├── superincreasing.py
    │       │   ├── keygen.py
    │       │   ├── encryptor.py
    │       │   └── decryptor.py
    │       ├── attacks/
    │       │   ├── models.py
    │       │   ├── dp_attack.py
    │       │   ├── backtrack.py
    │       │   └── lwe_demo.py
    │       └── benchmark/
    │           ├── runner.py
    │           └── plotter.py
    ├── tests/
    └── results/
        ├── benchmark.csv
        ├── summary.csv
        └── plots/

---

## Documentazione

| Documento | Contenuto |
|---|---|
| [Roadmap](docs/roadmap.md) | Pianificazione del progetto |
| [Theory](docs/theory.md) | Fondamenti matematici e crittografici |
| [Architecture](docs/architecture.md) | Progettazione del software |
| [Complexity Analysis](docs/complexity-analysis.md) | Analisi algoritmica |
| [Benchmarking](docs/benchmarking.md) | Metodologia sperimentale |
| [Report](docs/report.md) | Relazione finale |

---

## Stato del progetto

- [x] Formalizzazione teorica.
- [x] Progettazione dell'architettura.
- [x] Implementazione di Gen(), Enc() e Dec().
- [x] Implementazione della programmazione dinamica.
- [x] Implementazione del backtracking.
- [x] Dimostrazione Learning With Errors.
- [x] Analisi delle complessità.
- [x] Campagna sperimentale.
- [x] Analisi statistica e generazione dei grafici.
- [x] Interfaccia a riga di comando.
- [x] Suite automatica di test.
- [x] Relazione finale.

---

## Considerazioni sulla sicurezza

Il progetto distingue la correttezza matematica
di un crittosistema dalla sua sicurezza effettiva.

La variante base di Merkle-Hellman è stata
violata mediante un algoritmo polinomiale
presentato da Adi Shamir nel 1982.

La NP-completezza di SubsetSum e il raggiungimento
dei limiti computazionali degli attacchi
implementati non costituiscono garanzie
di sicurezza classica o quantistica.

I riferimenti scientifici e la discussione
completa sono disponibili nella
[relazione finale](docs/report.md).

---

Progetto universitario realizzato nell'ambito
del corso di Algoritmi Avanzati.
