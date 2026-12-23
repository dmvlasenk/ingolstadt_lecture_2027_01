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

In this folder, run the program with the path to a shopping list:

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
| `src/ShoppingList.Data` | Data module: the shopping list and its goods |
| `src/ShoppingList.Reading` | Reading module: turns input text into a shopping list |
| `src/ShoppingList.Reports` | Reports module: writes the invoice |
| `tests/ShoppingList.IntegrationTests` | Tests that run the whole program as a separate process |
| `tests/ShoppingList.IntegrationTests/data` | Test cases in the `success` and `fail` subfolders, one test per `<case>.in`: expected invoice in `<case>.out`, expected warnings in `<case>.err` (none if missing) |
| `src/ContractExample` | The `Good` class of the Design by Contract slides |
| `tests/ContractExample.Tests` | Unit tests of `ContractExample` |
| `Directory.Build.props`, `../.editorconfig` | Code style; every warning fails the build |

The reading and reports modules depend only on the data module, not on each other. The data module depends on nothing.

### Classes

| Module | Class | Responsibility |
|---|---|---|
| `ShoppingList` | `Program` | Connects the objects and runs them |
| `ShoppingList.Data` | `ShoppingList` | Holds the goods and calculates the total |
| `ShoppingList.Data` | `Good` | Holds the data of one item and calculates its cost |
| `ShoppingList.Reading` | `ShoppingListParser` | Reads the shopping list and reports invalid lines |
| `ShoppingList.Reports` | `ShoppingListReport` | Writes the invoice |
