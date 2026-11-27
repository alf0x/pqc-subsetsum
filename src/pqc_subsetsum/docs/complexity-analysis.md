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


## 4. Learning With Errors

### 4.1 Definizione del problema

Il problema Learning With Errors (LWE) consiste
nel recuperare un vettore segreto a partire
da osservazioni lineari modulari perturbate.

La formulazione matriciale è:

$$
\mathbf b=A\mathbf s+\mathbf e\pmod q
$$

dove A è una matrice pubblica, s è il vettore
segreto ed e rappresenta il vettore degli errori.

Nel presente esperimento il modulo q è primo.

### 4.2 Sistema in assenza di rumore

Ponendo il vettore degli errori uguale a zero:

$$
\mathbf b=A\mathbf s\pmod q
$$

si ottiene un sistema lineare sul campo
finito $\mathbb Z_q$.

Se il sistema è compatibile e la matrice
ha rango pieno rispetto al numero di incognite,
il segreto può essere determinato univocamente
mediante eliminazione gaussiana.

### 4.3 Introduzione del rumore

Gli errori saranno ottenuti arrotondando
campioni di una distribuzione normale:

$$
e_i=\operatorname{round}(X_i),
\quad X_i\sim\mathcal N(0,\sigma^2)
$$

Questa politica di campionamento costituisce
un'approssimazione didattica e non un campionatore
crittografico certificato.

La presenza di rumore può produrre un sistema
incompatibile oppure condurre a una soluzione
differente dal segreto originale.

### 4.4 Analisi sperimentale

L'esperimento confronterà la risoluzione di
due sistemi costruiti utilizzando la medesima
matrice e il medesimo vettore segreto:

- Sistema privo di rumore.
- Sistema perturbato.

L'eliminazione gaussiana distinguerà tre esiti:

- Soluzione unica.
- Sistema incompatibile.
- Sistema compatibile non determinato univocamente.

Per una matrice di dimensione $m\times n$,
la complessità dell'eliminazione gaussiana
è $O(mn\min(m,n))$ operazioni nel campo.

### 4.5 Limiti dell'esperimento

Il confronto evidenzia gli effetti del rumore
sugli algoritmi risolutivi esatti.

Non costituisce una dimostrazione della sicurezza
di LWE né un'implementazione di ML-KEM.

La sicurezza degli schemi moderni basati su LWE
dipende da precise ipotesi computazionali,
distribuzioni e scelte dei parametri.

### 4.6 Riferimenti

- O. Regev,
  [On Lattices, Learning with Errors, Random Linear Codes, and Cryptography](https://doi.org/10.1145/1060590.1060603),
  STOC, 2005.
- NIST,
  [FIPS 203 - Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://csrc.nist.gov/pubs/fips/203/final),
  2024.

