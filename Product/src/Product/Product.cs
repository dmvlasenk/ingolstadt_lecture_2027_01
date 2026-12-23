/// <summary>A product with its price per unit and its quantity.</summary>
internal sealed class Product
{
    private bool _initialized;

    public string Name { get; set; } = "";

    public double UnitPrice { get; set; }

    public double Quantity { get; set; }

    /// <summary>Whether <see cref="Initialize"/> has been called.</summary>
    public bool IsInitialized => _initialized;

    /// <summary>The unit price times the quantity.</summary>
    /// <exception cref="InvalidOperationException"><see cref="Initialize"/> has not been called.</exception>
    public double TotalPrice => _initialized
        ? UnitPrice * Quantity
        : throw new InvalidOperationException($"Call {nameof(Initialize)} before reading {nameof(TotalPrice)}.");

    /// <summary>Marks the product as ready, so that <see cref="TotalPrice"/> can be calculated.</summary>
    public void Initialize() => _initialized = true;
}
