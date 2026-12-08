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
| `raptor-corre` `-aspetta` `-frena` `-ruggisce` | Raptor | mascotte | 50 × 33–34 | larga 50, non 64 |
| `raptor-dorme` | Raptor | mascotte | 48 × 10 | larga 48, non 64 |
| `mimus-tv` | Auror TV | mascotte | 48 × 36 | larga 48, non 64 |
| `mimus` | Mimus | icona | 40 × 30 | oltre 32, stile pieno senza spazi |
| `quetza` | Quetza | icona | 54 × 21 | oltre 32, stile pieno senza spazi |

Le pose di Raptor sono estratte dal primo fotogramma delle GIF in
`raptor/backend/public/img/raptor/`, Mimus TV dalla GIF di Auror TV,
Mimus e Quetza dai loro `make-icon.py`, l'impronta da
`raptor/scripts/make-icon.py`, il raptor piumato da
`raptor-64-pixel.json`.
