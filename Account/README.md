# Account

A small C# console program that simulates withdrawing money at a cash machine. The class `Account` holds the balance and contains all the account logic.

## Usage

Requires the [.NET 11 SDK](https://dotnet.microsoft.com/download).

In this folder, run the console program. It asks for the initial balance and then for any number of withdrawals, and prints the balance after each one:

```shell
dotnet run --project src/Account
```

```text
Initial balance: 2000
Withdrawal (empty line to quit): 30.50
Balance: 1969.50
Withdrawal (empty line to quit): 20
Balance: 1949.50
Withdrawal (empty line to quit):
```

Numbers use a decimal point. If an input is not a number, the program asks again.

Run the tests:

```shell
dotnet test Account.slnx
```

## Behaviour

| Member | Behaviour |
|---|---|
| `Balance` | The current balance; can only be changed by `Withdraw` |
| `Withdraw(withdrawal)` | Sets the new balance: `Balance` = `Balance` − `withdrawal` |

`Account` checks its preconditions: `initialBalance >= 0` and `0 < withdrawal <= Balance`. A call that violates them throws an `ArgumentOutOfRangeException` and leaves the balance unchanged. The console program does not catch this exception, so it ends with an error. The postconditions are checked with `Debug.Assert`, so only in debug builds: a violation would be a bug in `Account` itself.

## Project structure

| Path | Content |
|---|---|
| `src/Account/Account.cs` | The `Account` class with the account logic |
| `src/Account/Program.cs` | Console input and output |
| `tests/Account.Tests` | Unit tests of `Account`, with German display names |
| `../.editorconfig` | Code style for the whole repository |
