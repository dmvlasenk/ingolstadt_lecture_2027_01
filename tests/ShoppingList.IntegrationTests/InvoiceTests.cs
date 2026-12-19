namespace ShoppingList.IntegrationTests;

/// <summary>
/// Runs the whole program on a real input file.
/// Contract: the invoice goes to standard output, warnings go to standard error.
/// </summary>
public sealed class InvoiceTests : IDisposable
{
    private readonly string _inputFile = Path.GetTempFileName();

    public void Dispose() => File.Delete(_inputFile);

    [Fact]
    public void ValidList_PrintsInvoiceWithLineCostsAndTotal()
    {
        var (invoice, warnings) = Run(
            "Milk, 2.20, 2l",
            "Apples, 3.50, 1.5kg",
            "Bread, 1.80, 1");

        Assert.Equal(
            [
                "Milk, 2.20, 2l, 4.40",
                "Apples, 3.50, 1.5kg, 5.25",
                "Bread, 1.80, 1, 1.80",
                "Total: 11.45",
            ],
            invoice);
        Assert.Empty(warnings);
    }

    [Fact]
    public void InvalidLines_AreReportedAndLeftOutOfInvoice()
    {
        var (invoice, warnings) = Run(
            "Milk, -2.20, 2l",
            "Bread 1.80, 2");

        Assert.Equal(
            [
                "line 1 skipped: invalid price: '-2.20'",
                "line 2 skipped: expected 3 fields, found 2",
            ],
            warnings);
        Assert.Equal(["Total: 0.00"], invoice);
    }

    private (string[] Invoice, string[] Warnings) Run(params string[] inputLines)
    {
        File.WriteAllLines(_inputFile, inputLines);

        var originalOut = Console.Out;
        var originalError = Console.Error;
        using var output = new StringWriter();
        using var error = new StringWriter();
        try
        {
            Console.SetOut(output);
            Console.SetError(error);
            Program.Main([_inputFile]);
        }
        finally
        {
            Console.SetOut(originalOut);
            Console.SetError(originalError);
        }

        return (Lines(output), Lines(error));
    }

    private static string[] Lines(StringWriter writer) =>
        writer.ToString().Split(Environment.NewLine, StringSplitOptions.RemoveEmptyEntries);
}
