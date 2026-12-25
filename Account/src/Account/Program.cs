using System.Globalization;

if (ReadAmount("Initial balance: ") is not { } initialBalance)
{
    Console.Error.WriteLine("No initial balance was entered.");
    return 1;
}

var account = new Account(initialBalance);

while (ReadAmount("Withdrawal (empty line to quit): ") is { } amount)
{
    account = account.Withdraw(amount);
    Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"Balance: {account.Balance}"));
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
