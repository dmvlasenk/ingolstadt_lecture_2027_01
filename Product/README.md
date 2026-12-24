# Product

A small C# example for the Design by Contract slides: the class `Product` holds a name, a price per unit and a quantity, and calculates the total price once it has been initialized.

## Example

```csharp
var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };

product.Initialize();

Console.WriteLine(product.TotalPrice); // 6
```

### Behaviour

| Member | Before `Initialize()` | After `Initialize()` |
|---|---|---|
| `Name`, `UnitPrice`, `Quantity` | Can be read and set | Can be read and set |
| `IsInitialized` | `false` | `true` |
| `TotalPrice` | Throws `InvalidOperationException` | `UnitPrice` × `Quantity`, follows later changes |

`Product` does not check its values: an empty name or a negative price is accepted. The `Good` class in [`ShoppingList/src/ContractExample`](../ShoppingList/src/ContractExample) is the version that rejects invalid values.

## Usage

Requires the [.NET 11 SDK](https://dotnet.microsoft.com/download).

In this folder, run the tests:

```shell
dotnet test Product.slnx
```

Run the tests and show the name of each one:

```shell
dotnet test Product.slnx --logger "console;verbosity=normal"
```

Run the console program, which asks for the name, unit price and quantity and prints the total price:

```shell
dotnet run --project src/Product
```

```text
Name: Milk
Unit price: 2.5
Quantity: 3
Total Price Milk: 7.5
```

Numbers use a decimal point. If an input is not a number, the program asks again.

## Project structure

| Path | Content |
|---|---|
| `src/Product/Product.cs` | The `Product` class |
| `src/Product/Program.cs` | Console program that reads a product and prints its total price |
| `tests/Product.Tests` | Unit tests of `Product`, with German display names |
| `../.editorconfig` | Code style for the whole repository |
