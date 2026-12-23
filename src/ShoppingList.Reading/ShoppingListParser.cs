using System.Diagnostics.CodeAnalysis;
using System.Globalization;

namespace ShoppingList.Reading;

// Inside the namespace, so that "ShoppingList" means the class and not the root namespace
using ShoppingList.Data;

/// <summary>
/// Reads a shopping list with lines of the form "item, price per unit, quantity".
/// Invalid lines are skipped and reported as warnings.
/// </summary>
public sealed class ShoppingListParser(TextReader input, TextWriter warnings)
{
    private const int FieldCount = 3;
    private const NumberStyles NumberFormat = NumberStyles.AllowLeadingSign | NumberStyles.AllowDecimalPoint;

    public ShoppingList Read()
    {
        var shoppingList = new ShoppingList();
        var lineNumber = 0;

        while (input.ReadLine() is { } line)
        {
            lineNumber++;
            if (string.IsNullOrWhiteSpace(line))
            {
                continue;
            }

            if (TryParseGood(line, out var good, out var error))
            {
                shoppingList.Add(good);
            }
            else
            {
                warnings.WriteLine(string.Create(
                    CultureInfo.InvariantCulture,
                    $"line {lineNumber} skipped: {error}"));
            }
        }

        return shoppingList;
    }

    private static bool TryParseGood(
        string line,
        [NotNullWhen(true)] out Good? good,
        [NotNullWhen(false)] out string? error)
    {
        good = null;
        error = null;

        var fields = line.Split(',').Select(field => field.Trim()).ToArray();
        if (fields.Length != FieldCount)
        {
            error = string.Create(
                CultureInfo.InvariantCulture,
                $"expected {FieldCount} fields, found {fields.Length}");
            return false;
        }

        var (name, priceText, quantityText) = (fields[0], fields[1], fields[2]);
        if (name.Length == 0)
        {
            error = "missing item name";
            return false;
        }

        if (!TryParseNumber(priceText, out var unitPrice) || unitPrice < 0)
        {
            error = $"invalid price: '{priceText}'";
            return false;
        }

        if (!TryParseQuantity(quantityText, out var quantity, out var unit))
        {
            error = $"invalid quantity: '{quantityText}'";
            return false;
        }

        good = Good.Create(name, unitPrice, quantity, unit);
        return true;
    }

    /// <summary>Splits a quantity such as "1.5kg" into its number and its optional unit.</summary>
    private static bool TryParseQuantity(string text, out decimal quantity, out string unit)
    {
        var unitStart = text.Length;
        while (unitStart > 0 && char.IsLetter(text[unitStart - 1]))
        {
            unitStart--;
        }

        unit = text[unitStart..];
        return TryParseNumber(text[..unitStart].Trim(), out quantity) && quantity > 0;
    }

    private static bool TryParseNumber(string text, out decimal number) =>
        decimal.TryParse(text, NumberFormat, CultureInfo.InvariantCulture, out number);
}
