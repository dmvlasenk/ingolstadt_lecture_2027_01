public sealed class AccountTests
{
    [Fact(DisplayName = "Ein neues Konto hat den Anfangssaldo")]
    public void Balance_IsInitialBalance()
    {
        var account = new Account(100m);

        Assert.Equal(100m, account.Balance);
    }

    [Fact(DisplayName = "Withdraw zieht den Betrag vom Saldo ab")]
    public void Withdraw_SubtractsAmountFromBalance()
    {
        var account = new Account(100m);

        account.Withdraw(30.50m);

        Assert.Equal(69.50m, account.Balance);
    }

    [Fact(DisplayName = "Mehrere Abhebungen werden nacheinander abgezogen")]
    public void Withdraw_SeveralTimes_SubtractsEveryAmount()
    {
        var account = new Account(100m);

        account.Withdraw(30m);
        account.Withdraw(20m);

        Assert.Equal(50m, account.Balance);
    }
}
