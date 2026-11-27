
# Metodologia sperimentale

## 1. Obiettivi

La campagna sperimentale ha l'obiettivo di valutare
il comportamento computazionale del crittosistema
di Merkle-Hellman e degli algoritmi di risoluzione
del problema SubsetSum implementati nel progetto.

L'analisi confronta le prestazioni delle operazioni
crittografiche legittime con quelle degli attacchi
basati sulla programmazione dinamica e sul backtracking.

## 2. Configurazione degli esperimenti

La campagna sperimentale iniziale considera:

- Dimensione del blocco: 8, 12, 16, 20, 24,
  32, 64 e 128 bit.
- Valori di gap_max: 1, 16 e 256.
- Tre ripetizioni per ogni combinazione.
- Seed principale: 42.
- Limite DP: 1.000.000 di celle.
- Limite backtracking: 100.000 nodi.

Complessivamente vengono generati 72 esperimenti.

I limiti computazionali sono configurabili e hanno
lo scopo di evitare un consumo eccessivo di risorse.

## 3. Metriche sperimentali

Per ogni istanza vengono registrate le seguenti metriche:

- Tempo di generazione delle chiavi.
- Tempo di cifratura.
- Tempo di decifratura.
- Tempo di esecuzione degli attacchi.
- Picco di memoria allocata da Python.
- Numero nominale di celle richieste dalla DP.
- Numero di celle effettivamente allocate.
- Numero di nodi visitati dal backtracking.
- Dimensione delle chiavi in bit.
- Dimensione del ciphertext in bit.
- Rapporto di espansione del ciphertext.
- Densità dell'istanza SubsetSum.
- Esito degli attacchi.

Le dimensioni delle chiavi rappresentano la somma
delle lunghezze binarie degli interi che le compongono,
senza considerare i costi di serializzazione.

## 4. Misurazione del tempo e della memoria

Il tempo di esecuzione viene misurato in nanosecondi
mediante la funzione perf_counter_ns().

Il picco di memoria viene misurato in byte utilizzando
il modulo tracemalloc della libreria standard Python.

Le due misurazioni vengono effettuate in esecuzioni
separate sugli stessi input, per ridurre l'interferenza
del tracciamento della memoria sulle misure temporali.

Il picco registrato riguarda le allocazioni Python
tracciate durante l'operazione, non la memoria totale
residente del processo.

## 5. Riproducibilità

Il runner utilizza un generatore pseudocasuale
inizializzato mediante un seed configurabile.

Per ogni esperimento viene generato e registrato
un seed indipendente, utilizzato per la generazione
delle chiavi e del messaggio.

Vengono inoltre registrati la versione di Python
e le informazioni sulla piattaforma di esecuzione.

La riproducibilità degli input non implica
l'uguaglianza delle misure temporali.

## 6. Interpretazione degli attacchi

Gli attacchi possono terminare con tre esiti:

- FOUND: soluzione individuata.
- NO_SOLUTION: nessuna soluzione esistente.
- LIMIT_REACHED: limite computazionale raggiunto.

Un attacco interrotto per il raggiungimento di un
limite non costituisce una prova di sicurezza.

Il relativo tempo di esecuzione rappresenta
la durata dell'esecuzione interrotta, non il tempo
necessario per risolvere completamente l'istanza.

Le analisi statistiche devono distinguere
gli attacchi completati da quelli interrotti.

## 7. Esportazione dei risultati

I risultati sperimentali vengono esportati
nel file results/benchmark.csv.

Ogni riga rappresenta un singolo esperimento.

Tale dataset costituisce la base per la successiva
generazione dei grafici e per l'analisi statistica.

## 8. Limiti della valutazione

Le misurazioni dipendono dall'implementazione,
dall'hardware, dal sistema operativo e dalle
condizioni di esecuzione.

I risultati descrivono esclusivamente il comportamento
degli algoritmi implementati.

Non dimostrano la sicurezza crittografica dello
schema di Merkle-Hellman, né la sua resistenza
ad attacchi classici o quantistici.


## 9. Analisi statistica dei risultati

Gli esperimenti vengono raggruppati in funzione
della dimensione del blocco n e del parametro gap_max.

Per ogni configurazione vengono calcolati:

- Mediana delle osservazioni.
- Valore minimo.
- Valore massimo.
- Numero di attacchi completati.
- Numero di attacchi interrotti.
- Percentuale di successo degli attacchi.

Le statistiche degli attacchi completati e di quelli
interrotti vengono mantenute separate.

L'intervallo minimo-massimo descrive la dispersione
delle osservazioni disponibili, ma non rappresenta
un intervallo di confidenza statistico.

## 10. Rappresentazione grafica

Il modulo plotter.py genera automaticamente
i grafici sperimentali mediante Matplotlib.

I risultati vengono rappresentati mediante
pannelli distinti per ciascun valore di gap_max.

Le curve riportano le mediane delle osservazioni,
mentre le barre verticali indicano i valori
minimi e massimi osservati.

Le misure temporali sono rappresentate in millisecondi
e le misure di memoria in kibibyte (KiB).

Vengono utilizzate scale logaritmiche per confrontare
quantità caratterizzate da ordini di grandezza
significativamente differenti.

Per le metriche che includono valori nulli viene
utilizzata, quando necessario, una scala
logaritmica simmetrica con una regione lineare
in prossimità dello zero.

Gli attacchi completati e interrotti vengono
rappresentati mediante serie grafiche distinte.

## 11. Artefatti sperimentali

La campagna sperimentale produce:

- results/benchmark.csv: dati sperimentali grezzi.
- results/summary.csv: statistiche aggregate.
- results/plots/: grafici sperimentali.

La separazione tra dati grezzi, elaborazione e
rappresentazione grafica consente di ripetere
l'analisi senza eseguire nuovamente i benchmark.


## 12. Esecuzione tramite la CLI generale

La campagna sperimentale può essere avviata
mediante il comando:

    pqc-subsetsum benchmark

La successiva analisi statistica e grafica
può essere eseguita mediante:

    pqc-subsetsum plot

Entrambi i comandi delegano la definizione
e la validazione degli argomenti ai rispettivi
moduli runner.py e plotter.py.

Per consultare i parametri disponibili:

    pqc-subsetsum benchmark --help
    pqc-subsetsum plot --help

Rimane inoltre possibile eseguire direttamente
i singoli moduli Python.

L'introduzione della CLI non modifica
la metodologia sperimentale, gli algoritmi
o il formato dei risultati.


