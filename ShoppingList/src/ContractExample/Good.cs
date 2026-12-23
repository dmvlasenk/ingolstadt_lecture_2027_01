namespace ContractExample;

/// <summary>A good with its price per unit and its quantity.</summary>
public sealed class Good
{
    private bool _initialized;
    private double _totalPrice;

    public Good()
    {
    }

    /// <exception cref="ArgumentException">The value is null or empty.</exception>
    public string Name
    {
        get;
        set
        {
            ArgumentException.ThrowIfNullOrEmpty(value, nameof(Name));
            field = value;
        }
    } = "";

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

    /// <summary>Whether <see cref="Initialize"/> has completed successfully.</summary>
    public bool IsInitialized => _initialized;

    /// <summary>The unit price times the quantity.</summary>
    /// <exception cref="InvalidOperationException"><see cref="Initialize"/> has not been called.</exception>
    public double TotalPrice
    {
        get
        {
            if (!_initialized)
            {
                throw new InvalidOperationException($"Call {nameof(Initialize)} before reading {nameof(TotalPrice)}.");
            }

            return _totalPrice;
        }
    }

    /// <summary>Calculates the total price and keeps it up to date from now on.</summary>
    public void Initialize()
    {
        _initialized = true;
        try
        {
            RecalculateTotalPrice();
        }
        catch
        {
            _initialized = false;
            throw;
        }
    }

    private void RecalculateTotalPrice()
    {
        if (!_initialized)
        {
            return;
        }

        _totalPrice = UnitPrice * Quantity;
        CheckInvariants();
    }

    private void CheckInvariants()
    {
        if (!_initialized)
        {
            return;
        }
        if (!(UnitPrice > 0))
        {
            throw new InvalidOperationException("Invariant violated: UnitPrice > 0");
        }
        if (!(Quantity > 0))
        {
            throw new InvalidOperationException("Invariant violated: Quantity > 0");
        }
        if (!(_totalPrice > 0))
        {
            throw new InvalidOperationException("Invariant violated: TotalPrice > 0");
        }
        if (string.IsNullOrEmpty(Name))
        {
            throw new InvalidOperationException("Invariant violated: Name is not empty");
        }
    }
}
