namespace ContractExample;

/// <summary>A product with its price per unit and its quantity.</summary>
public sealed class Product
{
    private bool _initialized;

    public Product()
    {
    }

    public string Name { get; set; } = "";

    /// <exception cref="ArgumentOutOfRangeException">The value is negative or zero.</exception>
    public double UnitPrice
    {
        get;
        set
        {
            ArgumentOutOfRangeException.ThrowIfNegativeOrZero(value, nameof(UnitPrice));
            field = value;
            RecalculateTotalPrice();
        }
    }

    /// <exception cref="ArgumentOutOfRangeException">The value is negative or zero.</exception>
    public double Quantity
    {
        get;
        set
        {
            ArgumentOutOfRangeException.ThrowIfNegativeOrZero(value, nameof(Quantity));
            field = value;
            RecalculateTotalPrice();
        }
    }

    /// <summary>The unit price times the quantity; 0 until <see cref="Initialize"/> is called.</summary>
    public double TotalPrice { get; private set; }

    /// <summary>Calculates the total price and keeps it up to date from now on.</summary>
    public void Initialize()
    {
        _initialized = true;
        RecalculateTotalPrice();
    }

    private void RecalculateTotalPrice()
    {
        if (!_initialized)
        {
            return;
        }

        TotalPrice = UnitPrice * Quantity;
        CheckInvariants();
    }

    private void CheckInvariants()
    {
        if (!_initialized)
        {
            return;
        }
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(UnitPrice);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(Quantity);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(TotalPrice);
    }
}
