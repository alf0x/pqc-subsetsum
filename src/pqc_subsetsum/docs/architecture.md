
# Architettura software

## 1. Obiettivi progettuali

L'implementazione del progetto sarà realizzata
in Python mediante un'architettura modulare.

Gli obiettivi principali sono:

- Separazione delle responsabilità.
- Aderenza alla formalizzazione matematica.
- Verificabilità degli algoritmi.
- Riproducibilità degli esperimenti.
- Facilità di estensione e manutenzione.

Il nucleo crittografico utilizzerà esclusivamente
la libreria standard di Python.

## 2. Organizzazione dei moduli

### 2.1 Modulo crypto

Il package crypto contiene l'implementazione
del crittosistema Merkle-Hellman.

| File | Responsabilità |
|------|----------------|
| `models.py` | Strutture dati delle chiavi |
| `number_theory.py` | Algoritmi di teoria dei numeri |
| `superincreasing.py` | Sequenze supercrescenti e greedy |
| `keygen.py` | Generazione delle chiavi |
| `encryptor.py` | Cifratura |
| `decryptor.py` | Decifratura |

### 2.2 Modulo attacks

Il package attacks contiene gli algoritmi
dedicati alla cifranalisi.

| File | Responsabilità |
|------|----------------|
| `dp_attack.py` | Attacco mediante programmazione dinamica |
| `backtrack.py` | Attacco mediante backtracking e potatura |
| `lwe_demo.py` | Esperimenti e confronto con LWE |

Gli algoritmi di attacco riceveranno esclusivamente
informazioni pubbliche, senza utilizzare
la chiave privata del crittosistema.

Il confronto con LWE sarà trattato separatamente
dallo schema Merkle-Hellman.

### 2.3 Modulo benchmark

Il package benchmark è responsabile dell'esecuzione
degli esperimenti, della raccolta delle metriche
e della generazione dei grafici.

| File | Responsabilità |
|------|----------------|
| `runner.py` | Esecuzione degli esperimenti |
| `plotter.py` | Visualizzazione dei risultati |

## 3. Strutture dati

Le chiavi saranno rappresentate mediante dataclass
immutabili e le sequenze mediante tuple di interi.

### 3.1 Chiave pubblica

    PublicKey:
        weights: tuple[int, ...]

La struttura rappresenta il vettore:

$$
pk=P=(p_1,\ldots,p_n)
$$

### 3.2 Chiave privata

    PrivateKey:
        sequence: tuple[int, ...]
        multiplier: int
        modulus: int

La struttura rappresenta la tripla:

$$
sk=(S,W,Q)
$$

### 3.3 Messaggio e ciphertext

Il messaggio sarà rappresentato mediante
una tupla di valori binari:

    BitVector = tuple[int, ...]

Il ciphertext sarà rappresentato mediante
un intero non negativo.

L'utilizzo delle tuple permette di mantenere
immutabili le sequenze e i messaggi.

## 4. Interfacce del crittosistema

Le funzioni Python adotteranno la notazione
introdotta nella formalizzazione matematica,
utilizzando nomi minuscoli secondo
le convenzioni del linguaggio.

### 4.1 Gen

    gen(
        n: int,
        *,
        gap_max: int = 16,
        rng: Random | None = None
    ) -> tuple[PublicKey, PrivateKey]

Genera una coppia di chiavi pubblica e privata
per messaggi di dimensione n.

### 4.2 Enc

    enc(
        pk: PublicKey,
        message: BitVector
    ) -> int

Cifra un vettore binario mediante la chiave pubblica
e restituisce il ciphertext.

### 4.3 Dec

    dec(
        sk: PrivateKey,
        ciphertext: int
    ) -> BitVector | None

Decifra il ciphertext mediante la chiave privata.

Il valore None rappresenta il simbolo di
fallimento della decifratura quando il greedy
non individua una soluzione esatta.

## 5. Politica di generazione delle chiavi

### 5.1 Sequenza supercrescente

La sequenza privata sarà generata incrementalmente.

Definendo:

$$
A_{i-1}=\sum_{j=1}^{i-1}s_j
$$

ogni elemento sarà generato secondo:

$$
s_i=A_{i-1}+\delta_i
$$

dove:

$$
\delta_i\in\{1,\ldots,D\}
$$

Il valore positivo D, rappresentato dal parametro
gap_max, controlla l'intervallo di campionamento.

Per impostazione predefinita:

$$
D=16
$$

Tale valore costituisce una scelta sperimentale,
non un parametro di sicurezza.

La somma degli elementi sarà mantenuta aggiornata
per evitare ripetuti ricalcoli.

### 5.2 Selezione del modulo

Indicando con A la somma degli elementi
della sequenza privata:

$$
A=\sum_{i=1}^{n}s_i
$$

il modulo Q sarà estratto uniformemente
dall'intervallo degli interi:

$$
[A+1,2A]
$$

Questa scelta garantisce la condizione
necessaria per la correttezza dello schema:

$$
Q>A
$$

### 5.3 Selezione del moltiplicatore

Il moltiplicatore W sarà campionato
dall'intervallo:

$$
1\leq W<Q
$$

Il campionamento sarà ripetuto fino a soddisfare:

$$
\gcd(W,Q)=1
$$

### 5.4 Riproducibilità

Per impostazione predefinita sarà utilizzato
random.SystemRandom.

Durante i test e i benchmark sarà possibile
fornire un'istanza di random.Random con seed
prestabilito, al fine di rendere riproducibile
la generazione delle istanze sperimentali.

Il seed e la versione di Python saranno
registrati insieme ai risultati.

## 6. Validazione degli input

Le funzioni dovranno verificare le precondizioni
necessarie per la correttezza degli algoritmi.

In particolare:

- Dimensione del blocco strettamente positiva.
- Parametro gap_max strettamente positivo.
- Validità delle sequenze delle chiavi.
- Rispetto della proprietà di supercrescenza.
- Rispetto dei vincoli su W e Q.
- Compatibilità tra dimensione del messaggio
  e dimensione della chiave.
- Presenza esclusiva di valori binari nel messaggio.
- Ciphertext intero non negativo.

Gli argomenti non conformi al contratto
genereranno eccezioni appropriate.

Il fallimento del greedy sarà invece gestito
mediante il valore None.

Questi controlli non garantiscono
l'autenticità del ciphertext.

## 7. Strategia di testing

I test automatici saranno sviluppati mediante pytest.

### 7.1 Test degli algoritmi matematici

- Calcolo del massimo comune divisore.
- Verifica dell'identità di Bézout.
- Calcolo dell'inverso modulare.
- Gestione dei casi in cui l'inverso non esiste.
- Verifica della proprietà di supercrescenza.
- Correttezza dell'algoritmo greedy.

### 7.2 Test del crittosistema

Saranno verificati:

- Rispetto dei vincoli di generazione delle chiavi.
- Correttezza dell'esempio numerico documentato.
- Cifratura e decifratura di messaggi casuali.
- Cifratura e decifratura del vettore nullo.
- Cifratura e decifratura del vettore di soli uno.
- Gestione degli input non validi.

La proprietà fondamentale da verificare è:

$$
\mathsf{Dec}(sk,\mathsf{Enc}(pk,m))=m
$$

Per blocchi di piccole dimensioni sarà possibile
verificare esaustivamente tutti i messaggi.

Per dimensioni maggiori saranno utilizzati
messaggi campionati e casi limite.

### 7.3 Test degli algoritmi di attacco

Gli algoritmi di cifranalisi saranno verificati
mediante istanze con soluzione nota.

Saranno distinti i seguenti esiti:

- Soluzione trovata.
- Nessuna soluzione esistente.
- Limite computazionale raggiunto.

Il raggiungimento di un limite temporale
o di memoria non sarà interpretato
come prova di inesistenza della soluzione.

## 8. Metriche sperimentali

Durante la fase di benchmarking saranno misurate:

- Tempo di generazione delle chiavi.
- Tempo di cifratura.
- Tempo di decifratura.
- Tempo di esecuzione degli attacchi.
- Numero di nodi visitati dal backtracking.
- Memoria utilizzata dagli algoritmi.
- Dimensione in bit delle chiavi.
- Dimensione in bit del ciphertext.
- Rapporto di espansione del ciphertext.

Gli esperimenti varieranno la dimensione
del blocco e i parametri di generazione.

Saranno stabiliti limiti di tempo e memoria
per evitare l'esecuzione incontrollata
degli algoritmi esponenziali o pseudopolinomiali.

I risultati saranno esportati in formato CSV
e analizzati mediante Matplotlib.

## 9. Ordine di implementazione

1. Strutture dati.
2. Algoritmi di teoria dei numeri.
3. Generazione delle sequenze supercrescenti.
4. Algoritmo greedy.
5. Implementazione di Gen.
6. Implementazione di Enc.
7. Implementazione di Dec.
8. Test di integrazione.
9. Algoritmi di cifranalisi.
10. Suite di benchmarking.


## Interfaccia a riga di comando (CLI)

Il progetto espone un'interfaccia a riga di comando
attraverso il modulo cli.py.

Il file __main__.py costituisce il punto di ingresso
del package Python e consente l'esecuzione mediante:

    python -m pqc_subsetsum

Il comando pqc-subsetsum viene inoltre registrato
attraverso la configurazione project.scripts
del file pyproject.toml.

La CLI supporta i seguenti sottocomandi:

- demo: generazione delle chiavi, cifratura
  e decifratura di un messaggio binario.
- attack: esecuzione degli algoritmi di attacco
  mediante programmazione dinamica e backtracking.
- lwe: dimostrazione del problema Learning With Errors.
- benchmark: esecuzione della campagna sperimentale.
- plot: elaborazione statistica e generazione dei grafici.

L'interfaccia non implementa direttamente
gli algoritmi crittografici o di crittanalisi,
ma delega le operazioni ai moduli specializzati.

Gli attacchi ricevono esclusivamente la chiave
pubblica e il ciphertext. Il messaggio originale
viene utilizzato dal livello di presentazione
soltanto per verificare la correttezza del risultato.

Il codice di uscita 0 indica il corretto completamento
del comando, anche quando un attacco raggiunge
un limite computazionale previsto.

Il codice 1 indica un risultato inatteso
o una violazione della correttezza.

Il codice 2 indica un errore negli argomenti
forniti attraverso la riga di comando.

Le dimostrazioni possono essere riprodotte mediante
la configurazione esplicita del seed.

Il generatore pseudocasuale deterministico viene
utilizzato esclusivamente a scopo didattico.

