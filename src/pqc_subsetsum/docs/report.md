
# SubsetSum e crittografia a chiave pubblica

## Implementazione di Merkle-Hellman, analisi algoritmica e confronto con Learning With Errors

**Corso:** Algoritmi Avanzati  
**Autore:** [Nome e cognome]

---

## Abstract

Il presente progetto studia il problema combinatorio
SubsetSum attraverso la formalizzazione e
l'implementazione del crittosistema storico di
Merkle-Hellman.

L'obiettivo consiste nell'analizzare la differenza
tra il costo computazionale delle operazioni
crittografiche legittime e quello degli algoritmi
generici di risoluzione del problema SubsetSum.

Sono stati implementati due approcci crittanalitici:
un algoritmo pseudopolinomiale basato sulla
programmazione dinamica e un algoritmo di
backtracking con tecniche di potatura.

La valutazione sperimentale comprende 72 istanze,
con dimensioni dei blocchi comprese tra 8 e 128 bit
e differenti parametri di generazione.

I risultati evidenziano la rapida crescita delle
risorse richieste dagli attacchi e il costo
relativamente contenuto delle operazioni legittime.

Il progetto comprende inoltre una dimostrazione
del problema Learning With Errors (LWE), finalizzata
a introdurre il ruolo del rumore nella crittografia
basata sui reticoli.

Lo schema implementato ha esclusivamente finalità
didattiche e non costituisce un crittosistema
post-quantistico sicuro.

---

## 1. Introduzione

La crittografia a chiave pubblica utilizza costruzioni
matematiche nelle quali determinate operazioni
risultano efficienti per gli utenti legittimi,
mentre la loro inversione può essere computazionalmente
difficile senza informazioni aggiuntive.

Il crittosistema di Merkle-Hellman, proposto nel
1978 [2], rappresenta uno dei primi tentativi
di utilizzare un problema combinatorio NP-completo
nell'ambito della crittografia a chiave pubblica.

La costruzione si basa sulla trasformazione modulare
di una sequenza super-crescente, per la quale
SubsetSum ammette una soluzione efficiente mediante
un algoritmo greedy.

Il progetto analizza tale costruzione attraverso
gli strumenti teorici e algoritmici del corso:

- Classi di complessità P, NP e NP-completo.
- Algoritmi greedy.
- Programmazione dinamica.
- Complessità pseudopolinomiale.
- Backtracking e potatura.
- Analisi temporale e spaziale.
- Sperimentazione numerica riproducibile.

Il crittosistema viene utilizzato come caso di studio
storico, non come proposta crittografica moderna.

---

## 2. Fondamenti teorici

### 2.1. Il problema SubsetSum

Sia data una sequenza di interi positivi

$$
P=(p_1,p_2,\ldots,p_n)
$$

e un intero non negativo $C$.

Il problema decisionale SubsetSum consiste
nello stabilire se esista un vettore binario

$$
m=(m_1,\ldots,m_n)\in\{0,1\}^n
$$

tale che

$$
\sum_{i=1}^{n}m_i p_i=C.
$$

La versione decisionale del problema è NP-completa [1].

La corrispondente versione di ricerca richiede
di individuare esplicitamente un vettore che
soddisfi l'equazione.

La difficoltà del problema generale non implica
che tutte le sue istanze siano difficili,
né garantisce automaticamente la sicurezza
di un crittosistema costruito a partire da esso.

### 2.2. Sequenze super-crescenti

Una sequenza di interi positivi

$$
S=(s_1,\ldots,s_n)
$$

è detta super-crescente se

$$
s_i>\sum_{j=1}^{i-1}s_j
$$

per ogni indice $i$.

In una sequenza super-crescente, ogni elemento
è maggiore della somma di tutti i precedenti.

Questa proprietà permette di risolvere SubsetSum
mediante un algoritmo greedy che esamina gli
elementi in ordine decrescente.

Se l'elemento corrente non supera il target
residuo, viene incluso nella soluzione e sottratto
dal residuo.

La procedura richiede al più $n$ iterazioni.

L'unicità della rappresentazione segue dal fatto
che il maggiore elemento sul quale due vettori
binari differiscono non può essere compensato
dalla somma degli elementi precedenti.

### 2.3. Complessità pseudopolinomiale

Un algoritmo è pseudopolinomiale quando il suo costo
è polinomiale rispetto ai valori numerici di alcuni
parametri, ma non necessariamente rispetto alla
lunghezza della loro rappresentazione binaria.

Per SubsetSum, la programmazione dinamica ha costo

$$
O(nC).
$$

Poiché il target $C$ richiede un numero di bit
proporzionale a $\log_2 C$, un costo lineare in $C$
può essere esponenziale rispetto alla lunghezza
binaria del target.

Tale distinzione costituisce uno dei principali
obiettivi dell'analisi sperimentale.

---

## 3. Formalizzazione del crittosistema

Il crittosistema viene descritto mediante
la notazione standard

$$
\Pi=(\mathsf{Gen},\mathsf{Enc},\mathsf{Dec}).
$$

### 3.1. Generazione delle chiavi

L'algoritmo

$$
(\mathrm{PK},\mathrm{SK})
\leftarrow\mathsf{Gen}(n)
$$

genera una sequenza super-crescente

$$
S=(s_1,\ldots,s_n).
$$

Viene successivamente selezionato un modulo $Q$
tale che

$$
Q>\sum_{i=1}^{n}s_i.
$$

Viene inoltre scelto un moltiplicatore $W$
che soddisfa

$$
1\leq W<Q
$$

e

$$
\gcd(W,Q)=1.
$$

La chiave pubblica è definita come

$$
\mathrm{PK}=(p_1,\ldots,p_n),
$$

dove

$$
p_i=Ws_i\bmod Q.
$$

La chiave privata è

$$
\mathrm{SK}=(S,W,Q).
$$

### 3.2. Cifratura

Dato un messaggio binario

$$
m=(m_1,\ldots,m_n),
$$

l'algoritmo di cifratura calcola

$$
C=\mathsf{Enc}(\mathrm{PK},m)
=\sum_{i=1}^{n}m_i p_i.
$$

Il ciphertext è un intero non negativo.

La somma non viene ridotta modulo $Q$
durante l'operazione di cifratura.

### 3.3. Decifratura

L'algoritmo di decifratura calcola
l'inverso modulare di $W$:

$$
W^{-1}W\equiv 1\pmod Q.
$$

Successivamente determina

$$
C'=CW^{-1}\bmod Q.
$$

Il messaggio viene ricostruito applicando
l'algoritmo greedy alla sequenza super-crescente
privata e al target $C'$.

### 3.4. Dimostrazione della correttezza

Dalla definizione della chiave pubblica segue che

$$
p_i\equiv Ws_i\pmod Q.
$$

Pertanto,

$$
CW^{-1}
\equiv
\sum_{i=1}^{n}m_i s_i
\pmod Q.
$$

Poiché

$$
0\leq
\sum_{i=1}^{n}m_i s_i
\leq
\sum_{i=1}^{n}s_i
<Q,
$$

la riduzione modulo $Q$ restituisce esattamente
la somma degli elementi privati selezionati:

$$
C'=\sum_{i=1}^{n}m_i s_i.
$$

L'algoritmo greedy ricostruisce univocamente
il vettore binario originale.

Si ottiene quindi la proprietà di correttezza

$$
\mathsf{Dec}
\bigl(\mathrm{SK},
\mathsf{Enc}(\mathrm{PK},m)\bigr)
=m.
$$

La correttezza non implica tuttavia la sicurezza
crittografica della costruzione.

### 3.5. Esempio numerico

Utilizzando il comando

    pqc-subsetsum demo --message 10110010 --seed 42

si ottengono i seguenti parametri:

| Parametro | Valore |
|---|---|
| Sequenza privata | (4, 5, 18, 35, 70, 137, 273, 545) |
| Moltiplicatore W | 477 |
| Modulo Q | 1952 |
| Messaggio | 10110010 |
| Ciphertext | 5154 |

La chiave pubblica risultante è:

    (1908, 433, 778, 1079, 206, 933, 1389, 349)

L'inverso modulare del moltiplicatore è

$$
W^{-1}=1109\pmod{1952}.
$$

Il target privato viene quindi ricostruito come

$$
5154\cdot1109\bmod1952=330.
$$

Dall'identità

$$
330=4+18+35+273
$$

si ricostruisce il messaggio originale:

    10110010

---

## 4. Architettura del software

Il progetto è implementato in Python e organizzato
mediante un'architettura modulare.

| Package | Responsabilità |
|---|---|
| crypto | Generazione delle chiavi, cifratura e decifratura |
| attacks | Algoritmi di risoluzione e dimostrazione LWE |
| benchmark | Misurazione, analisi statistica e grafici |
| cli.py | Interfaccia a riga di comando |
| tests | Verifica automatica della correttezza |
| results | Dati sperimentali e rappresentazioni grafiche |
| docs | Documentazione teorica e progettuale |

La struttura separa la logica crittografica
dagli algoritmi di attacco e dalle procedure
di misurazione.

Gli attacchi ricevono esclusivamente la chiave
pubblica e il ciphertext.

La conoscenza della chiave privata o del plaintext
non viene utilizzata durante la ricerca della soluzione.

Il messaggio originale serve esclusivamente
a verificare la correttezza del risultato
ottenuto dall'attacco.

La suite automatica finale comprende 327 test,
tutti superati.

Ulteriori dettagli progettuali sono disponibili
nel documento [Architecture](architecture.md).

---

## 5. Algoritmi di crittanalisi

### 5.1. Programmazione dinamica

L'algoritmo costruisce una tabella booleana

$$
D[i,t],
$$

dove il valore è vero se esiste un sottoinsieme
dei primi $i$ elementi della chiave pubblica
con somma pari a $t$.

Le condizioni iniziali sono

$$
D[0,0]=\mathrm{true}
$$

e

$$
D[0,t]=\mathrm{false}
$$

per ogni $t>0$.

La relazione di ricorrenza è

$$
D[i,t]=D[i-1,t]
\lor
\bigl(t\geq p_i\land D[i-1,t-p_i]\bigr).
$$

La soluzione esiste se $D[n,C]$ è vero.

Il vettore binario viene ricostruito mediante
una visita a ritroso della tabella.

La dimensione nominale della struttura è

$$
M=(n+1)(C+1).
$$

Nel modello a costo unitario delle operazioni
elementari, le complessità temporale e spaziale
della versione con tabella completa sono

$$
T_{\mathrm{DP}}(n,C)=O(nC)
$$

e

$$
S_{\mathrm{DP}}(n,C)=O(nC).
$$

Prima dell'allocazione, l'implementazione verifica
che il numero di celle non superi il limite
computazionale configurato.

### 5.2. Backtracking

Il secondo attacco esplora lo spazio delle
possibili decisioni di inclusione ed esclusione
degli elementi della chiave pubblica.

L'albero completo contiene al più

$$
2^{n+1}-1
$$

nodi.

L'implementazione utilizza una visita in profondità,
ordinamento dei pesi e tecniche di potatura
basate sul target residuo e sulle somme
degli elementi ancora disponibili.

Un ramo viene abbandonato quando il target
residuo non può essere raggiunto utilizzando
gli elementi non ancora esaminati.

Il numero di nodi esplorati nel caso peggiore
rimane esponenziale:

$$
O(2^n).
$$

La visita in profondità consente di mantenere
una quantità di stati attivi proporzionale
alla profondità dell'albero.

La memoria necessaria alla rappresentazione
dei singoli interi dipende inoltre dalla
loro lunghezza in bit.

### 5.3. Gestione dei limiti computazionali

Entrambi gli attacchi restituiscono uno
dei seguenti stati:

| Stato | Significato |
|---|---|
| FOUND | Soluzione individuata |
| NO_SOLUTION | Nessuna soluzione esistente |
| LIMIT_REACHED | Budget computazionale raggiunto |

La distinzione permette di evitare che
un'interruzione dovuta ai limiti sperimentali
venga interpretata come assenza di soluzione.

### 5.4. Riepilogo delle complessità

| Operazione | Complessità |
|---|---|
| Gen | O(n) operazioni di generazione e trasformazione, oltre alla ricerca di W coprimo |
| Enc | O(n) operazioni aritmetiche |
| Dec | O(n) passi greedy, oltre al calcolo dell'inverso modulare |
| DP | O(nC) operazioni sulla tabella |
| Backtracking | O(2^n) nodi nel caso peggiore |

Le complessità delle operazioni crittografiche
sono espresse in termini di operazioni
aritmetiche, non di operazioni elementari sui bit.

Il costo delle operazioni su interi arbitrariamente
grandi non è necessariamente costante.

Per l'analisi dettagliata si rimanda a
[Complexity Analysis](complexity-analysis.md).

---

## 6. Metodologia sperimentale

La campagna sperimentale è stata eseguita
utilizzando la seguente configurazione.

| Parametro | Valore |
|---|---|
| Sistema operativo | CachyOS Linux x86_64 |
| Kernel | 7.3.4-1-cachyos |
| Python | 3.14.10 |
| Dimensioni dei blocchi | 8, 12, 16, 20, 24, 32, 64, 128 |
| gap_max | 1, 16, 256 |
| Ripetizioni per configurazione | 3 |
| Seed principale | 42 |
| Limite DP | 1.000.000 celle |
| Limite backtracking | 100.000 nodi |

Sono stati prodotti complessivamente

$$
8\cdot3\cdot3=72
$$

esperimenti, suddivisi in 24 configurazioni.

Per ogni istanza sono state raccolte:

- Misure temporali delle operazioni crittografiche.
- Misure temporali degli attacchi.
- Picchi delle allocazioni Python tracciate.
- Celle richieste e allocate dalla DP.
- Nodi visitati dal backtracking.
- Dimensioni binarie delle chiavi.
- Dimensione del ciphertext.
- Rapporto di espansione.
- Densità dell'istanza SubsetSum.
- Esiti degli attacchi.

I tempi sono misurati mediante perf_counter_ns().
La memoria è misurata separatamente mediante
tracemalloc, per ridurre l'interferenza del
tracciamento sulle misure temporali.

I dati vengono aggregati utilizzando mediana,
minimo e massimo.

Gli attacchi completati e quelli interrotti
vengono analizzati separatamente.

Il dataset completo e le statistiche aggregate
sono disponibili nei file:

- [Dati grezzi](../results/benchmark.csv)
- [Statistiche aggregate](../results/summary.csv)

Tutti i 2.136 campi del riepilogo statistico
sono stati verificati rispetto ai dati grezzi,
senza riscontrare discrepanze.

La metodologia completa è descritta nel documento
[Benchmarking](benchmarking.md).

---

## 7. Risultati sperimentali

### 7.1. Operazioni crittografiche

La tabella riporta le mediane dei tempi,
in microsecondi, considerando i nove esperimenti
disponibili per ciascuna dimensione del blocco.

| n | Gen (us) | Enc (us) | Dec (us) |
|---:|---:|---:|---:|
| 8 | 19,384 | 2,686 | 6,031 |
| 12 | 15,637 | 1,901 | 5,238 |
| 16 | 16,516 | 2,136 | 5,906 |
| 20 | 19,619 | 2,211 | 5,747 |
| 24 | 25,448 | 3,686 | 7,432 |
| 32 | 28,643 | 3,469 | 9,266 |
| 64 | 42,624 | 4,713 | 15,078 |
| 128 | 75,898 | 7,397 | 29,050 |

![Tempi delle operazioni crittografiche](../results/plots/01_crypto_times.png)

La cifratura risulta l'operazione meno costosa.

La decifratura presenta un costo aggiuntivo
dovuto all'inversione modulare e alla
ricostruzione greedy.

Tutte le operazioni legittime hanno richiesto
meno di 0,1 millisecondi nelle istanze considerate.

Le misurazioni non consentono tuttavia di
determinare autonomamente la classe di
complessità asintotica degli algoritmi.

### 7.2. Attacco mediante programmazione dinamica

La DP ha completato 10 dei 72 attacchi,
pari al 13,89% degli esperimenti.

| n | gap_max | Successi | Tempo mediano (ms) |
|---:|---:|---:|---:|
| 8 | 1 | 3/3 | 0,325 |
| 8 | 16 | 3/3 | 4,310 |
| 8 | 256 | 1/3 | 38,456 |
| 12 | 1 | 3/3 | 19,103 |

![Confronto tra operazioni legittime e attacco DP](../results/plots/02_dp_times.png)

Per gap_max pari a 1, passando da 8 a 12 bit,
la dimensione mediana della tabella aumenta
da 4.365 a 316.251 celle.

Il numero di celle cresce di circa 72,45 volte,
mentre il tempo mediano aumenta di circa
58,72 volte.

A partire da 16 bit, nessuna istanza viene
risolta mediante DP entro il limite configurato.

#### Crescita della tabella

| n | Gap 1 | Gap 16 | Gap 256 |
|---:|---:|---:|---:|
| 8 | 4,37e3 | 5,16e4 | 1,30e6 |
| 12 | 3,16e5 | 2,05e6 | 2,70e7 |
| 16 | 7,99e6 | 5,74e7 | 5,41e8 |
| 24 | 4,58e9 | 3,66e10 | 4,29e11 |
| 32 | 1,46e12 | 1,79e13 | 1,00e14 |
| 64 | 3,15e22 | 1,95e23 | 5,57e24 |
| 128 | 2,62e42 | 1,32e43 | 2,55e44 |

I valori rappresentano il numero mediano
di celle nominalmente richieste.

![Dimensione della tabella DP](../results/plots/04_dp_cells.png)

Nel generatore implementato, indicando con
$A_i$ la somma cumulativa della sequenza privata,
si ha

$$
A_i=2A_{i-1}+g_i,
$$

dove

$$
1\leq g_i\leq\mathrm{gap\_max}.
$$

Da tale relazione segue

$$
2^n-1
\leq A_n
\leq\mathrm{gap\_max}(2^n-1).
$$

La crescita numerica degli elementi della
sequenza influenza i moduli e i pesi pubblici.

I risultati sperimentali evidenziano quindi
il comportamento pseudopolinomiale della DP,
che dipende dal valore numerico del target
e non soltanto dalla dimensione del blocco.

### 7.3. Attacco mediante backtracking

Il backtracking ha completato 36 attacchi,
pari al 50% degli esperimenti.

Tutte le istanze fino a 20 bit sono state risolte.

A partire da 24 bit, tutti gli attacchi
raggiungono il limite di 100.000 nodi.

| n | Gap 1 | Gap 16 | Gap 256 |
|---:|---:|---:|---:|
| 8 | 22 | 23 | 33 |
| 12 | 64 | 284 | 326 |
| 16 | 1.854 | 2.522 | 1.966 |
| 20 | 35.169 | 77.456 | 34.776 |

La tabella mostra il numero mediano di nodi
visitati negli attacchi completati.

![Nodi visitati dal backtracking](../results/plots/05_backtracking_nodes.png)

Per gap_max pari a 1, passando da 8 a 20 bit,
il numero mediano di nodi visitati aumenta
di circa 1.599 volte.

I risultati evidenziano inoltre
una significativa variabilità tra le istanze.

Per n pari a 20 e gap_max pari a 256,
i tre esperimenti richiedono rispettivamente
3.520, 82.096 e 34.776 nodi.

L'efficacia delle potature dipende dunque
anche dalla struttura della particolare istanza.

![Tempi del backtracking](../results/plots/03_backtracking_times.png)

La stabilizzazione del tempo degli attacchi
interrotti intorno agli 11-12 millisecondi
è conseguenza del limite di 100.000 nodi,
non di una riduzione della complessità
asintotica del backtracking.

### 7.4. Confronto degli esiti

| Attacco | Completati | Interrotti |
|---|---:|---:|
| DP | 10 | 62 |
| Backtracking | 36 | 36 |

![Percentuali di successo](../results/plots/08_attack_success.png)

Il backtracking riesce a risolvere più istanze
entro i budget sperimentali adottati.

Tale osservazione non implica una superiorità
universale del backtracking rispetto
alla programmazione dinamica.

I due approcci dipendono da parametri
differenti: il target numerico per la DP
e lo spazio di ricerca per il backtracking.

### 7.5. Analisi della memoria

| Indicatore | DP | Backtracking |
|---|---:|---:|
| Picco massimo, attacchi completati | 699,93 KiB | 2,02 KiB |
| Picco massimo, attacchi interrotti | 112 byte | 11,91 KiB |

![Picco delle allocazioni Python](../results/plots/09_attack_memory.png)

La DP richiede una struttura esplicita
che cresce con il valore del target.

Il backtracking evita la costruzione
della tabella bidimensionale e mantiene
una quantità di stati attivi molto inferiore.

Il basso consumo di memoria della DP
nelle esecuzioni interrotte dipende dalla
verifica preventiva del numero di celle.

### 7.6. Dimensione delle chiavi

Per gap_max pari a 1 si osservano le
seguenti dimensioni mediane.

| n | Chiave pubblica (bit) | Chiave privata (bit) |
|---:|---:|---:|
| 8 | 62 | 53 |
| 16 | 252 | 170 |
| 32 | 999 | 594 |
| 64 | 4.086 | 2.209 |
| 128 | 16.363 | 8.514 |

![Dimensione delle chiavi](../results/plots/06_key_sizes.png)

La crescita osservata è coerente con
un costo di rappresentazione quadratico
rispetto alla dimensione del blocco,
a gap_max fissato.

Infatti, la chiave pubblica contiene n interi
di lunghezza al più proporzionale a n bit.

Per la sequenza privata con gap_max pari a 1,
la somma delle lunghezze binarie è

$$
\sum_{i=1}^{n}i=\frac{n(n+1)}{2}.
$$

Le dimensioni considerate non comprendono
i costi della serializzazione.

### 7.7. Espansione del ciphertext

Il rapporto di espansione è definito come

$$
\rho=\frac{\ell(C)}{n},
$$

dove $\ell(C)$ indica la lunghezza binaria
del ciphertext.

| n | Gap 1 | Gap 16 | Gap 256 |
|---:|---:|---:|---:|
| 8 | 1,125 | 1,625 | 2,250 |
| 32 | 1,125 | 1,219 | 1,313 |
| 64 | 1,078 | 1,125 | 1,203 |
| 128 | 1,047 | 1,070 | 1,102 |

![Rapporto di espansione](../results/plots/07_ciphertext_expansion.png)

L'overhead relativo tende a diminuire
all'aumentare della dimensione del blocco.

Per gap_max pari a 256, il rapporto mediano
passa da 2,25 a 8 bit a circa 1,102
a 128 bit.

### 7.8. Densità delle istanze

La densità di un'istanza SubsetSum
viene definita come

$$
d=\frac{n}{\log_2(\max_i p_i)}.
$$

| n | Gap 1 | Gap 16 | Gap 256 |
|---:|---:|---:|---:|
| 8 | 0,970 | 0,695 | 0,512 |
| 32 | 0,980 | 0,886 | 0,823 |
| 128 | 0,994 | 0,974 | 0,945 |

L'aumento di gap_max produce pesi numericamente
più grandi e generalmente una riduzione
della densità nelle istanze osservate.

La densità costituisce un parametro rilevante
anche nello studio di algoritmi di risoluzione
basati sulla riduzione dei reticoli [5].

---

## 8. Learning With Errors e reticoli

### 8.1. Definizione del problema LWE

Learning With Errors (LWE) è un problema
di apprendimento introdotto da Regev [6]
e utilizzato nella costruzione di primitive
crittografiche basate sui reticoli.

Consideriamo un vettore segreto

$$
s\in\mathbb{Z}_q^n
$$

e una matrice

$$
A\in\mathbb{Z}_q^{r\times n}.
$$

Le osservazioni sono definite come

$$
b=As+e\pmod q,
$$

dove $e$ rappresenta un vettore di errori.

In assenza di rumore, il problema corrisponde
alla risoluzione di un sistema lineare modulare.

L'introduzione degli errori impedisce
in generale di trattare le osservazioni
come uguaglianze esatte.

### 8.2. Dimostrazione sperimentale

Il progetto comprende una dimostrazione
con quattro componenti del segreto,
sedici osservazioni e modulo primo 257.

Utilizzando il comando

    pqc-subsetsum lwe

si ottiene:

| Sistema | Esito |
|---|---|
| Privo di rumore | UNIQUE |
| Perturbato dal rumore | INCONSISTENT |

Il segreto originale è

    (57, 12, 140, 125)

e viene ricostruito correttamente nel caso
privo di rumore.

Nel caso perturbato, la risoluzione esatta
del sistema non produce una soluzione.

Questo risultato illustra l'effetto del rumore
sulla consistenza delle equazioni.

Non dimostra la difficoltà computazionale
di LWE in generale e non costituisce
un benchmark di un crittosistema LWE completo.

### 8.3. Collegamento con la riduzione dei reticoli

L'algoritmo LLL, introdotto da Lenstra,
Lenstra e Lovasz [4], consente di ridurre
una base di un reticolo in tempo polinomiale.

Tecniche di embedding e riduzione dei reticoli
possono essere utilizzate per affrontare
determinate classi di istanze SubsetSum,
in particolare istanze a bassa densità [5].

LLL non garantisce tuttavia la risoluzione
esatta di ogni istanza del problema del vettore
più corto o di SubsetSum.

Nel progetto tale collegamento viene
analizzato esclusivamente a livello teorico.

---

## 9. Valutazione critica della sicurezza

Il crittosistema di Merkle-Hellman costituisce
un importante esempio storico, ma non è
considerato crittograficamente sicuro.

Shamir ha presentato nel 1982 un algoritmo
a tempo polinomiale per violare la variante
base dello schema [3].

La NP-completezza di SubsetSum riguarda
la difficoltà delle istanze generali nel
caso peggiore e non garantisce la difficoltà
delle particolari istanze generate dal cifrario.

Inoltre, la cifratura implementata è deterministica.

Un osservatore in possesso della chiave pubblica
può cifrare messaggi candidati e confrontare
i risultati con il ciphertext osservato,
compromettendo la sicurezza semantica dello schema.

Il raggiungimento dei limiti impostati per
DP e backtracking non rappresenta pertanto
una prova di sicurezza classica o quantistica.

Il numero di bit del blocco non deve essere
interpretato come livello di sicurezza
crittografica.

Il progetto distingue esplicitamente
la correttezza algebrica, la difficoltà
di specifici algoritmi di attacco
e la sicurezza crittografica complessiva.

---

## 10. Riproducibilità e limiti sperimentali

L'intera campagna sperimentale è riproducibile
mediante il comando

    pqc-subsetsum benchmark

La generazione delle statistiche e dei grafici
può essere ripetuta mediante

    pqc-subsetsum plot

La correttezza del software può essere
verificata mediante

    python -m pytest -q

L'utilizzo di seed deterministici permette
di riprodurre le istanze, ma non implica
l'uguaglianza delle misure temporali.

I principali limiti sperimentali sono:

- Numero ridotto di ripetizioni per configurazione.
- Sensibilità dei tempi al rumore del sistema.
- Assenza di misure della memoria residente totale.
- Mancata registrazione del modello CPU e della RAM.
- Limiti computazionali imposti agli attacchi.
- Assenza di implementazioni degli attacchi
  specializzati contro Merkle-Hellman e LLL.

Le statistiche ottenute hanno carattere
descrittivo e non costituiscono una prova
formale delle complessità asintotiche.

---

## 11. Conclusioni

Il progetto ha consentito di analizzare
un problema combinatorio classico attraverso
una concreta applicazione crittografica.

La formalizzazione del crittosistema
ha evidenziato come una proprietà strutturale
delle istanze, rappresentata dalla sequenza
super-crescente, permetta una soluzione
efficiente mediante un algoritmo greedy.

L'analisi della programmazione dinamica
ha mostrato il significato pratico
della complessità pseudopolinomiale.

L'analisi del backtracking ha evidenziato
la crescita dello spazio di ricerca
e l'influenza delle tecniche di potatura.

I 72 esperimenti hanno permesso di confrontare
tempi, memoria, dimensioni delle chiavi
e caratteristiche matematiche delle istanze.

La dimostrazione LWE ha introdotto
il ruolo del rumore nella crittografia
basata sui reticoli.

La discussione critica ha chiarito che
la difficoltà di un problema NP-completo
e il fallimento di specifici algoritmi
di risoluzione non sono sufficienti
a garantire la sicurezza di un crittosistema.

Il principale risultato consiste quindi
nell'integrazione tra formalizzazione matematica,
progettazione algoritmica, implementazione
software e analisi sperimentale riproducibile.

---

## Bibliografia

1. R. M. Karp, *Reducibility Among Combinatorial
   Problems*, Complexity of Computer Computations,
   1972.
   [Testo originale](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf).

2. R. C. Merkle, M. E. Hellman,
   *Hiding Information and Signatures in Trapdoor
   Knapsacks*, IEEE Transactions on Information
   Theory, 24(5), pp. 525-530, 1978.
   [DOI](https://doi.org/10.1109/TIT.1978.1055927).

3. A. Shamir, *A Polynomial Time Algorithm for
   Breaking the Basic Merkle-Hellman Cryptosystem*,
   23rd Annual Symposium on Foundations of
   Computer Science, 1982.
   [DOI](https://doi.org/10.1109/SFCS.1982.5).

4. A. K. Lenstra, H. W. Lenstra Jr., L. Lovasz,
   *Factoring Polynomials with Rational Coefficients*,
   Mathematische Annalen, 261, pp. 515-534, 1982.
   [Testo originale](https://pub.math.leidenuniv.nl/~lenstrahw/PUBLICATIONS/1982f/art.pdf).

5. J. C. Lagarias, A. M. Odlyzko,
   *Solving Low-Density Subset Sum Problems*,
   Journal of the ACM, 32(1), pp. 229-246, 1985.
   [Testo originale](https://web.stevens.edu/algebraic/Files/SubsetSum/p229-lagarias.pdf).

6. O. Regev, *On Lattices, Learning with Errors,
   Random Linear Codes, and Cryptography*,
   Journal of the ACM, 56(6), 2009.
   [Testo originale](https://cims.nyu.edu/~regev/papers/qcrypto.pdf).
