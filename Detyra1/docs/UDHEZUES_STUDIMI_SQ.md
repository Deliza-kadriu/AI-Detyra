# Detyra 1 — Udhëzues studimi nga fillimi

Ky udhëzues shpjegon idetë e projektit, mënyrën si zbatohen në kod dhe çfarë
duhet të dish për t’i prezantuar. Lexoje së bashku me
[raportin e hollësishëm](../report.md). Ekziston edhe
[versioni në anglisht](STUDY_GUIDE.md).

Shkurtesat DFS, BFS dhe IDDFS, emrat e skedarëve, komandat dhe etiketat e
ndërfaqes ruhen si në projekt, që t’i gjesh lehtë gjatë punës.

## 1. Çfarë bën kjo detyrë?

Detyra studion **kërkimin**: gjetjen e një zgjidhjeje të vlefshme duke shqyrtuar
zgjedhjet e mundshme sipas një rendi sistematik.

Ne i përcaktojmë rregullat dhe algoritmi eksploron caktime të mundshme.
Programi nuk trajnon një model të mësimit makinerik. Nuk ka të dhëna trajnimi,
rrjet neural apo parashikim të mësuar nga shembujt.

| Pjesa | Problemi që zgjidhet | Algoritmi i kërkuar |
| --- | --- | --- |
| Social Golfers | Ndarja e lojtarëve në grupe javore pa përsëritur ndonjë çift | DFS me kthim prapa, pra backtracking |
| Sudoku | Plotësimi i qelizave bosh duke ruajtur të dhënat fillestare dhe rregullat | BFS; interpretimi i backtracking shpjegohet më poshtë |
| Katrori latin | Plotësimi i një tabele n × n ku çdo numër paraqitet një herë në çdo rresht dhe kolonë | IDDFS me backtracking |
| Pemët e kërkimit | Paraqitja e gjendjeve dhe kalimeve për 8-Puzzle, Misionarët dhe Kanibalët, dhe planifikimin me rotacion të punëtorëve | Implementimi ynë krijon pemë përmes BFS |

Ndërfaqja lokale në shfletues shërben për demonstrim. Algoritmet janë funksione
në Python dhe ndërfaqja i ekzekuton ato. Gjurmimi në ekran paraqet ngjarje nga
kërkimi real.

## 2. Termat që duhet t’i kuptosh së pari

### Instanca e problemit dhe parametri

Një **instancë** është një hyrje konkrete e një problemi.

“Social Golfers” është problemi i përgjithshëm. “Tetë grupe me nga katër lojtarë
për gjashtë javë” është një instancë e tij.

Një **parametër** përcakton përmasat ose konfigurimin e instancës. Numri i
grupeve, lojtarët për grup dhe javët e synuara janë parametra të Golfers.
Te katrori latin, n është parametër.

Parametri caktohet si hyrje. Algoritmi më pas merr vendime brenda asaj instance.

### Variabla — variable

Një variabël e problemit përfaqëson një vendim, vlerën e të cilit duhet ta gjejmë.

Te Sudoku, `X[rreshti,kolona]` nënkupton “cili numër caktohet në këtë qelizë”.
Te Golfers, `X[java,lojtari]` mund të nënkuptojë “në cilin grup vendoset ky lojtar
në këtë javë”.

Këto janë variabla matematikore të vendimmarrjes. Në kod mund të ruhen si pjesë
e një liste ose tabele, pa pasur secila një emër të veçantë si variabël në Python.

### Domeni — domain

**Domeni është bashkësia e vlerave që lejohet t’i marrë një variabël.**

| Problemi | Variabla e vendimit | Domeni fillestar |
| --- | --- | --- |
| Sudoku | Numri në një qelizë fillimisht bosh | {1,2,3,4,5,6,7,8,9} |
| Katrori latin | Numri në një qelizë | {1,…,n} |
| Golfers, modeli i caktimit | Grupi i një lojtari në një javë | {0,…,g−1}, ku g është numri i grupeve |
| Shembulli i punëtorëve | Ndërrimi në një ditë të modelit bazë | {D,N,O}: ditë, natë, pushim |

Domeni nuk është numri i variablave dhe as tabela e tërë. Është bashkësia e
vlerave të mundshme për një vendim të caktuar.

**Shembull i domenit fillestar dhe vlerave që lejohen aktualisht:** një qelizë
Sudoku fillimisht mund të marrë numrat 1..9. Nëse në rreshtin e saj ndodhen tashmë
1,2,3,5,6,7,8,9, rregulli i rreshtit lë vetëm numrin 4 si mundësi. Pastaj duhet
të kontrollohen edhe kolona dhe kutia 3×3. Nëse 4 ndalohet në njërën prej tyre,
qeliza nuk ka vlerë të lejueshme dhe ajo degë nuk mund të japë zgjidhje.

Kodi përdor **0 për të shënuar një qelizë të pacaktuar**. Zeroja është shenjë në
paraqitjen e të dhënave; nuk është pjesë e domenit të zgjidhjes 1..9.

Nëse i modelojmë të gjitha qelizat si variabla, domeni i një qelize me numër
fillestar të fiksuar përmban vetëm atë numër. Në shpjegimin tonë zakonisht
përqendrohemi te variablat që janë fillimisht bosh.

### Kufizimi — constraint

Kufizimi është një rregull që një caktim duhet ta plotësojë.

Shembuj: asnjë numër i përsëritur në një rresht Sudoku; secili lojtar merr pjesë
saktësisht një herë në javë; një çift lojtarësh mund të takohet në të njëjtin
grup më së shumti një herë gjatë planit.

Një **kufizim i detyrueshëm**, ose hard constraint, duhet të vlejë për çdo
zgjidhje të pranueshme. Një **kufizim i butë**, ose soft constraint, shpreh një
preferencë, për shembull që një punëtor të preferojë një ndërrim të caktuar.
Shembujt e kësaj detyre përdorin kryesisht kufizime të detyrueshme.

Një problem i shprehur përmes variablave, domeneve dhe kufizimeve quhet
**problem i përmbushjes së kufizimeve**, ose **CSP — Constraint Satisfaction
Problem**. Një CSP mund të zgjidhet përmes kërkimit.

### Përfaqësimi ose reprezentimi — representation

Përfaqësimi është mënyra si e ruajmë një instancë ose gjendje në kod.

Sudoku ruhet si një tuple që përmban nëntë tuple të rreshtave. Golfers përdor
lista të futura brenda listave:

```python
schedule[week][group] = [player_id, player_id, ...]
```

Në këtë implementim, grupi ndërtohet duke zgjedhur identifikues lojtarësh.
Prandaj, gjatë ndërtimit të grupit, zgjedhjet janë lojtarët ende të pavendosur,
me identifikues 0..n−1.

Në modelin matematikor më sipër, variabla përcakton grupin e një lojtari dhe ka
domen 0..g−1. Të dyja përfaqësimet përshkruajnë të njëjtat vendime nga këndvështrime
të ndryshme. Duhet ta thuash qartë cilin përfaqësim po shpjegon.

### Gjendja — state

Gjendja përfshin informacionin e nevojshëm për ta përshkruar situatën aktuale.

Te Sudoku është tabela e mbushur pjesërisht. Te Golfers përfshin javët e
përfunduara, grupet aktuale, lojtarët ende të pavendosur dhe çiftet që janë
takuar më parë.

Një gjendje mund të jetë e paplotë dhe njëkohësisht pa shkelje të rregullave.
Fakti se ende nuk kemi shkelur një rregull nuk mjafton për ta quajtur gjendjen
zgjidhje.

### Gjendja fillestare, veprimi dhe gjendja pasardhëse

**Gjendja fillestare** është pika ku nis kërkimi. Një **veprim** realizon një
zgjedhje. **Gjendja pasardhëse** është gjendja e krijuar nga ai veprim.

Te Sudoku marrim një tabelë të pjesshme, caktojmë një numër të lejueshëm në
qelizën e radhës dhe marrim një tabelë pasardhëse. Te 8-Puzzle veprimi lëviz
hapësirën bosh në një pozicion fqinj.

### Testi i qëllimit — goal test

Testi i qëllimit kontrollon nëse një gjendje është zgjidhje e plotë.

Një zgjidhje Sudoku ka çdo qelizë të mbushur, ruan çdo numër fillestar dhe
plotëson rregullat për rreshtat, kolonat dhe kutitë. Një tabelë pa përsëritje,
por me qeliza bosh, nuk e kalon testin e qëllimit.

### Nyja, brinja, rruga dhe thellësia

Një **nyjë** është një regjistrim në pemën e kërkimit. Ajo përmban gjendjen dhe
mund të përmbajë edhe prindin, veprimin dhe thellësinë. Një **brinjë** lidh një
nyjë prind me një nyjë pasardhëse. Një **rrugë** është një varg nyjash të lidhura.

**Thellësia** numëron veprimet nga rrënja. Rrënja ka thellësi zero. Nëse çdo
veprim mbush një qelizë Sudoku, një instancë me e qeliza bosh ka zgjidhje në
thellësinë e.

Implementimi i katrorit latin mund ta fiksojë paraprakisht rreshtin dhe kolonën
e parë. Në atë mënyrë, thellësia numëron vetëm caktimet që mbeten për kërkim.

### Faktori i degëzimit dhe frontiera

**Faktori i degëzimit b** është numri i pasardhësve që mund të ketë një nyjë.
Në një hap Sudoku ka më së shumti nëntë zgjedhje numrash; kufizimet zakonisht
lejojnë më pak. Faktori i degëzimit mund të ndryshojë nga një nyjë në tjetrën.

**Frontiera** është bashkësia e gjendjeve të gjeneruara që presin të eksplorohen.
BFS e ruan në një radhë pritjeje. Një frontierë e madhe konsumon memorie edhe
kur ende nuk është gjetur zgjidhje.

## 3. Funksioni objektiv dhe landscape i kërkimit

### Funksioni objektiv — objective function

Funksioni objektiv i cakton një numër një kandidati, për të përshkruar cilësinë
ose shkeljet e tij. Në modelet tona, kandidatët e plotë vlerësohen sipas
konflikteve me kufizimet:

- Golfers: numërohen takimet e përsëritura të çifteve pas takimit të parë.
- Sudoku: numërohen paraqitjet e tepërta të numrave në rreshta, kolona dhe kuti.
- Katrori latin: numërohen paraqitjet e tepërta në rreshta dhe kolona.

Nëse një numër paraqitet tri herë në një rresht, kontributi i tij është
`max(0,3−1)=2`. Kontributet mblidhen për të gjitha njësitë përkatëse.

**Zero konflikte mjafton vetëm kur kandidati është i plotë dhe plotësohen edhe
kërkesat e tjera.** Një Sudoku me të gjitha qelizat zero nuk ka numra të caktuar
që përsëriten, por nuk është zgjidhje. Ruajtja e numrave fillestarë kontrollohet
veçmas.

Algoritmet tona bazë kërkojnë kryesisht një caktim të plotë dhe të vlefshëm.
Ato nuk e përdorin rezultatin e funksionit objektiv për t’i renditur të gjithë
kandidatët sipas cilësisë.

Te Golfers ekziston edhe pyetja e optimizimit: të maksimizohet numri i javëve.
Gjetja e një plani të vlefshëm për w të caktuar zgjidh çështjen e realizueshmërisë
për atë instancë. Për të provuar se nuk mund të ketë më shumë javë, duhet provë
shtesë.

### Hapësira e kërkimit dhe landscape

**Hapësira e kërkimit** përmban kandidatët që mund të shqyrtohen.
Një mënyrë e dobishme për ta shpjeguar landscape është përmes:

- **S:** gjendjet kandidate ose caktimet e plota.
- **N:** kalimet e lejueshme ndërmjet gjendjeve, si caktimi i qelizës së radhës.
- **F:** funksioni objektiv ose vlerësues i kandidatëve.

Raporti llogarit përmasat e hapësirës së kandidatëve para kufizimeve dhe shpjegon
si krasiten degët. Këta numra nuk janë numri i zgjidhjeve të vlefshme, numri i
matur i nyjave të vizituara apo parashikim i sekondave të nevojshme.

| Problemi | Kandidatët e plotë para kontrollit të kufizimeve |
| --- | --- |
| Sudoku me e qeliza bosh | 9^e |
| Katrori latin me madhësi n | n^(n²) |
| Golfers me g grupe nga p lojtarë, n=g·p | P^w, ku P=n! / ((p!)^g · g!) |

Te Sudoku përdorim 9^e sepse secila nga e qelizat bosh ka nëntë mundësi
fillestare. Prodhimi është 9 × 9 × … × 9. Rregullat i përjashtojnë shumicën e
kombinimeve.

Te Golfers, P numëron ndarjet javore ku rendi i grupeve dhe rendi i lojtarëve
brenda një grupi nuk krijojnë ndarje të reja. Faktorët në emërues largojnë
numërimin e shumëfishtë të të njëjtit grupim. Për katër lojtarë në dy çifte,
P=3.

Numri i **gjetheve** ndryshon nga numri i nyjave në tërë pemën. Nëse çdo caktim
ka nëntë pasardhës, një pemë me thellësi e ka `1+9+9²+…+9^e` nyja para krasitjes.
Shprehja `9^e` numëron vetëm caktimet në nivelin përfundimtar.

## 4. Tre algoritmet përmes një peme të vogël

```text
Rrënja
├── A
│   ├── C  (rrugë pa vazhdim)
│   └── D  (qëllimi)
└── B
    └── E
```

Supozojmë se pasardhësit shqyrtohen nga e majta në të djathtë.

### DFS — kërkimi në thellësi

DFS e ndjek një degë sa më thellë që mundet, para se të provojë një degë tjetër.
Në shembull viziton `Rrënja → A → C`, ku nuk ka vazhdim të suksesshëm, pastaj
provon `D` dhe e gjen qëllimin.

DFS shpesh implementohet me **rekursion**. Çdo thirrje e funksionit ruan
zgjedhjen aktuale ndërsa thirrjet më të thella shqyrtojnë vazhdimet e saj.

### Backtracking — kthimi prapa

Backtracking do të thotë të zhbësh një zgjedhje pasi dega që buron prej saj
dështon.

```text
zgjedh një vlerë
regjistro efektet e zgjedhjes
kërko më thellë
nëse dega dështon:
    zhbëje vlerën dhe efektet e saj
    provo zgjedhjen e radhës
```

Zhbërja përfshin edhe të dhënat ndihmëse. Te Golfers duhet të rikthehet si
përbërja e grupit, ashtu edhe regjistri i çifteve. Përndryshe degët e mëvonshme
do të trashëgonin kufizime të pasakta.

Etiketat `REJECT` dhe `BACKTRACK` në gjurmim përfaqësojnë veprime të ndryshme.
Një kandidat refuzohet menjëherë kur shkel një rregull. Kthimi prapa heq një
zgjedhje të bërë më herët, pasi kërkimi më poshtë nuk gjeti një zgjidhje të plotë.

### BFS — kërkimi në gjerësi

BFS e eksploron një nivel para se të kalojë në nivele më të thella. Përdor një
**radhë FIFO**: ai që hyn i pari, del i pari. Në shembull, rendi i nxjerrjes së
nyjave deri te qëllimi është `Rrënja → A → B → C → D`.

Në Python, `deque.append()` shton një pasardhës në fund të radhës, ndërsa
`deque.popleft()` nxjerr gjendjen më të vjetër në pritje. Ky rend e bën kërkimin
BFS.

Kur të gjitha veprimet kanë kosto të barabartë, BFS gjen një rrugë me numrin më
të vogël të veprimeve. Kjo nuk garanton kohën më të shkurtër të ekzekutimit,
përdorim të vogël të memories apo zgjidhje unike.

### IDDFS — kërkimi në thellësi me thellim iterativ

IDDFS e përsërit DFS me kufi thellësie 0,1,2,… derisa ta gjejë qëllimin.

Për pemën e shembullit:

```text
kufiri 0: vizito Rrënjën; mos zbrit më poshtë
kufiri 1: eksploro Rrënjën, A, B; mos kalo përtej thellësisë 1
kufiri 2: eksploro Rrënjën, A, C, D; gjej qëllimin
```

Çdo iteracion nis një kërkim të ri me kufirin përkatës. Përsëritja e punës në
nivelet e cekëta është e qëllimshme. IDDFS ruan përdorim të memories të ngjashëm
me DFS, duke rritur gradualisht thellësinë ku kërkon zgjidhje.

### Plotësia dhe optimaliteti

Një **algoritëm i plotë** garanton gjetjen e një zgjidhjeje, nëse ajo ekziston,
nën supozimet përkatëse të algoritmit. Ndërsa një **caktim i plotë** do të thotë
që të gjitha vendimet e kërkuara kanë marrë vlera. Këto janë dy kuptime të
ndryshme të fjalës “i plotë”.

Në një pemë të fundme të caktimeve, DFS që shqyrton të gjitha alternativat mund
të vendosë nëse ekziston zgjidhje. Në pemë të pafundme ose me cikle, DFS kërkon
kujdes shtesë që të mos ndjekë një degë përgjithmonë. BFS është i plotë kur
faktori i degëzimit është i fundëm dhe ekziston një zgjidhje në thellësi të
fundme. IDDFS ka të njëjtat kushte për degëzimin dhe thellësinë e qëllimit.

Një përgjigje **optimale** është më e mira sipas një kriteri të përcaktuar.
Rruga më e shkurtër e BFS dhe plani me më së shumti javë i Golfers përdorin
kritere të ndryshme. Plani i parë i vlefshëm i Golfers nuk është automatikisht
plani me numrin maksimal të javëve.

### Kompleksiteti: koha dhe memoria

Le të jetë b faktori i degëzimit, d thellësia e një zgjidhjeje më të cekët dhe
m thellësia maksimale. Kufijtë e zakonshëm të thjeshtuar për kërkim në pemë janë:

| Algoritmi | Koha | Hapësira për frontierën ose stekun | Kompromisi kryesor |
| --- | --- | --- | --- |
| DFS | O(b^m) | O(b·m) | Pak memorie; mund të ndjekë fillimisht një degë jo të dobishme |
| BFS | O(b^d) | O(b^d) | Rrugë më e shkurtër për kosto të barabarta; radha mund të rritet shumë |
| IDDFS | O(b^d), për b>1 | O(b·d) | Pak memorie, me përsëritje të punës në nivelet e cekëta |

Këto janë përmbledhje teorike. Kufijtë e saktë të BFS varen edhe nga momenti kur
kontrollohet qëllimi dhe kur gjenerohet niveli pasues. Një implementim rekursiv
që i gjeneron pasardhësit një nga një mund të përdorë më pak hapësirë për stekun.
Çdo problem ruan edhe tabela, plane, bashkësi kufizimesh ose maska çiftesh.

Rritje **eksponenciale** do të thotë që puna mund të shumëfishohet me rritjen e
thellësisë. Shprehja e kompleksitetit nuk përcakton drejtpërdrejt sa sekonda do
të zgjasë ekzekutimi.

## 5. Social Golfers: modeli dhe rezultatet

### Modeli

Parametrat janë g grupe, p lojtarë për grup, w javë dhe n=g·p lojtarë.
Identifikuesit e lojtarëve janë 0..n−1.

Në çdo javë, secili lojtar duhet të paraqitet saktësisht një herë, në një nga
g grupet me nga p lojtarë. Gjatë të gjitha javëve, asnjë çift lojtarësh nuk
lejohet të jetë së bashku në grup më shumë se një herë.

Për katër lojtarë në çifte, një plan maksimal prej tri javësh është:

```text
Java 1: [0,1] [2,3]
Java 2: [0,2] [1,3]
Java 3: [0,3] [1,2]
```

Të gjashtë çiftet e mundshme paraqiten nga një herë. Ndërrimi i rendit nga
`[0,1]` në `[1,0]` nuk krijon një çift tjetër.

### Çfarë bën DFS bazë me rend numerik?

Implementimi gjendet në [social_golfers.py](../social_golfers.py).

Ai e fikson javën e parë me grupe lojtarësh me identifikues të njëpasnjëshëm.
Pastaj ndërton grupet e javëve të tjera, duke provuar identifikuesit në rend
rritës. Kontrollon nëse kandidati është takuar me ndonjërin prej anëtarëve
aktualë të grupit. Zgjedhja e vlefshme regjistron çiftet; një degë e pasuksesshme
zhbën përbërjen dhe informacionin e çifteve që u shtua nga ajo zgjedhje.

Një **maskë bitësh**, ose bit mask, është një numër i plotë që përdoret si
bashkësi kompakte. Biti b i `met[a]` shënon nëse lojtari a është takuar me b.
Për ta shpjeguar modelin duhet të dish se ky është një kontroll i shpejtë i
çifteve, edhe nëse nuk i ke mësuar përmendësh të gjithë operatorët mbi bitë.

### Pse lejohet të fiksohet java e parë?

Kjo është **thyerje e simetrisë**, ose symmetry breaking: largohen mënyrat
ekuivalente të paraqitjes së të njëjtit problem. Çdo ndarje e mundshme në javën
e parë mund të riemërtohet si grupe me identifikues të njëpasnjëshëm.

Në këtë instancë lojtarët nuk kanë kufizime personale të ndryshme. Prandaj
riemërtimi i tyre e ruan realizueshmërinë. Nëse lojtarët do të kishin kufizime
individuale, ky arsyetim do të duhej kontrolluar përsëri.

Thyerja e simetrisë duhet të ruajë të paktën një përfaqësues nga çdo klasë
përkatëse e zgjidhjeve ekuivalente.

### Pse 32 lojtarë nuk mund të luajnë njëmbëdhjetë javë?

Secili lojtar takohet me tre partnerë të rinj në javë dhe ka vetëm 31 lojtarë
të tjerë. Prandaj `3w ≤ 31`, që jep `w ≤ floor(31/3)=10`.

Ky është një **kufi i sipërm**. Vetëm kjo llogaritje nuk provon se ekziston një
plan dhjetëjavor. Një plan i vlefshëm është një **dëshmi konkrete** që vendos një
kufi të poshtëm. Kur kemi një plan të vlefshëm dhjetëjavor, ai arrin kufirin e
sipërm dhe provon se maksimumi është dhjetë.

### Katër rezultatet që duhet t’i dallosh

| Dëshmia ose eksperimenti | Çfarë vërteton |
| --- | --- |
| DFS bazë me rend numerik | U gjetën pesë javë të plota; kërkimi për gjashtë arriti kufirin e burimeve |
| DFS shtesë me renditje sipas kufizimeve dhe rinisje | U ruajtën shtatë javë të plota në eksperimentin e regjistruar |
| DFS shtesë i udhëhequr nga struktura matematikore | U gjeneruan dhe u verifikuan në mënyrë të pavarur nëntë javë të plota |
| Plani i publikuar nga burimi i cituar veçmas | Dhjetë javë të vlefshme që arrijnë kufirin teorik të sipërm |

Mënyrat shtesë gjenden në [golfers_explore.py](../golfers_explore.py). Ato shtojnë
renditje heuristike sipas kufizimeve, kontroll paraprak të mundësive të mbetura
(forward checking) dhe rinisje me një farë të caktuar të gjeneratorit rastësor.
Mënyra structured përdor edhe preferenca grupimi të gjeneruara përmes aritmetikës
së një fushe të fundme për instancën me 32 lojtarë. Kjo është strukturë shtesë
mbi renditjen bazë të kërkimit të painformuar. Nuk lexohet plani i publikuar.

Një **rinisje**, ose restart, e lë një tentim të papërfunduar dhe provon një rend
tjetër degësh. **Fara rastësore**, ose seed, e bën atë rend të riprodhueshëm.
Rinisja nuk provon se degët e lëna pa shqyrtuar ishin të pamundshme.

Algoritmi kopjon pjesën fillestare të planit sa herë që përmirëson numrin e javëve
të plota. Nëse synon dhjetë javë dhe arrin kufirin e kohës ose nyjave, mund t’i
kthejë nëntë javë të ruajtura me `target_reached=false`. Kjo është një zgjidhje
e vlefshme për nëntë javë, ndërsa synimi dhjetëjavor mbetet i paarritur.

Edhe kur ekzekutimi ndalet nga ndërfaqja, mund të eksportohet kopja më e fundit
e verifikuar. Ndërtimi matematikor i mënyrës shtesë shpjegohet në raport.

Një plan i caktuar nëntëjavor mund të mos zgjatet thjesht duke shtuar javën e
dhjetë. Mund të duhet të ndryshohen javë më të hershme. Ndërtimi i preferuar
nëntëjavor në këtë projekt e ka këtë veti, por kjo nuk e bën dhjetëjavorin të
pamundur në përgjithësi.

## 6. Sudoku: çfarë duhet të kuptosh

Algoritmi gjendet në [sudoku.py](../sudoku.py).

Variablat janë qelizat fillimisht bosh dhe domenet e tyre janë 1..9. Numrat
fillestarë mbeten të fiksuar. Në tabelën e përfunduar, çdo rresht, kolonë dhe
kuti 3×3 duhet ta përmbajë secilin numër saktësisht një herë.

Qelizat bosh regjistrohen sipas rendit të rreshtave, nga e majta në të djathtë.
Çdo nyjë në radhë përmban një tabelë të pandryshueshme dhe thellësinë e caktimeve.
Algoritmi nxjerr gjendjen më të vjetër nga radha, provon numra të lejueshëm në
qelizën e radhës dhe i shton tabelat pasardhëse në fund të radhës. Degët kanë
gjendje të ndara të tabelës.

Një **tuple** nuk lejon ndryshimin e elementeve në vend. Krijimi i një rreshti
dhe tabele të re për pasardhësin shmang ndryshimin aksidental të gjendjeve të
tjera që presin në radhë.

### Si interpretohet “BFS with Backtracking” në kërkesën e detyrës?

Projekti përdor BFS të mirëfilltë me radhë FIFO. Degët e pavlefshme refuzohen dhe
tabelat pa vazhdim hidhen poshtë, ndërsa alternativat e tjera mbeten në radhë.
Për Sudoku nuk përdoret rekursioni i DFS me caktim dhe zhbërje në të njëjtën tabelë.

Gjatë prezantimit shpjegoje këtë interpretim. Kalimi nga radha FIFO në eksplorim
rekursiv në thellësi do ta ndryshonte algoritmin.

### Pse BFS mund të jetë i kushtueshëm këtu?

Kur çdo brinjë përfaqëson mbushjen e një qelize, të gjitha zgjidhjet kanë të
njëjtën thellësi e, ku e është numri fillestar i qelizave bosh. Prandaj vetia e
BFS për gjetjen e rrugës më të shkurtër nuk jep përparësi për gjetjen e një
zgjidhjeje në nivel më të cekët. Ndërkohë, shumë tabela të pjesshme mund të
ruhen njëkohësisht në memorie.

Një Sudoku me 45 qeliza bosh ka hapësirë fillestare `9^45`. Algoritmi nuk i
viziton domosdoshmërisht kaq gjendje, sepse kufizimet largojnë shumë zgjedhje.
Puna reale varet nga vendndodhja dhe vlerat e numrave fillestarë, si dhe nga
numri i qelizave bosh.

### Qelizat bosh, realizueshmëria dhe uniciteti

- Gjetja e **një plotësimi** nënkupton një tabelë të vlefshme që ruan të dhënat fillestare.
- **Uniciteti** nënkupton se ekziston saktësisht një plotësim i vlefshëm.
- **Zgjidhja praktike brenda kufijve** varet nga algoritmi dhe burimet e lejuara.

Edhe një Sudoku krejtësisht bosh ka plotësime të vlefshme. Megjithatë, BFS ynë
mund ta arrijë kufirin e radhës shumë kohë para se ta gjejë njërin prej tyre.
Për një Sudoku standard me zgjidhje unike duhen të paktën 17 numra fillestarë,
pra mund të ketë më së shumti 64 qeliza bosh. Kjo nuk garanton që çdo tabelë
me 17 numra fillestarë është unike. Burimi i këtij kufiri gjendet te
[shënimet për burimet](SOURCES.md).

Algoritmi ynë gjen një plotësim dhe nuk provon unicitetin. Easy, Medium dhe Hard
janë etiketa për shembuj të gjeneruar, pa certifikim të vështirësisë për një
zgjidhës njerëzor. Shembujt kanë të njëjtën tabelë të plotë në bazë; nuk janë një
koleksion i pavarur problemesh të vlerësuara nga jashtë.

## 7. Katrori latin: çfarë duhet të kuptosh

Algoritmi gjendet në [latin_square.py](../latin_square.py).

Për një tabelë n×n, domeni i çdo qelize është 1..n. Secili numër duhet të paraqitet
saktësisht një herë në çdo rresht dhe në çdo kolonë. Këtu nuk ka rregulla për kuti
3×3 si te Sudoku.

Shembull për n=3:

```text
1 2 3
2 3 1
3 1 2
```

IDDFS kryen kërkim të ri në thellësi me backtracking për çdo kufi të rritur.
Bashkësitë e numrave të përdorur në rreshta dhe kolona ndihmojnë për t’i refuzuar
shpejt përsëritjet. Zgjedhjet e pasuksesshme hiqen nga tabela dhe nga të dyja
bashkësitë.

Në mënyrën e parazgjedhur, rreshti dhe kolona e parë fiksohen në 1..n përmes
thyerjes së simetrisë. Mbeten `(n−1)²` qeliza për kërkim dhe qëllimi ka thellësi
`(n−1)²`. Pa këtë reduktim, ka n² qeliza të lira dhe thellësia e qëllimit është n².

Opsioni `--literal-deepening` e çaktivizon fiksimin e kufirit të tabelës dhe
shërben për demonstrim të drejtpërdrejtë në raste të vogla. Opsioni shtesë
`--goal-depth-pruning` i kapërcen kufijtë që dihet se janë tepër të cekët.
Mbaje të çaktivizuar kur dëshiron të tregosh përsëritjen e kërkimit. Në rezultatet
e regjistruara ai është i çaktivizuar.

Për çdo n pozitiv ekziston një katror latin: mund të zhvendosim ciklikisht
numrat 1..n për çdo rresht. Implementimi ynë përdor qëllimisht IDDFS për kërkesën
e detyrës dhe nuk e kthen thjesht atë ndërtim të drejtpërdrejtë. Ekzistenca e
zgjidhjes për një n të madh nuk garanton që IDDFS do ta gjejë shpejt.

## 8. Tri pemët e kërkimit

Implementimi gjendet te [problems.py](../search_trees/problems.py) dhe
[generate.py](../search_trees/generate.py). Rezultatet gjenden te
[pemët e paraqitura si tekst](../results/search-trees.md).

### 8-Puzzle

Gjendja përshkruan pozicionet e tetë pllakave dhe hapësirës bosh, të shënuar me 0.
Hapësira bosh mund të lëvizë lart, poshtë, majtas ose djathtas, brenda tabelës.

Gjendja fillestare dhe qëllimi në shembullin tonë janë:

```text
Fillimi      Qëllimi
1 2 3        1 2 3
4 5 6        4 5 6
0 7 8        7 8 0
```

Dy lëvizje të hapësirës bosh djathtas e arrijnë qëllimin. Pema e parazgjedhur
ndalet në thellësinë tre dhe nuk i paraqet të gjitha gjendjet e arritshme të
problemit.

### Misionarët dhe Kanibalët

Gjendja është `(missionaries_left, cannibals_left, boat_bank)`: numri i misionarëve
majtas, numri i kanibalëve majtas dhe ana ku ndodhet varka. Për varkën,
0 nënkupton majtas dhe 1 djathtas.

Ka tre misionarë dhe tre kanibalë. Varka bart një ose dy persona. Të gjithë
fillojnë majtas dhe duhet të kalojnë në anën e djathtë.

Në secilën anë, kur ka misionarë, numri i kanibalëve nuk lejohet ta tejkalojë
numrin e tyre. Pasagjerët duhet të ndodhen në anën e nisjes dhe varka nuk mund
të lëvizë bosh. Zgjidhja e parë e BFS ka njëmbëdhjetë kalime. Një kalim është
një brinjë e pemës, jo një vajtje-ardhje e plotë.

### Planifikimi me rotacion i punëtorëve

Kërkesa nuk i cakton numrat e personelit ose rregullat e hollësishme. Prandaj
raporti përcakton një instancë mësimore: tre punëtorë dhe gjashtë ditë që
përsëriten si cikël. D=ndërrim dite, N=ndërrim nate, O=pushim.

Çdo ditë kërkon një D, një N dhe një O. Secili punëtor merr nga dy të secilit
lloj gjatë ciklit, punon më së shumti dy ditë radhazi dhe nuk mund të kalojë
nga N në D në ditë të njëpasnjëshme. Kontrollohen edhe kalimet nga dita e fundit
në ditën e parë të ciklit të ardhshëm.

Gjendja është pjesa e ndërtuar deri tani e një modeli bazë. Punëtorët e tjerë
ndjekin kopje të zhvendosura të atij modeli:
`base[(day−2·worker) mod 6]`, me indekse që fillojnë nga zero.
Një model bazë i vlefshëm është `D,N,O,D,N,O`.

Këto janë supozime të deklaruara të modelit që kemi zgjedhur, jo rregulla që
pretendojmë se janë dhënë shprehimisht në detyrë.

### Pema, grafi, përsëritjet dhe krasitja

Një nyjë e pemës ka një prind. Një graf gjendjesh mund të ketë cikle dhe mund
të arrijë të njëjtën gjendje nga disa rrugë. Në 8-Puzzle, lëvizja e hapësirës
bosh lart dhe pastaj poshtë mund të rikthejë gjendjen fillestare.

Gjeneruesi ynë e zgjeron secilën gjendje të ndryshme një herë. Paraqitjet e
mëvonshme të saj shfaqen si **gjethe me referencë te gjendja e parë**.
Kjo është një pemë e krijuar nga eksplorimi BFS i grafit, me referenca për
përsëritjet; ciklet nuk shpalosen pafundësisht.

**Krasitja**, ose pruning, shmang degë që nuk mund të ndihmojnë sipas rregullave
përkatëse. Refuzimi i një lëvizjeje jashtë tabelës është krasitje sipas
lejueshmërisë. Te Golfers, nëse një lojtar i mbetur nuk ka mjaft partnerë të
pajtueshëm për ta plotësuar grupin, dega mund të refuzohet. Vetëm fakti që një
degë po merr shumë kohë nuk është provë logjike se ajo është e pamundur.

## 9. Çfarë tregojnë ndërfaqja dhe matjet?

Ekzekutoji komandat nga dosja e projektit që përmban `main.py`.

```sh
python3 ui_server.py
```

Shfletuesi lidhet me një server Python në kompjuterin tënd. `ui_server.py` shërben
ndërfaqen, ndërsa `demo_runner.py` e ekzekuton eksperimentin në një proces të
veçantë. Ngjarjet reale dërgohen në shfletues gjatë ekzekutimit. Butoni Stop e
ndërpret procesin e eksperimentit; serveri mbyllet me Ctrl+C në terminalin e tij.

Mënyra **Single demonstration** paraqet gjurmimin dhe lejon ngadalësimin e
pamjes. Mënyra **Measure limits** e çaktivizon gjurmimin dhe krahason disa vlera
hyrëse, me kufi burimesh për çdo provë dhe me kufi të përgjithshëm.

| Etiketa ose fusha | Kuptimi |
| --- | --- |
| `expanded_nodes` | Puna e numëruar nga implementimi: BFS nxjerr tabela nga radha; DFS/IDDFS numërojnë hyrjet në thirrjet e kërkimit |
| `backtracks` | Veprimet e numëruara të zhbërjes pas zgjedhjeve të pasuksesshme |
| `peak_frontier` | Numri më i madh i hyrjeve në pritje në radhë; nuk është matje në bajtë |
| `max_depth` | Thellësia më e madhe e caktimeve, sipas përkufizimit të përdorur nga problemi |
| `elapsed_seconds` | Koha e matur e algoritmit; me gjurmim përfshihen edhe shpenzimet dhe pauzat e tij |
| Median successful time | Mediana e kohëve të provave të suksesshme; provat e papërfunduara përjashtohen |
| Budget stop | Kërkimi u ndërpre nga kufiri i nyjave, kohës ose radhës |
| Largest observed success | Vlera më e madhe e testuar që pati sukses në atë eksperiment; nuk është maksimum i përgjithshëm |
| `target_reached` | Tregon nëse u arrit numri i synuar i javëve, jo vetëm një pjesë më e shkurtër e planit |

Mediana është vlera në mes pasi matjet renditen. Kur ka numër çift matjesh,
përdoret mesatarja e dy vlerave në mes. Ajo duhet lexuar bashkë me numrin e
provave të suksesshme, që të kuptohet çfarë përfaqëson.

Mënyrat e numërimit të nyjave ndryshojnë ndërmjet algoritmeve. Njëqind thirrje
DFS dhe njëqind nxjerrje nga radha BFS nuk janë domosdoshmërisht e njëjta sasi
pune e procesorit. Kohët varen edhe nga pajisja, implementimi dhe ngarkesa e
kompjuterit.

Një eksperiment mund të provojë 25,35,45,55,65 qeliza bosh. Suksesi te 45 dhe
ndalja për shkak të burimeve te 55 e 65 nuk provojnë prag në 45: nuk janë
testuar të gjitha vlerat ndërmjet tyre dhe të gjitha vendosjet e mundshme të
numrave. Sudoku-të e gjeneruara për matje kanë plotësime; ndalja mat vështirësinë
e këtij implementimi BFS për t’i arritur brenda kufijve.

Te matja e pemëve, përfundimi i eksplorimit deri në thellësinë e kërkuar dhe
gjetja e qëllimit raportohen veçmas. Në thellësinë zero mund të shqyrtohet
rrënja brenda kufirit, pa u gjetur një zgjidhje.

## 10. Si interpretohet ndalja e algoritmit?

| Rezultati | Përfundimi i arsyeshëm |
| --- | --- |
| U gjet dhe u verifikua një zgjidhje | Kandidati i plotë i kthyer i plotëson rregullat e kontrolluara |
| U ruajt një plan Golfers me disa javë të plota | Ato javë funksionojnë; synimi më i madh mund të mbetet i pazgjidhur |
| Kërkimi i plotë i të gjitha alternativave dështon | Nuk ekziston zgjidhje për atë instancë nën modelin dhe krasitjet logjikisht të sakta |
| Tejkalohet kufiri matematikor i sipërm | Synimi është i pamundur sipas atij kufiri, pa i shqyrtuar të gjithë kandidatët |
| Arrihet kufiri i nyjave, kohës ose radhës | Kërkimi nuk përfundoi; nuk mund të përfundojmë se zgjidhja nuk ekziston |
| Nuk gjendet qëllim në pemë të prerë | Nuk u gjet qëllim brenda kufijve të eksplorimit të zgjedhur |

Për ta provuar një maksimum, bashko një dëshmi konkrete të realizueshme me një
kufi të sipërm që ajo e arrin. Pesë, shtatë apo nëntë javë të vlefshme nuk
provojnë se dhjetë janë të pamundura. Plani dhjetëjavor i publikuar dhe i
verifikuar veçmas e arrin kufirin e sipërm.

## 11. Skedarët dhe kontrolli i projektit

| Skedari ose dosja | Roli |
| --- | --- |
| `main.py` | Pikënisja e komandave që zgjedh detyrën për ekzekutim |
| `social_golfers.py` | DFS fillestar me rend numerik dhe komandat e Golfers |
| `golfers_explore.py` | DFS shtesë, rinisje dhe ruajtje e planit më të mirë të pjesshëm |
| `sudoku.py` | Zgjidhësi BFS me radhë FIFO |
| `latin_square.py` | IDDFS dhe backtracking me kufi thellësie |
| `search_trees/` | Instancat e zgjedhura dhe ndërtimi i pemëve |
| `validate_*.py` | Kontrollues të pavarur për plane, tabela dhe rrugë zgjidhjeje |
| `benchmarks.py` | Krahasime të parametrave me fara të caktuara dhe përmbledhje matjesh |
| `data/` | Shembujt Sudoku dhe plani i publikuar i Golfers me burim të deklaruar |
| `results/` | Daljet e regjistruara dhe pemët e paraqitura si tekst |
| `tests/` | Testet automatike, përfshirë rastet e dështimit dhe daljet e dëmtuara qëllimisht |
| `reproduce.py` | Rigjeneron daljet dhe ekzekuton verifikimin e testet |
| `verify_results.py` | Kontrollon daljet e ruajtura pa i përsëritur kërkimet |
| `ui_server.py`, `demo_runner.py`, `ui/` | Demonstrimi lokal në shfletues |
| `report.md`, `docs/SOURCES.md` | Shpjegimi teknik, matjet, burimet dhe supozimet |

Një **kontrollues i pavarur** i rindërton kontrollet nga dalja e algoritmit,
duke shmangur mbështetjen te strukturat e brendshme të tij. Për shembull,
kontrolluesi i Golfers i numëron çiftet nga plani i kthyer dhe nuk kontrollon
maskat e bitëve të DFS. Kështu mund të zbulohet një gabim në zhbërjen e atyre
maskave.

Një **test** kontrollon sjelljen e pritur. Përveç rasteve të suksesshme,
kontrollohen hyrje të pavlefshme, të dhëna fillestare kundërthënëse, instanca
të pamundura, kufij burimesh, rikthimi i gjendjes gjatë kërkimit dhe refuzimi i
daljeve të dëmtuara qëllimisht.

```sh
python3 -m unittest discover -s tests -v
python3 verify_results.py
```

Paketa aktuale ka 39 teste. Për t’i rigjeneruar edhe të gjitha matjet:

```sh
python3 reproduce.py
```

Rigjenerimi i përditëson skedarët në `results/`; ndryshimet e kohëve të matura
janë normale. Kalimi i verifikimit tregon vlefshmëri sipas rregullave të
kontrolluara. Supozimet e modelit duhet t’i shpjegosh veçmas gjatë prezantimit.

## 12. Si të mësosh dhe si ta prezantosh?

Fillo me shembuj aq të vegjël sa ta parashikosh hapin e radhës para ekzekutimit.

1. Vizato me dorë shembullin e katër lojtarëve për tri javë dhe shkruaji të gjitha çiftet.
2. Ekzekuto shembullin e vogël DFS më poshtë dhe dallo refuzimin nga kthimi prapa.
3. Vizato një pemë të vogël dhe shkruaj rendin e vizitimit për DFS, BFS dhe IDDFS.
4. Ndiq ngjarjet e nxjerrjes dhe shtimit në radhë te Easy Sudoku; shpjego pse tabelat ruhen veçmas.
5. Ekzekuto një katror latin 2×2 me thellim të plotë dhe shpjego çdo kufi thellësie.
6. Ndiq pemën e 8-Puzzle me dy lëvizje dhe një referencë te një gjendje e përsëritur.
7. Trego një ekzekutim të ndalur nga kufiri i burimeve dhe shpjego pse nuk provon pamundësi.
8. Prezanto mënyrat shtesë të Golfers veçmas nga algoritmi bazë dhe plani i publikuar.

Komanda të dobishme për demonstrim:

```sh
python3 main.py golfers --groups 3 --players-per-group 2 --weeks 5 --trace
python3 main.py sudoku --difficulty easy
python3 main.py latin --size 2 --literal-deepening
python3 main.py trees --problem 8-puzzle
python3 main.py golfers --strategy structured --weeks 9
```

Në ndërfaqe mund ta ngadalësosh gjurmimin, t’i ndryshosh numrat fillestarë të
Sudoku dhe ta ndalësh një ekzekutim. Çaktivizoji pauzat kur diskuton kohën e
matur të algoritmit. Për kërkimin më të madh të Golfers, **Push 32 players**
zgjedh mënyrën shtesë dhe ruan planet më të mira të plota ndërsa kërkon dhjetë javë.

Një hyrje e shkurtër për prezantim, që mund ta përshtatësh:

> Kjo detyrë krahason tre rende kërkimi në probleme me kufizime. Vendimet i
> modeloj si variabla me domene, përcaktoj kufizimet dhe qëllimin, pastaj eksploroj
> gjendjet pasardhëse me DFS, BFS ose IDDFS. Ndërfaqja paraqet ngjarjet reale të
> ekzekutimit. Kontrollues të pavarur i verifikojnë zgjidhjet. I dalloj
> realizueshmërinë, performancën e matur dhe optimalitetin matematikor, ndërsa
> mënyrat shtesë të Golfers i prezantoj veçmas nga algoritmi bazë.

## 13. Pyetje për ushtrim

Provo t’u përgjigjesh pa e shikuar kodin ose përgjigjet në pjesën e fundit.

1. Cili është dallimi ndërmjet një variable Sudoku, domenit të saj dhe gjendjes së tabelës?
2. A është zeroja pjesë e domenit të zgjidhjes së Sudoku? Pse ruhet në tabelë?
3. Pse një tabelë e pjesshme me zero konflikte nuk është domosdoshmërisht zgjidhje?
4. Çfarë e bën algoritmin tonë të Sudoku BFS dhe jo DFS?
5. Çfarë duhet të zhbëjë saktësisht backtracking te Golfers?
6. Pse BFS nuk fiton përparësi nga kërkimi i një zgjidhjeje më të cekët në modelin tonë Sudoku?
7. Pse fiksimi i rreshtit dhe kolonës së parë e ndryshon thellësinë e kërkimit te katrori latin?
8. A provon kufiri i radhës se një Sudoku me 55 qeliza bosh është i pazgjidhshëm?
9. Çfarë provon se njëmbëdhjetë javë Golfers janë të pamundura? Çfarë provon se dhjetë janë të mundura?
10. Cili është dallimi ndërmjet rezultatit nëntëjavor të mënyrës shtesë dhe rezultatit të publikuar dhjetëjavor?
11. Pse gjendjet e përsëritura paraqiten si gjethe me referencë në pemët e gjeneruara?
12. Pse dy Sudoku me të njëjtin numër qelizash bosh mund të kenë kohë të ndryshme ekzekutimi?

## 14. Përgjigjet

1. Variabla është vendimi për numrin e një qelize; domeni është 1..9; gjendja
   është tabela e tërë e pjesshme, me shumë qeliza të caktuara dhe të pacaktuara.
2. Jo. Zeroja shënon një qelizë të pacaktuar dhe nuk është numër i lejueshëm në
   Sudoku të përfunduar.
3. Vendimet bosh ende duhet të plotësohen. Duhet të vlejnë edhe kërkesa si
   ruajtja e numrave fillestarë. Vetëm zero konflikte mbi të dhënat e pjesshme
   nuk mjafton.
4. Zgjerohet tabela më e vjetër në radhën FIFO, në vend që të ndiqet një degë
   rekursive deri në fund.
5. Përbërja e grupit dhe informacioni i çifteve që është shtuar nga ajo zgjedhje.
   Nëse rikthehet vetëm njëra prej tyre, kërkimi i degëve të tjera dëmtohet.
6. Çdo zgjidhje kërkon mbushjen e të gjitha e qelizave fillimisht bosh. Prandaj
   të gjitha zgjidhjet kanë thellësi e.
7. Kufiri i tabelës caktohet para kërkimit, duke lënë `(n−1)²` qeliza të lira në
   vend të n². Thellësia numëron caktimet që bën vetë kërkimi.
8. Jo. Vetëm tregon se u arrit kufiri i zgjedhur për radhën. Tabelat tona të
   gjeneruara për matje kanë plotësime sipas mënyrës së ndërtimit.
9. Një lojtar ka 31 partnerë të mundshëm dhe i duhen tre të rinj për javë, pra
   lejohen më së shumti dhjetë javë. Plani dhjetëjavor i verifikuar veçmas
   provon se ky numër arrihet. Së bashku provojnë maksimumin.
10. Nëntë javët gjenerohen lokalisht nga një mënyrë shtesë e udhëhequr nga
    struktura matematikore. Dhjetë javët janë dëshmi e publikuar me burim të
    deklaruar dhe nuk u gjetën nga DFS ynë.
11. Rrugë të ndryshme mund të arrijnë të njëjtën gjendje. Referencat ruajnë
    informacionin e kalimeve dhe shmangin zgjerimin e përsëritur dhe ciklet.
12. Vendndodhja dhe vlerat e të dhënave fillestare ndryshojnë zgjedhjet e
    lejueshme dhe degët pa vazhdim. Numri i qelizave bosh përshkruan vetëm
    njërën veçori të hyrjes.
