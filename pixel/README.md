# AUROR pixel

Icone e mascotte in pixel delle app ranzaWARE (Raptor, Quetza, Mimus,
Auror TV) raccolte in un posto solo, con una regola e un generatore.

## Regola

| | Griglia | Soggetto |
| --- | --- | --- |
| **Icona** (app, favicon, notifiche) | 32 × 32 | largo 24–32 pixel |
| **Mascotte** (splash, stati vuoti, saluto) | libera | largo 64 pixel |

Sempre:

- **Pixel quadrati, un colore solo.** Lo sprite è monocromatico e prende il
  colore dal tema (`currentColor`, cioè `--text`). Chiaro: inchiostro su
  card. Scuro: quasi bianco su scuro. E-ink: nero su bianco.
- **Spazio tra i pixel = 1/8 della cella.** Su una cella di 8 px sono 7
  accesi e 1 vuoto.
- **Solo pixel accesi.** Niente griglia spenta di sfondo.
- **Scala intera.** Ogni pixel dello sprite è un numero intero di pixel
  dello schermo; in raster `image-rendering: pixelated`, in SVG
  `shape-rendering: crispEdges`.
- **Gli accenti non fanno parte dello sprite.** Le Z del sonno, le note di
  Mimus o il lampo del ruggito sono un livello a parte, con il loro colore.

Perché 32 e 64: sul telefono l'icona è 48 dp con una zona sicura di circa
30 dp, quindi a 32 ogni pixel resta almeno 1 dp e si legge ancora come
pixel; oltre diventa una macchia. Una mascotte occupa 150–300 dp, e a 64
c'è spazio per cresta, occhio e artigli.

## Pose base di ogni mascotte

Ogni app-dinosauro ha un'icona e una mascotte con queste cinque pose, ognuna
legata a uno stato dell'app. Nomi dei file: `<app>-<posa>`.

| Posa | Quando si vede | Animazione |
| --- | --- | --- |
| `aspetta` | home, attesa lunga | respira, sbatte gli occhi, muove la coda |
| `muove` | sincronizzazione, caricamento | corre (o vola, per Quetza), in loop |
| `dorme` | niente da fare, stato vuoto, offline | respiro lento, Z nel colore d'accento |
| `festeggia` | lavoro finito, successo | ruggito, cuore o salto, una volta |
| `saluta` | primo avvio, login | entra, si ferma e saluta, una volta |

## Cosa c'è e cosa manca

| App | Animale | Icona 32 | aspetta | muove | dorme | festeggia | saluta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Raptor | Velociraptor | ✅ impronta | ✅ | ✅ corre | ✅ | ✅ ruggisce | ✅ corre, frena, ruggisce |
| Mimus | Gallimimus | ⚠️ 40, pieno | ❌ | ✅ corre | ✅ | ✅ cuore | ❌ |
| Quetza | Quetzalcoatlus | ⚠️ 54, pieno | ❌ | ✅ vola | ❌ | ❌ | ✅ «HI» |
| Stego | Stegosauro | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Tanys | Tanystropheus | ❌ lettera T | ❌ | ❌ | ❌ | ❌ | ❌ |

⚠️ = c'è ma non rispetta la regola. Le mascotte di Mimus e Quetza sono a
pixel pieni senza spazio e più strette di 64: vanno portate alla regola
come è stato fatto per Raptor. Auror e Auror TV non sono dinosauri:
Auror TV usa Mimus come mascotte.

## Come si usa

Uno sprite è un file di testo in `sprites/`: `X` = pixel acceso, qualsiasi
altro carattere = spento. Le righe con `#` sono metadati (`app`, `kind`:
`icon` o `mascot`, `note`).

```
python3 pixel/render.py
```

Per ogni sprite scrive `svg/<id>.svg` (un solo path, `fill=currentColor`,
segue il tema) e `png/<id>.png` (anteprima chiaro + scuro), più
`sheet.png` con tutto insieme. Per ogni sprite dice se rispetta la regola.

In pagina:

```html
<span class="aurorPixel" style="width: 128px"><!-- contenuto di svg/raptor-impronta.svg --></span>
```

## Stato

| Sprite | App | Tipo | Misura | Regola |
| --- | --- | --- | --- | --- |
| `raptor-impronta` | Raptor | icona | 25 × 28 | ok, è l'icona in uso |
| `raptor-piumato-64` | Raptor | mascotte | 64 × 40 | ok |
| `raptor-corre` `-aspetta` `-frena` `-ruggisce` | Raptor | mascotte | 64 × 42–43 | ok, portate a 64 |
| `raptor-dorme` | Raptor | mascotte | 62 × 13 | ok, stessa scala delle altre pose (sdraiato è più corto) |
| `mimus-tv` | Auror TV | mascotte | 48 × 36 | larga 48, non 64 |
| `mimus` | Mimus | icona | 40 × 30 | oltre 32, stile pieno senza spazi |
| `quetza` | Quetza | icona | 54 × 21 | oltre 32, stile pieno senza spazi |

### Mascotte di Raptor a 64

Le cinque pose sono la mascotte già in app (larga 50), portata a 64 con la
stessa scala per tutte, così cambiando posa non cambia la misura. Ogni
pixel pieno si allarga col vicino più prossimo; i dettagli sottili (cresta,
denti, frange della coda) restano di un pixel, così non si ingrossano.

`gif/raptor-<posa>-chiaro.gif` e `-scuro.gif` hanno tutti i fotogrammi e
gli stessi tempi delle originali, con cella di 8 px e 1 px di spazio
(1/8). Gli accenti, cioè le Z del sonno e il ruggito ambra, restano nel
loro colore. In pagina si mostrano a metà (larghe circa 256 px), così
sugli schermi ad alta densità ogni pixel è netto. Le GIF di Raptor in app
non sono state toccate.

Le altre fonti: Mimus TV dalla GIF di Auror TV, Mimus e Quetza dai loro
`make-icon.py`, l'impronta da `raptor/scripts/make-icon.py`, il raptor
piumato da `raptor-64-pixel.json`.
