/// <summary>A bank account with its current balance.</summary>
internal sealed class Account
{
    public Account(decimal initialBalance)
    {
        Balance = initialBalance;
    }

    /// <summary>The current balance.</summary>
    public decimal Balance { get; }

    /// <summary>Returns the account after the amount has been withdrawn.</summary>
    public Account Withdraw(decimal amount) => new(Balance - amount);
}
