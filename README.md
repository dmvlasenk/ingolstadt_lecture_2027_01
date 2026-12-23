# Shopping List

A C# console program that reads a shopping list from a text file, adds the cost of each item and prints the total.

## Example

Each input line has three fields: item, price per unit, quantity. The quantity may have a unit.

```text
Milk, 2.20, 2l
Apples, 3.50, 1.5kg
Bread, 1.80, 1
```

The invoice repeats each line with its cost and ends with the total:

```text
Milk, 2.20, 2l, 4.40
Apples, 3.50, 1.5kg, 5.25
Bread, 1.80, 1, 1.80
Total: 11.45
```

### Invalid lines

An invalid line is left out of the invoice and reported as a warning. The rest of the list is still processed.

| Input line | Warning |
|---|---|
| `Milk, -2.20, 2l` | `line 1 skipped: invalid price: '-2.20'` |
| `Bread 1.80, 2` | `line 2 skipped: expected 3 fields, found 2` |

Blank lines are ignored. The invoice goes to standard output, warnings go to standard error. The input file is not changed.

## Usage

Requires the [.NET 11 SDK](https://dotnet.microsoft.com/download).

Run the program with the path to a shopping list:

```shell
dotnet run --project src/ShoppingList -- shopping-list.txt
```

Run the tests:

```shell
dotnet test ShoppingList.slnx
```

## Project structure

| Path | Content |
|---|---|
| `src/ShoppingList` | The console program; connects the modules |
| `src/ShoppingList.Data` | Data module: the shopping list and its products |
| `src/ShoppingList.Reading` | Reading module: turns input text into a shopping list |
| `src/ShoppingList.Reports` | Reports module: writes the invoice |
| `tests/ShoppingList.IntegrationTests` | Tests that run the whole program as a separate process |
| `tests/ShoppingList.IntegrationTests/data` | Test cases in the `success` and `fail` subfolders, one test per `<case>.in`: expected invoice in `<case>.out`, expected warnings in `<case>.err` (none if missing) |
| `ppt` | Slide decks (one folder per deck) and the scripts that build and preview them |
| `.claude/rules` | Coding rules: SOLID, modules, tests, C# conventions |
| `.editorconfig`, `Directory.Build.props` | Code style; every warning fails the build |

The reading and reports modules depend only on the data module, not on each other. The data module depends on nothing.

### Classes

| Module | Class | Responsibility |
|---|---|---|
| `ShoppingList` | `Program` | Connects the objects and runs them |
| `ShoppingList.Data` | `ShoppingList` | Holds the products and calculates the total |
| `ShoppingList.Data` | `Product` | Holds the data of one item and calculates its cost |
| `ShoppingList.Reading` | `ShoppingListParser` | Reads the shopping list and reports invalid lines |
| `ShoppingList.Reports` | `ShoppingListReport` | Writes the invoice |

## Slides

Every deck lives in its own folder `ppt/projects/<deck>/`, so several decks can be worked on in parallel:

```
ppt/scripts/deck_style.py              shared style: palette, fonts, sizes, layout grid, drawing helpers
ppt/scripts/deck_cli.py                shared command line: --slide, --insert, --delete, --all, --preview, backups
ppt/scripts/render_slides.ps1          slide previews for one deck
ppt/scripts/publish.py                 copies the decks into another folder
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

`ppt/scripts/publish.py <folder>` copies `ppt/projects/<deck>/<deck>.pptx` into `<folder>`
(the folder must exist). Copies keep the deck's file name and overwrite older ones.
Without `--deck` every deck is copied:

```powershell
$dest = "c:\Users\Dmitry\Google Drive\cv_bewerbung\current\2026_10_ingolstadt\probe_vorlesung"
python ppt/scripts/publish.py $dest                         # all decks
python ppt/scripts/publish.py $dest --deck $project         # one deck
python ppt/scripts/publish.py $dest --deck Contract Architecture
```

A copy that is open in PowerPoint is locked: close it and run the script again.
