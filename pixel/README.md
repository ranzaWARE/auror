# AUROR pixel

Icone e mascotte in pixel delle app ranzaWARE (Raptor, Quetza, Mimus,
Auror TV) raccolte in un posto solo, con una regola e un generatore.

## Regola

| | Griglia | Soggetto |
| --- | --- | --- |
| **Icona** (app, favicon, notifiche) | 32 × 32 | largo 24–32 pixel |
| **Mascotte** (splash, stati vuoti, saluto) | libera | largo 48 pixel |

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

Perché 32 e 48: sul telefono l'icona è 48 dp con una zona sicura di circa
30 dp, quindi a 32 ogni pixel resta almeno 1 dp e si legge ancora come
pixel; oltre diventa una macchia. Le mascotte nascono tutte tra 48 e 54
(Raptor 50, Mimus 48, Quetza 54): a 48 restano i loro pixel, senza
ingrandire o ridisegnare, e c'è ancora spazio per cresta, occhio e artigli.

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
| Raptor | Velociraptor | ✅ impronta | ✅ | ✅ corre | ✅ sulla schiena, zampe in aria | ✅ ruggisce | ✅ corre, frena, ruggisce |
| Mimus | Gallimimus | ✅ | ✅ | ✅ corre | ✅ | ✅ balla, cuore | ✅ corre, «HI» |
| Quetza | Quetzalcoatlus | ✅ | ✅ plana | ✅ vola | ✅ plana a occhi chiusi | ✅ becco aperto, cuore | ✅ «HI» |
| Stego | Stegosauro | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Tanys | Tanystropheus | ❌ lettera T | ❌ | ❌ | ❌ | ❌ | ❌ |

Auror e Auror TV non sono dinosauri: Auror TV usa Mimus come mascotte.

## Da dove vengono

Le mascotte sono i pixel delle app, non ridisegnati. Per arrivare a 48 si
tolgono intere colonne (e righe) che ripetono la vicina in tutti i
fotogrammi, con `pxscale.drop_frames`: niente ricampionamento, quindi becchi,
denti, occhi e artigli restano pixel per pixel. Gli accenti (Z, cuori, «HI»,
ruggito) restano della loro misura e si spostano soltanto.

Raptor ha in più alcune correzioni approvate una per una: schiena curva,
coda più lunga, due braccia piegate e separate, artiglio a falce alzato sul
piede, niente pixel sciolti in bocca. Quando dorme è sulla schiena con le
zampe in aria e la testa dell'app capovolta, a bocca aperta.

| Generatore | Parte da |
| --- | --- |
| `tools/make-raptor.py <raptor>` | GIF della mascotte in app, larga 50, con le correzioni |
| `tools/make-raptor.py <raptor> --app` | le stesse pose nel formato dell'app Raptor (cella 4, tela 63×38), da copiare in `backend/public/img/raptor` |
| `tools/make-mimus.py <auror-tv>` | Mimus 2.0 di `scripts/auror-mimus-music.py`, largo 48, com'è |
| `tools/make-quetza.py <quetza> <auror-tv>` | `docs/make-icon.py` di Quetza, largo 54 |
| `tools/make-icons.py` | icone attuali di Mimus (40) e Quetza (54), rimpicciolite a 32 |

Le GIF sono in `gif/<app>-<posa>-chiaro.gif` e `-scuro.gif`, cella 8 px
con 1 px di spazio, sfondo trasparente. In pagina si mostrano a metà, così
sugli schermi ad alta densità ogni pixel è netto. Le app non sono state
toccate. `mimus`, `quetza` e `mimus-tv` in `sprites/` sono i disegni di
partenza (`kind: origine`).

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
