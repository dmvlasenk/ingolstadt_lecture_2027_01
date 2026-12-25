/// <summary>
/// Tests derived from the contract of <see cref="Account"/>. The contract does
/// not say what happens when a precondition is violated; these tests expect that the call is
/// rejected with an <see cref="ArgumentException"/> and leaves the balance as it was.
/// </summary>
public sealed class AccountTests
{

    // Precondition: initialBalance >= 0
    public static TheoryData<decimal> ValidInitialBalances => new()
    {
        0m,                 // smallest allowed value
        100m,
        1234.56m,
    };

    // Precondition: 0 < withdrawal <= Balance; columns: initialBalance, withdrawal, expected Balance
    public static TheoryData<decimal, decimal, decimal> ValidWithdrawals => new()
    {
        { 100m, 30.50m, 69.50m },
        { 100m, 100m, 0m },         // upper limit: the whole balance
    };

    // Violates initialBalance >= 0
    public static TheoryData<decimal> InvalidInitialBalances => new()
    {
        -100m
    };

    // Violates 0 < withdrawal <= Balance; columns: initialBalance, withdrawal
    public static TheoryData<decimal, decimal> InvalidWithdrawals => new()
    {
        { 100m, 0m },       // lower limit, not allowed itself
        { 100m, -50m },
        { 100m, 100.01m },  // just above the upper limit
        { 2000m, 2500m },
    };

    [Theory(DisplayName = "Konstruktor: Balance == initialBalance")]
    [MemberData(nameof(ValidInitialBalances))]
    public void Constructor_SetsBalanceToInitialBalance(decimal initialBalance)
    {
        var account = new Account(initialBalance);

        Assert.Equal(initialBalance, account.Balance);
    }

    [Theory(DisplayName = "Withdraw: Balance == old Balance – withdrawal")]
    [MemberData(nameof(ValidWithdrawals))]
    public void Withdraw_SubtractsWithdrawalFromBalance(
        decimal initialBalance, decimal withdrawal, decimal expectedBalance)
    {
        var account = new Account(initialBalance);

        account.Withdraw(withdrawal);

        Assert.Equal(expectedBalance, account.Balance);
    }

    [Fact(DisplayName = "Withdraw: jede Abhebung verringert den Saldo um den abgehobenen Betrag")]
    public void Withdraw_SeveralTimes_SubtractsEveryWithdrawal()
    {
        var account = new Account(100m);

        account.Withdraw(30m);
        Assert.Equal(70m, account.Balance);

        account.Withdraw(20m);
        Assert.Equal(50m, account.Balance);

        account.Withdraw(50m);      // exactly the rest
        Assert.Equal(0m, account.Balance);
    }

    [Theory(DisplayName = "Konstruktor: verletzte Vorbedingung wird abgelehnt")]
    [MemberData(nameof(InvalidInitialBalances))]
    public void Constructor_PreconditionViolated_Throws(decimal initialBalance)
    {
        Assert.ThrowsAny<ArgumentException>(() => new Account(initialBalance));
    }

    [Theory(DisplayName = "Withdraw: verletzte Vorbedingung wird abgelehnt, Balance bleibt gleich")]
    [MemberData(nameof(InvalidWithdrawals))]
    public void Withdraw_PreconditionViolated_ThrowsAndKeepsBalance(
        decimal initialBalance, decimal withdrawal)
    {
        var account = new Account(initialBalance);

        Assert.ThrowsAny<ArgumentException>(() => account.Withdraw(withdrawal));

        Assert.Equal(initialBalance, account.Balance);
    }
}
