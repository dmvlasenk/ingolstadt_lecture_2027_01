/// <summary>A withdrawal that has been carried out.</summary>
/// <param name="Time">Local time of the withdrawal.</param>
/// <param name="Withdrawal">The amount withdrawn.</param>
/// <param name="Balance">The balance after the withdrawal.</param>
internal sealed record Transaction(DateTime Time, decimal Withdrawal, decimal Balance);
