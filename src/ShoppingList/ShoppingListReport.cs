using System.Globalization;

namespace ShoppingList;

/// <summary>Writes the invoice: one line per product with its cost, then the total.</summary>
internal sealed class ShoppingListReport(TextWriter output)
{
    public void Write(ShoppingList shoppingList)
    {
        foreach (var product in shoppingList.Products)
        {
            output.WriteLine(string.Create(
                CultureInfo.InvariantCulture,
                $"{product.Name}, {product.UnitPrice}, {product.Quantity}{product.Unit}, {product.Cost:F2}"));
        }

        output.WriteLine(string.Create(CultureInfo.InvariantCulture, $"Total: {shoppingList.Total:F2}"));
    }
}
