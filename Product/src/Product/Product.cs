/// <summary>A product with its price per unit and its quantity.</summary>
internal sealed class Product
{
    public string Name { get; set; } = "";

    public double UnitPrice { get; set; }

    public double Quantity { get; set; }

    /// <summary>The unit price times the quantity.</summary>
    public double TotalPrice => UnitPrice * Quantity;
}
