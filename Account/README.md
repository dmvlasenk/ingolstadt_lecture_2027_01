# Account

A small C# console program that simulates withdrawing money at a cash machine. The class `Account` holds the balance and contains all the account logic. Every withdrawal is written to an Excel file.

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

Numbers use a decimal point. If an input is not a number, or the initial balance is negative, the program asks again. If a withdrawal is not possible (zero, negative or more than the balance), the program says so, leaves the balance unchanged and asks for the next withdrawal.

Every withdrawal is added as a row (time, withdrawal, balance after it) to `transactions.xlsx` in the current folder. The file is overwritten at every start of the program, so it only contains the withdrawals of the last run; copy it first if you want to keep it. Excel itself is not needed. If the file cannot be written, for example because it is open in Excel, the program reports this (at the start, or for the withdrawal that is missing in the file) and ends with exit code 1.

Run the tests:

```shell
dotnet test Account.slnx
```

## Behaviour

| Member | Behaviour |
|---|---|
| `Balance` | The current balance; can only be changed by `Withdraw` |
| `Withdraw(withdrawal)` | Sets the new balance: `Balance` = `Balance` − `withdrawal` |

`Account` checks its preconditions: `initialBalance >= 0` and `0 < withdrawal <= Balance`. A call that violates them throws an `ArgumentOutOfRangeException` and leaves the balance unchanged. The console program catches this exception and prints a message, so the rules are only in `Account`. The postconditions are checked with `Debug.Assert`, so only in debug builds: a violation would be a bug in `Account` itself.

## Project structure

| Path | Content |
|---|---|
| `src/Account/Account.cs` | The `Account` class with the account logic |
| `src/Account/Transaction.cs` | A withdrawal that has been carried out |
| `src/Account/ExcelTransactionLog.cs` | Writes transactions to the Excel file, with the library [ClosedXML](https://github.com/ClosedXML/ClosedXML) |
| `src/Account/Program.cs` | Console input and output |
| `tests/Account.Tests` | Tests of `Account`, `ExcelTransactionLog` and the console program, with German display names |
| `../.editorconfig` | Code style for the whole repository |
