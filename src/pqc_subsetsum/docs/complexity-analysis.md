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