# Analisi algoritmica della cifranalisi

## 1. Modello di attacco

L'avversario dispone esclusivamente della chiave
pubblica $pk=P$ e del ciphertext $C$.

L'obiettivo consiste nel recuperare un vettore
$m\in\{0,1\}^n$ tale che:

$$
\sum_{i=1}^{n}m_i p_i=C
$$

Il problema corrisponde alla versione di ricerca
del problema Subset Sum.

## 2. Attacco mediante programmazione dinamica

### 2.1 Definizione degli stati

Sia $D(i,t)$ una variabile booleana che indica
se è possibile ottenere una somma pari a $t$
utilizzando un sottoinsieme dei primi $i$
elementi della chiave pubblica.

### 2.2 Casi base

$$
D(0,0)=1
$$

$$
D(0,t)=0 \quad \forall t>0
$$

### 2.3 Relazione di ricorrenza

Per ogni elemento $p_i$ sono possibili due scelte:

- Escludere l'elemento dalla soluzione.
- Includere l'elemento nella soluzione, se compatibile
  con il target corrente.

La relazione di ricorrenza è:

$$
D(i,t)=
\begin{cases}
D(i-1,t) & t<p_i\\
D(i-1,t)\lor D(i-1,t-p_i) & t\geq p_i
\end{cases}
$$

### 2.4 Ricostruzione della soluzione

Se $D(n,C)=0$, non esiste alcuna soluzione.

In caso contrario, si percorre la tabella
in ordine inverso, determinando per ogni elemento
se la soluzione può essere ottenuta senza includerlo.

Se ciò non è possibile, l'elemento deve essere
incluso e il target residuo viene aggiornato.

La procedura permette di ricostruire
un vettore binario compatibile con il ciphertext.

### 2.5 Complessità computazionale

La tabella contiene:

$$
(n+1)(C+1)
$$

celle.

Per un target positivo, la complessità temporale
e spaziale della costruzione della tabella è:

$$
O(nC)
$$

La ricostruzione della soluzione richiede
ulteriori $O(n)$ operazioni.

L'algoritmo è pseudopolinomiale, poiché
la complessità dipende dal valore numerico
del ciphertext, non soltanto dal numero
di bit necessari per rappresentarlo.

### 2.6 Limiti computazionali

Per evitare allocazioni di memoria eccessive,
l'implementazione verifica preventivamente
il numero di celle necessarie.

Se tale valore supera una soglia configurabile,
l'esecuzione viene interrotta prima
dell'allocazione della tabella.

Il raggiungimento del limite non implica
l'inesistenza di una soluzione.

Durante gli esperimenti saranno distinti:

- Soluzione trovata.
- Nessuna soluzione esistente.
- Limite computazionale raggiunto.

## 3. Attacco mediante backtracking

### 3.1 Spazio di ricerca

Il problema Subset Sum può essere rappresentato
mediante un albero binario delle decisioni.

Ogni livello dell'albero corrisponde
a un elemento della chiave pubblica.

I due rami rappresentano rispettivamente
l'inclusione e l'esclusione dell'elemento.

Lo spazio delle possibili soluzioni contiene:

$$
2^n
$$

vettori binari.

### 3.2 Ricerca in profondità

L'algoritmo esplora l'albero mediante
una strategia Depth-First Search (DFS).

Per ogni nodo vengono mantenuti:

- La profondità corrente.
- Il target residuo.
- La decisione relativa all'ultimo elemento.

L'implementazione utilizza uno stack esplicito
per evitare i limiti della ricorsione di Python.

### 3.3 Potatura dei rami

Sia $r$ il target residuo e sia $R_i$
la somma degli elementi ancora disponibili.

Un ramo può essere eliminato quando:

$$
r<0
$$

oppure:

$$
r>R_i
$$

Nel primo caso la somma selezionata
ha già superato il target.

Nel secondo caso, anche includendo tutti
gli elementi rimanenti, non sarebbe
possibile raggiungere il target.

Entrambe le condizioni sono necessarie
per garantire che il ramo possa contenere
una soluzione valida.

### 3.4 Ordinamento dei pesi

Prima della ricerca, gli elementi della chiave
pubblica vengono ordinati in senso decrescente.

Questa scelta euristica può favorire
l'individuazione anticipata delle condizioni
di potatura e delle soluzioni.

Gli indici originali vengono conservati
per ricostruire correttamente il messaggio.

L'ordinamento non modifica la correttezza
dell'algoritmo.

### 3.5 Complessità computazionale

L'ordinamento iniziale richiede
$O(n\log n)$ confronti.

Nel caso peggiore l'albero binario contiene:

$$
2^{n+1}-1
$$

nodi.

La complessità temporale nel modello
a costo aritmetico unitario è pertanto:

$$
O(2^n)
$$

La strategia DFS richiede uno spazio
di $O(n)$ elementi ausiliari, considerando
lo stack, le decisioni e le somme residue.

Il costo effettivo in bit dipende inoltre
dalla dimensione degli interi utilizzati.

### 3.6 Limite computazionale

L'implementazione impone un limite
configurabile sul numero di nodi visitati.

Vengono conteggiati anche i nodi
successivamente eliminati mediante potatura.

Se il limite viene raggiunto prima
del completamento della ricerca,
l'algoritmo restituisce LIMIT_REACHED.

Tale risultato non dimostra
l'inesistenza di una soluzione.
