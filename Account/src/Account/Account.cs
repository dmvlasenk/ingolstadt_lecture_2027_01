using System.Diagnostics;

/// <summary>A bank account with its current balance.</summary>
/// <remarks>Invariant: <c>Balance >= 0</c>.</remarks>
internal sealed class Account
{
    private decimal _balance;

    /// <summary>Opens an account with the given balance.</summary>
    /// <param name="initialBalance">Precondition: <c>initialBalance >= 0</c>.</param>
    /// <remarks>Postcondition: <c>Balance == initialBalance</c>.</remarks>
    /// <exception cref="ArgumentOutOfRangeException">The precondition is violated.</exception>
    public Account(decimal initialBalance)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(initialBalance);

        SetBalance(initialBalance);

        Debug.Assert(Balance == initialBalance, "Postcondition: Balance == initialBalance");
    }

    /// <summary>The current balance.</summary>
    public decimal Balance => _balance;

    /// <summary>Subtracts the withdrawal from the balance.</summary>
    /// <param name="withdrawal">Precondition: <c>0 &lt; withdrawal &lt;= Balance</c>.</param>
    /// <remarks>Postcondition: <c>Balance == old Balance - withdrawal</c>.</remarks>
    /// <exception cref="ArgumentOutOfRangeException">
    /// The precondition is violated; the balance is unchanged.
    /// </exception>
    public void Withdraw(decimal withdrawal)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(withdrawal);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(withdrawal, Balance);

        var oldBalance = Balance;

        SetBalance(Balance - withdrawal);

        Debug.Assert(Balance == oldBalance - withdrawal, "Postcondition: Balance == old Balance - withdrawal");
    }

    private void SetBalance(decimal balance)
    {
        _balance = balance;
    }
}
