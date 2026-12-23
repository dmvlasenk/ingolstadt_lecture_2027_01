using System.Globalization;

namespace ShoppingList.Reports;

// Inside the namespace, so that "ShoppingList" means the class and not the root namespace
using ShoppingList.Data;

/// <summary>Writes the invoice: one line per good with its cost, then the total.</summary>
public sealed class ShoppingListReport(TextWriter output)
{
    public void Write(ShoppingList shoppingList)
    {
        foreach (var good in shoppingList.Goods)
        {
            output.WriteLine(string.Create(
                CultureInfo.InvariantCulture,
                $"{good.Name}, {good.UnitPrice}, {good.Quantity}{good.Unit}, {good.Cost:F2}"));
        }

        output.WriteLine(string.Create(CultureInfo.InvariantCulture, $"Total: {shoppingList.Total:F2}"));
    }
}
