# C# coding rules

These add to the rules in `coding-principles.md`.

- Pass dependencies through the constructor; create and connect objects only in `Program.cs`.
- Domain types are immutable (`record`); use `decimal` for money.
- Parse and format with `CultureInfo.InvariantCulture`.
- Classes are `sealed` and `internal` unless there is a reason otherwise.
- Run the tests with `dotnet test ShoppingList/ShoppingList.slnx`.
