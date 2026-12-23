namespace ShoppingList.Data;

/// <summary>One item of the shopping list.</summary>
public sealed record Good
{
    private Good(string name, decimal unitPrice, decimal quantity, string unit)
    {
        Name = name;
        UnitPrice = unitPrice;
        Quantity = quantity;
        Unit = unit;
    }

    public string Name { get; }

    public decimal UnitPrice { get; }

    public decimal Quantity { get; }

    /// <summary>Unit of the quantity, for example "kg"; empty for pieces.</summary>
    public string Unit { get; }

    /// <summary>Cost rounded to cents, so that the printed costs add up to the total.</summary>
    public decimal Cost => Math.Round(UnitPrice * Quantity, 2, MidpointRounding.AwayFromZero);

    public static Good Create(string name, decimal unitPrice, decimal quantity, string unit)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(name);
        ArgumentOutOfRangeException.ThrowIfNegative(unitPrice);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(quantity);

        return new Good(name, unitPrice, quantity, unit);
    }
}
