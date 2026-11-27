# Fondamenti Teorici

## 1. Il problema Subset Sum

### 1.1 Definizione formale

Siano $A=(a_1,\ldots,a_n)$ una sequenza di interi positivi e $T$ un intero non negativo. Il problema Subset Sum consiste nel determinare se esiste un vettore binario $x \in \{0,1\}^n$ tale che:

$$
\sum_{i=1}^{n} a_i x_i = T
$$

Ogni componente del vettore indica se il corrispondente elemento della sequenza appartiene alla soluzione.

### 1.2 Versione decisionale e versione di ricerca

La versione decisionale determina l'esistenza di una
soluzione, mentre la versione di ricerca restituisce
un vettore binario che soddisfa il vincolo.

Nel contesto crittografico, la versione di ricerca
è particolarmente rilevante, poiché corrisponde
al recupero dei bit del messaggio originale.

### 1.3 Complessità computazionale

Il problema decisionale Subset Sum è NP-completo.

L'appartenenza alla classe NP deriva dalla possibilità
di verificare in tempo polinomiale un certificato,
rappresentato da un vettore binario candidato.

La proprietà di NP-hardness può essere dimostrata
mediante una riduzione polinomiale:

$$
3SAT \leq_p SubsetSum
$$

La NP-completezza riguarda la difficoltà del problema
nel caso peggiore e non implica necessariamente
che ogni sua istanza sia difficile da risolvere.

### 1.4 Dimensione dell'input

Considerando una rappresentazione binaria degli interi,
la dimensione dell'input dipende sia dal numero di elementi
sia dal numero di bit necessari a rappresentarli.

Indicando con $L$ la lunghezza dell'input:

$$
L = \Theta \left(
n + \sum_{i=1}^{n} \log_2(a_i+1)
+ \log_2(T+1)
\right)
$$

La dimensione dell'input deve quindi essere distinta
dal valore numerico degli interi che lo compongono.

### 1.5 Algoritmi risolutivi

Due approcci classici per affrontare Subset Sum sono:

- Programmazione dinamica
- Backtracking

La programmazione dinamica ammette un algoritmo con complessità temporale:

$$
O(nT)
$$

Tale complessità è pseudopolinomiale, poiché dipende
dal valore numerico del target $T$, anziché dalla
sola lunghezza della sua rappresentazione binaria.

Il backtracking esplora invece uno spazio di ricerca
costituito da $2^n$ possibili vettori binari.

Nel caso peggiore, il numero di nodi visitati cresce
esponenzialmente rispetto al numero di elementi.

### 1.6 Collegamento con la crittografia

Un messaggiobinario può essere rappresentato come
un vettore $m \in \{0,1\}^n$.

Data una sequenza pubblica $P=(p_1,\ldots,p_n)$,
la cifratura può essere espressa come:

$$
C = \sum_{i=1}^{n} m_i p_i
$$

Il recupero di un vettore compatibile con il testo
cifrato corrisponde a un problema di ricerca Subset Sum.

Tuttavia, la NP-completezza del problema generale
non costituisce una dimostrazione della sicurezza
di un crittosistema basato su particolari istanze.

