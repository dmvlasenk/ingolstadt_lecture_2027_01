# Probevorlesung Ingolstadt

Slide decks for the trial lecture and the C# example program used in them.

| Path | Content |
|---|---|
| `ShoppingList` | The example program: a shopping list that prints an invoice; see [ShoppingList/README.md](ShoppingList/README.md) |
| `Product` | A small class example for the Design by Contract slides; see [Product/README.md](Product/README.md) |
| `Account` | A small console program that simulates withdrawals at a cash machine; see [Account/README.md](Account/README.md) |
| `ppt` | Slide decks (one folder per deck) and the scripts that build and preview them |
| `.claude/rules` | Coding rules: SOLID, modules, tests, C# conventions |
| `.editorconfig` | Code style for the whole repository |

## Slides

Every deck lives in its own folder `ppt/projects/<deck>/`, so several decks can be worked on in parallel:

```
ppt/scripts/deck_style.py              shared style: palette, fonts, sizes, layout grid, drawing helpers
ppt/scripts/deck_cli.py                shared command line: --slide, --insert, --delete, --all, --preview, backups
ppt/scripts/render_slides.ps1          slide previews for one deck
ppt/scripts/publish.py                 copies the decks to Google Drive
ppt/tests/                             tests of the scripts
ppt/projects/<deck>/build.py           the slides of this deck
ppt/projects/<deck>/<deck>.pptx        the generated deck
ppt/projects/<deck>/backup/            copies made before every write (not in git)
ppt/projects/<deck>/preview/NN.png     rendered slides (not in git)
```

Decks: `Contract` and `Architecture` (started from the `modularization` and `ThirdParties` decks
of the München lecture).
To start a new deck, copy the `build.py` of an existing deck into a new folder; the `.pptx`
is named after the folder.

Requires Python 3 and `python-pptx`. Install once:

```powershell
python -m pip install --user python-pptx
```

### Building a deck

```powershell
$project = "Contract"   # or "Architecture"
python ppt/projects/$project/build.py --slide 3     # rebuild only slide 3, keep the others as they are
python ppt/projects/$project/build.py --insert 3    # add new slide 3, keep the others as they are
python ppt/projects/$project/build.py --delete 13 14  # remove slides 13 and 14 (drop them from SLIDES too)
python ppt/projects/$project/build.py --all         # rebuild the whole deck
python ppt/projects/$project/build.py --preview $env:TEMP\deck.pptx   # build into another file, deck untouched

#Open the deck in PowerPoint:
start ppt\projects\$project\$project.pptx 

#Slide previews
powershell -ExecutionPolicy Bypass -File ppt/scripts/render_slides.ps1 -Deck $project
```

Before every write the current deck is copied to `ppt/projects/<deck>/backup/`.
Without `--slide`, `--insert`, `--delete` or `--all` the script refuses to overwrite an existing deck.

Slides edited by hand in PowerPoint are overwritten when they are rebuilt.
Copy such edits into the script before running `--all` or `--slide` for that slide.


PowerPoint locks the file it has open, so a rebuild would fail while the deck
is open. Open a temporary copy instead and reopen it after each rebuild:

```powershell
$v = "$env:TEMP\$($project)_$(Get-Date -f HHmmss).pptx"; Copy-Item ppt\projects\$project\$project.pptx $v; start $v
```

### Slide previews

`ppt/scripts/render_slides.ps1 -Deck <deck>` renders every slide to `ppt/projects/<deck>/preview/NN.png` (1600 × 900)
through PowerPoint (requires Microsoft PowerPoint; works while the deck is open):

```powershell
powershell -ExecutionPolicy Bypass -File ppt/scripts/render_slides.ps1 -Deck $project
```

### Publishing the decks

`ppt/scripts/publish.py` copies `ppt/projects/<deck>/<deck>.pptx` into
`cv_bewerbung\current\2026_10_ingolstadt\probe_vorlesung` below the local Google Drive folder
(the target folder must exist). The Google Drive folder is read from the environment variable
`GOOGLE_DRIVE`; the script stops with an error if it is not set. Set it once per machine,
then restart the terminal (and VS Code):

```powershell
[Environment]::SetEnvironmentVariable("GOOGLE_DRIVE", "c:\Users\<user>\Meine Ablage\", "User")
```

Copies keep the deck's file name and overwrite older ones.
Without `--deck` every deck is copied:

```powershell
python ppt/scripts/publish.py                         # all decks
python ppt/scripts/publish.py --deck $project         # one deck
python ppt/scripts/publish.py --deck Contract Architecture
```

A copy that is open in PowerPoint is locked: close it and run the script again.

Tests: `python -m unittest discover -s ppt/tests`
