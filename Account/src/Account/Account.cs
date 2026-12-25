/// <summary>A bank account with its current balance.</summary>
internal sealed class Account
{
    public Account(decimal initialBalance)
    {
        Balance = initialBalance;
    }

    /// <summary>The current balance.</summary>
    public decimal Balance { get; private set; }

    /// <summary>Subtracts the withdrawal from the balance.</summary>
    public void Withdraw(decimal withdrawal)
    {
        Balance = Balance - withdrawal;
    }
}
