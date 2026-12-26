using System.Globalization;

const string TransactionFile = "transactions.xlsx";

ExcelTransactionLog transactionLog;
try
{
    transactionLog = new ExcelTransactionLog(TransactionFile);
}
catch (Exception e) when (e is IOException or UnauthorizedAccessException)
{
    Console.Error.WriteLine($"{TransactionFile} cannot be created: {e.Message}");
    return 1;
}

Account? account = null;
while (account is null)
{
    if (ReadAmount("Initial balance: ") is not { } initialBalance)
    {
        Console.Error.WriteLine("No initial balance was entered.");
        return 1;
    }

    try
    {
        account = new Account(initialBalance);
    }
    catch (ArgumentOutOfRangeException)
    {
        Console.WriteLine(string.Create(
            CultureInfo.InvariantCulture, $"Cannot open an account with the balance {initialBalance}."));
    }
}

while (ReadAmount("Withdrawal (empty line to quit): ") is { } withdrawal)
{
    try
    {
        account.Withdraw(withdrawal);
    }
    catch (ArgumentOutOfRangeException)
    {
        Console.WriteLine(string.Create(
            CultureInfo.InvariantCulture, $"Cannot withdraw {withdrawal}. Balance: {account.Balance}"));
        continue;
    }

    Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"Balance: {account.Balance}"));

    try
    {
        transactionLog.Append(new Transaction(DateTime.Now, withdrawal, account.Balance));
    }
    catch (Exception e) when (e is IOException or UnauthorizedAccessException)
    {
        Console.Error.WriteLine($"The withdrawal was not written to {TransactionFile}: {e.Message}");
        return 1;
    }
}

return 0;

// Returns null on an empty line or at the end of the input.
static decimal? ReadAmount(string prompt)
{
    while (true)
    {
        Console.Write(prompt);
        var line = Console.ReadLine();

        if (string.IsNullOrWhiteSpace(line))
        {
            return null;
        }

        if (decimal.TryParse(line, NumberStyles.Float, CultureInfo.InvariantCulture, out var amount))
        {
            return amount;
        }

        Console.WriteLine("Please enter a number, for example 20.50.");
    }
}
