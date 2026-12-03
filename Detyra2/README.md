# Detyra 2 — Inteligjenca Artificiale

[Përmbledhja e detyrave](../README.md) · [Detyra 1](../Detyra1/README.md)

Zgjidhjet për [detyrën semestrale](https://github.com/adrianymeri/Artificial-Intelligence-2026/blob/main/Detyra2.md) përdorin Python 3.10+. Ekzekuto komandat nga rrënja e repos. Vetëm opsioni `--solve` te SAT kërkon paketën `python-sat`.

## 1. Blocked N-Queens me A*

```sh
python3 Detyra2/blocked_queens/blocked_queens.py
python3 Detyra2/blocked_queens/blocked_queens.py Detyra2/blocked_queens/example_8.lp
```

Gjendja ruan kolonën e mbretëreshës për secilin rresht të plotësuar. Çdo veprim vendos një mbretëreshë në rreshtin pasues, në një katror të lirë që nuk sulmohet nga mbretëreshat e vendosura. Me kosto njësi, `g(s) = k` kur janë vendosur `k` mbretëresha. A* përdor `f(s) = g(s) + h(s)` dhe zgjedh gjendjen më të thellë kur prioritetet janë të barabarta.

| Heuristika | Vlera | Gjendje të zgjeruara, shembulli 8×8 |
| --- | --- | ---: |
| `remaining` | `n − k` | 34 |
| `forward` | ∞ nëse ndonjë rresht i mbetur ka domen të zbrazët, përndryshe `n − k` | 16 |
| `matching` | ∞ nëse çiftëzimi rresht–kolonë nuk mbulon çdo rresht të mbetur, përndryshe `n − k` | 12 |

**Lidhja me SAT.** Te ulja e mysafirëve, secili person duhet të marrë një vend dhe tavolinat kanë kapacitete të kufizuara. E njëjta ide jep një relaksim për Queens. Secili rresht i mbetur duhet të marrë një kolonë nga domeni i vet dhe secila kolonë mund të përdoret vetëm një herë. Domenet respektojnë katrorët e bllokuar dhe sulmet nga mbretëreshat tashmë të vendosura. Relaksimi heq konfliktet diagonale **midis mbretëreshave që ende s’janë vendosur**. Për shembull, dy rreshta me domenin `{1}` kalojnë kontrollin e domeneve individuale, por një kolonë me kapacitet 1 s’mund t’i mbulojë të dy.

**Pranueshmëria.** Çdo zgjidhje e plotë jep një çiftëzim që mbulon rreshtat e mbetur. Nëse ai nuk ekziston, kostoja e përfundimit është ∞ dhe dega mund të ndërpritet. Kur gjendja ka zgjidhje, duhen saktësisht `n − k` vendosje. Prandaj vlera e heuristikës së propozuar nuk e tejkalon koston e vërtetë. Vlerat e fundme të `f` janë të gjitha `n`, kështu që ndryshimi i matur vjen nga degët që heuristikat zbulojnë si të pamundura.

Formati `num`, `block` dhe `queen` ndjek [benchmark-un e KU Leuven](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml). Përdor `--heuristic matching` për një variant të vetëm ose `--max-expanded N` për ta kufizuar kërkimin.

## 2. Ulja e 100 mysafirëve me SAT

```sh
python3 Detyra2/sat_seating/seating.py --cnf /tmp/seating.cnf
python3 -m venv .venv
.venv/bin/python -m pip install python-sat
.venv/bin/python Detyra2/sat_seating/seating.py --solve
```

Le të jetë $x_{i,t}$ e vërtetë kur mysafiri $i$ ulet te tavolina $t$. Formula është konjunksioni i kushteve të mëposhtme.

| Kushti | Formula |
| --- | --- |
| Secili mysafir ulet diku | $\bigvee_{t=1}^{10}x_{i,t}$ për çdo $i$ |
| Secili mysafir ulet më së shumti një herë | $\neg x_{i,t}\lor\neg x_{i,u}$ për çdo $i$ dhe $t<u$ |
| Kapaciteti | $\sum_i x_{i,t}\leq 10$ për çdo $t$ |
| Balancimi gjinor | $\sum_{i \in F}x_{i,t}\leq 6$ dhe $\sum_{i \in M}x_{i,t}\leq 6$ për çdo $t$ |
| Çifti $(i,j)$ që duhet të ndahet | $\neg x_{i,t}\lor\neg x_{j,t}$ për çdo $t$ |
| Çifti $(i,j)$ që duhet të ulet bashkë | $(\neg x_{i,t}\lor x_{j,t})\land(\neg x_{j,t}\lor x_{i,t})$ për çdo $t$ |

Me 100 mysafirë të vendosur dhe 100 ulëse në total, kapaciteti maksimal e detyron secilën tavolinë të ketë 10 persona. Modeli përdor dy kategori gjinore dhe zbaton kufirin ±3 për secilën tavolinë. Me 10 persona dallimi është çift, ndaj kombinimet e lejuara janë 4–6, 5–5 dhe 6–4.

Për secilin kusht kardinaliteti $\sum_i y_i \leq K$, variabla ndihmëse $q_{i,j}$ thotë se të paktën $j$ nga $i$ literalet e para janë të vërteta. Vendosim $q_{i,0}=\top$ dhe $q_{0,j}=\bot$ për $j>0$. Për $1\le j\le K+1$ përdorim

$$q_{i,j}\leftrightarrow q_{i-1,j}\lor (y_i\land q_{i-1,j-1}).$$

Për $q=q_{i,j}$, $a=q_{i-1,j}$, $b=q_{i-1,j-1}$ dhe $y=y_i$, katër klauzolat janë $(\neg a\lor q)$, $(\neg y\lor\neg b\lor q)$, $(\neg q\lor a\lor y)$ dhe $(\neg q\lor a\lor b)$. Klauzola njësi $\neg q_{m,K+1}$ zbaton kufirin për listën me $m$ literale. Kështu formula e eksportuar përbëhet vetëm nga klauzola CNF.

[Shembulli](sat_seating/example.json) përmban 100 etiketa `F`/`M` sipas rendit të mysafirëve dhe dy lista çiftesh me indekse 1–100, `apart` dhe `together`. Ai gjeneron 19 001 variabla dhe 77 101 klauzola. MiniSat gjen një model që verifikohet pas dekodimit. Mund të kalosh një skedar JSON tjetër si argument. [Dokumentacioni i PySAT](https://pysathq.github.io/docs/html/api/solvers.html)

## 3. Killer Sudoku me CSP

```sh
python3 Detyra2/killer_sudoku/killer_sudoku.py --check-unique
```

Modeli ka 81 variabla me domene `1..9`. Rreshtat, kolonat dhe blloqet 3×3 kanë kufizimin `AllDifferent`. Çdo kafaz ka gjithashtu `AllDifferent` dhe shuma e qelizave duhet të jetë sa objektivi i tij. Nga secili domen i kafazit hiqen vlerat që nuk kanë asnjë kombinim mbështetës me shumën e kërkuar dhe shifra të ndryshme. Kur propagimi arrin pikën fikse, backtracking zgjedh qelizën me domenin më të vogël dhe provon vlerat e mbetura.

[Shembulli](killer_sudoku/example.json) ka një zgjidhje unike dhe kontrolli i saj eksploron 11 gjendje. Për një rast tjetër, kalo një skedar JSON me `cages`. Çdo kafaz përmban `sum` dhe `cells` në formën `[rreshti, kolona]`, me indekse 1–9. Fusha opsionale `givens` pranon treshe `[rreshti, kolona, vlera]`. [Rregullat e Killer Sudoku](https://sudoku.com/killer)

## 4. Torso Decompositions me kërkim lokal

```sh
python3 Detyra2/torso/torso.py --exhaustive
python3 Detyra2/torso/esa_trial.py --steps 3000 --seed 42 --algorithm hill --output /tmp/hill.json
python3 Detyra2/torso/esa_trial.py --steps 3000 --seed 42 --algorithm anneal --output /tmp/anneal.json
```

Për kërkim pa afat në grafin e ESA-së, nis skriptin pa `--steps` dhe `--seconds`.

```sh
python3 Detyra2/torso/esa_trial.py --seed 42 --algorithm hill --output /tmp/torso-best.json
```

Skripti raporton progres çdo pesë sekonda. Shtyp `Ctrl+C` për ta ndalur dhe për t’i ruajtur zgjidhjet më të mira të gjetura në skedarin e zgjedhur me `--output`.

Çdo zgjidhje ka një permutim të nyjave dhe një prag `t`. Në eliminim, fqinjët aktivë të nyjës formojnë klikë para se nyja të hiqet. Pas `t` eliminimeve, torso ka `n − t` nyja dhe gjerësia e raportuar është maksimumi i shkallëve të eliminimit prej atij hapi deri në fund, për renditjen e dhënë. Objektivat për minimizim janë `(gjerësia, t)`. Një kalim nëpër renditje jep profilin për të gjitha pragjet.

Hill climbing dhe simulated annealing nisen nga e njëjta renditje greedy `min-degree`. Fqinjësia ndërron dy pozicione, zakonisht ngjitur. Hill climbing pranon vetëm përmirësimet e hypervolume-it të profilit. Simulated annealing mund të pranojë edhe lëvizje të barabarta ose më të dobëta, me probabilitet që bie kur ulet temperatura për lëvizjet më të dobëta. Arkivi ruan renditjen më të mirë të parë në çdo prag dhe fronti final kufizohet në 20 pika. `--output` shkruan vektorët `[permutimi..., t]` që dëshmojnë pikat e raportuara.

| Metoda në grafin e vogël të ESA-së | Vlerësime | Hypervolume |
| --- | ---: | ---: |
| Min-degree | 1 | 1 814 518 |
| Hill climbing | 3 001 | 1 814 523 |
| Simulated annealing | 3 001 | 1 814 523 |

Në shembullin sintetik me tetë nyja, kontrolli i të 40 320 permutimeve konfirmon optimumin `55` të hypervolume-it. Për grafin e ESA-së tabela raporton rezultatet e gjetura me buxhetin e zgjedhur. ESA raporton hypervolume-in me shenjë negative. [Problemi i ESA-së](https://optimize.esa.int/challenge/spoc-3-torso-decompositions/p/small-graph) · [Vlerësuesi zyrtar](https://api.optimize.esa.int/media/problems/spoc-3-torso-decompositions-small-graph-1711380312223.py)

Demoja ekzistuese për grafin sintetik hapet me `python3 Detyra2/torso/ui_server.py` në `http://127.0.0.1:8766`.

### GRASP për grafin zyrtar Small Graph

```sh
python3 Detyra2/torso/grid_grasp.py --seed 42 --trials 500 --order-swaps 500 --output /tmp/esa-small.json
python3 Detyra2/torso/evaluate.py /tmp/esa-small.json
```

Rezultati i verifikuar është **1 829 923** në hypervolume, ose **−1 829 923** sipas pikëzimit të ESA-së. [16 vektorët e ruajtur](torso/results/esa-small-1829923.json) japin katër pikë më shumë hypervolume se rezultati më i lartë publik që shfaq ESA. Vektorët u rivlerësuan me një implementim të veçantë të eliminimit. Optimaliteti i gjithë frontit mbetet i paprovuar. [Renditja publike e ESA-së](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/p/small-graph)

Grafi ka tetë rrjeta katrore, nga 8×8 deri në 15×15. Secila lidhet me një pemë me 257 nyja nëpërmjet një ure të vetme. Skripti verifikon këtë strukturë nga lista e lidhjeve. Për çdo gjerësi të synuar, zgjedh renditjen me pragun më të hershëm nga arkivi i secilës rrjetë. Bashkimi i prefikseve, i pjesëve të mbetura të rrjetave dhe i pemës jep një renditje të plotë për atë pikë të frontit.

GRASP fillon me renditje diagonale dhe sipas rreshtave e kolonave. Pastaj gjeneron kandidatë duke ruajtur rajone afër këndit lidhës dhe duke ndryshuar rajonet nga zgjidhjet më të mira. Zgjedhja e radhës së eliminimit bëhet nga një listë e kufizuar e nyjave me shkallë të ulët. Hapi i kërkimit lokal provon ndërrime dhe zhvendosje brenda renditjes së secilës rrjetë.

Me `--trials 0 --order-swaps 0`, ndërtimi determinist prodhoi po ata 16 vektorë në 0.11 sekonda. Prova me 500 iterime për rrjetë dhe 500 lëvizje për gjerësi zgjati 15.20 sekonda dhe dha të njëjtin rezultat. Përmirësimi ndaj hill climbing vjen nga ndërtimi që shfrytëzon strukturën e tetë rrjetave. Vlerësuesi i ESA-së e konfirmoi rezultatin e ndërtimit determinist.

Pika me të gjitha 1 357 nyjat dhe gjerësi 15 është optimale për madhësinë e plotë. Certifikata është renditja e eksportuar me gjerësi 15 dhe kufiri i poshtëm nga rrjeta 15×15. Pika me gjerësi 1 ka madhësi optimale 273. Nëse nga një rrjetë 2-lidhëse mbahen të paktën tri nyja, torsoja mbi ato nyja mbetet 2-lidhëse: pas heqjes së cilësdo nyje të mbajtur, rrugët në rrjetën origjinale mund të shkurtohen në lidhje të torsos. Një torso e tillë përmban cikël dhe nuk mund të ketë gjerësi 1. Prandaj kufiri është 257 nyjat e pemës plus dy nga secila rrjetë. Renditja e eksportuar e arrin kufirin. Gjerësia 0 lejon vetëm një nyje, meqë grafi dhe torsot e tij janë të lidhura. [Teorema për gjerësinë e rrjetave katrore](https://doi.org/10.1016/S0304-3975(97)00228-4)

#### Kufiri i sipërm për rezultatin global

```sh
python3 Detyra2/torso/grid_grasp.py --bound-only
```

Programi llogarit një kufi të sipërm mbi numrin e nyjave që mund të mbeten në një torso me gjerësi më së shumti $k$.

- Në një nënrrjetë $s\times s$, çdo kryq përbëhet nga një rresht dhe një kolonë. Nëse çdo kryq përmban një nyje të mbajtur, pjesët e kryqeve që mbeten formojnë një *bramble* në torso. Çdo pjesë është e lidhur dhe çdo dy pjesë preken, sepse kryqet origjinale priten dhe rrugët përmes nyjave të hequra bëhen lidhje të torsos. Për të takuar çdo kryq duhen të paktën $s$ nyja. Kur $s\ge k+2$, kjo kundërshton gjerësinë $k$. Prandaj të paktën një kryq i plotë, me $2s-1$ nyja, është hequr. [Teorema e Seymour dhe Thomas](https://doi.org/10.1006/JCTB.1993.1027)
- Le të jetë $C$ komponenti i nyjave të hequra që përmban kryqin, i formuar brenda nënrrjetës. Kufiri i tij përbëhet nga nyja të mbajtura. Ato formojnë një klikë në torso, prandaj numri i tyre $b$ është më së shumti $k+1$. Në secilin kuadrant, çdo nyje jashtë $C$ përcakton dy nyja të kufirit. Ato janë nyjat e para jashtë $C$ që takojmë duke lëvizur nga kryqi drejt asaj nyjeje përgjatë rreshtit dhe kolonës së saj. Çifti i renditur përcakton koordinatat. Duke matur largësitë nga kryqi, kufiri i rreshtit ka koordinatë horizontale më të vogël ose të barabartë dhe kufiri i kolonës ka koordinatë vertikale më të vogël ose të barabartë. Këto pabarazi pengojnë që një nyje tjetër të marrë po atë çift në rend të kundërt. Çiftet për kuadrante të ndryshme përdorin nyja të ndryshme. Kështu jashtë $C$ ka më së shumti $b(b+1)/2$ nyja.
- Kur $s=k+1$, zgjedhim një rresht dhe një kolonë të jashtme. Rreshti, kolona pa këndin e përbashkët dhe kryqet e rrjetës së brendshme formojnë një *bramble* me rend $s+1$. Për secilin nga katër orientimet duhet të mungojë një anëtar i plotë. Nëse mungon një kryq i brendshëm, hiqen të paktën $2s-3$ nyja. Përndryshe, nëse një rresht i jashtëm ka një nyje të mbajtur, të dy kolonat e jashtme pa këndet në atë rresht duhet të jenë hequr. Nëse asnjëri rresht i jashtëm nuk ka nyja të mbajtura, të dy janë hequr. Kështu kufiri prej $2s-3$ vlen në të gjitha rastet. Për secilën rrjetë, programi provon madhësi të ndryshme $s$ dhe llogarit kufirin duke numëruar vetëm nënrrjeta pa mbivendosje. [Ndërtimi i bramble-it për rrjetat](https://www-sop.inria.fr/members/Nicolas.Nisse/M1LectureV2.pdf#page=41)

Shuma e madhësive maksimale të lejuara për gjerësitë e plota nga 0 deri në 1 356 jep kufirin e sipërm të hypervolume-it. Ky kufi vlen edhe kur lejohen më shumë se 20 vektorë.

### Grafet Medium dhe Large

Për dy instancat e tjera përdorëm hill climbing me nisje min-degree, `seed=42` dhe 10 sekonda për instancë. Këto janë rezultate fillestare. Të dy grafet kanë strukturë tjetër nga Small Graph dhe përdorin skriptin e përgjithshëm `esa_trial.py`. [Skedarët zyrtarë të ESA-së](https://github.com/esa/SpOC3/tree/main/Challenge%201%20Torso%20Decompositions/data)

| Instanca | Nyja | Lidhje | Hypervolume | Rezultati i ESA-së |
| --- | ---: | ---: | ---: | ---: |
| Medium | 1 399 | 13 799 | 1 597 238 | −1 597 238 |
| Large | 2 426 | 253 895 | 4 799 164 | −4 799 164 |

```sh
python3 Detyra2/torso/evaluate.py Detyra2/torso/results/esa-medium-hill-1597238.json --graph Detyra2/torso/data/esa_medium.gr
python3 Detyra2/torso/evaluate.py Detyra2/torso/results/esa-large-hill-4799164.json --graph Detyra2/torso/data/esa_hard.gr
```
