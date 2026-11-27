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

Un messaggio binario può essere rappresentato come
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

## 2. Sequenze supercrescenti

### 2.1 Definizione

Una sequenza di interi positivi $S=(s_1,\ldots,s_n)$
è detta supercrescente se:

$$
\forall i \in \{2,\ldots,n\}, \quad
s_i > \sum_{j=1}^{i-1} s_j
$$

Questa proprietà identifica una particolare famiglia
di istanze del problema Subset Sum per le quali esiste
un algoritmo risolutivo greedy.

### 2.2 Algoritmo greedy

L'algoritmo considera gli elementi della sequenza
in ordine decrescente.

A ogni iterazione, se l'elemento corrente non supera
il target residuo, viene selezionato e sottratto
da quest'ultimo. In caso contrario, viene scartato.

Pseudocodice:

GREEDY(S, T):
        x = vettore di n zeri
        r = T

        for i = n down to 1:
            if s[i] <= r:
                x[i] = 1
                r = r - s[i]

        if r == 0:
            return x

        return FAILURE


 ### 2.3 Dimostrazione di correttezza

 Siano $r$ il target residuo e $s_i$ il maggiore
elemento ancora disponibile.

Se $r \geq s_i$, per la proprietà di supercrescenza:

$$
\sum_{j=1}^{i-1}s_j < s_i \leq r
$$

Pertanto, nessuna combinazione degli elementi precedenti
può raggiungere il target residuo senza includere $s_i$.
La selezione di tale elemento è dunque necessaria
per ogni eventuale soluzione.

Se invece $r < s_i$, l'inclusione dell'elemento
supererebbe il target residuo. L'elemento deve quindi
essere necessariamente escluso.

Applicando ricorsivamente questo ragionamento,
l'algoritmo determina ogni componente del vettore
soluzione senza necessità di esplorare scelte alternative.

Se al termine dell'algoritmo il target residuo è zero,
il vettore ottenuto è una soluzione valida.
In caso contrario, non esiste alcuna soluzione esatta.

### 2.4 Unicità della soluzione

Poiché a ogni iterazione la scelta di includere
o escludere un elemento è determinata univocamente
dal valore del target residuo, ogni eventuale
soluzione è unica.

La proprietà sarà fondamentale per garantire
la correttezza della decifratura nel crittosistema.

### 2.5 Analisi della complessità

L'algoritmo visita ciascun elemento una sola volta
ed esegue un numero costante di operazioni
aritmetiche per iterazione.

La complessità temporale, in termini di operazioni
aritmetiche, è pertanto:

$$
O(n)
$$

La complessità spaziale è $O(n)$ considerando
il vettore di output, mentre lo spazio ausiliario
necessario è costante.

Il costo effettivo delle operazioni aritmetiche
dipende dalla lunghezza in bit degli interi coinvolti.

### 2.6 Collegamento con Merkle-Hellman

La costruzione del crittosistema di Merkle-Hellman
si basa sulla possibilità di trasformare modularmente
una sequenza supercrescente in una sequenza pubblica
che non possiede necessariamente tale proprietà.

La conoscenza della sequenza privata e dei parametri
della trasformazione consente al destinatario
di ricondurre il problema a un'istanza risolvibile
mediante l'algoritmo greedy.



## Riferimenti bibliografici

- R. M. Karp, *Reducibility Among Combinatorial Problems*, 1972.
- [Caltech - Computational Complexity, Lecture 22](https://users.cms.caltech.edu/~umans/cs21/lec22.pdf).
- R. C. Merkle, M. E. Hellman,
  [Hiding Information and Signatures in Trapdoor Knapsacks](https://ee.stanford.edu/~hellman/publications/30.pdf),
  IEEE Transactions on Information Theory, 1978.

