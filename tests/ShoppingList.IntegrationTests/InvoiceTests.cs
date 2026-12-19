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

    [Theory]
    [InlineData("Milk, 2.20, two", "line 1 skipped: invalid quantity: 'two'")]
    [InlineData("Milk, 2.20, 0l", "line 1 skipped: invalid quantity: '0l'")]
    [InlineData("Milk, 2.20, 1 1.5l", "line 1 skipped: invalid quantity: '1 1.5l'")]
    [InlineData("Milk, cheap, 2l", "line 1 skipped: invalid price: 'cheap'")]
    [InlineData(" , 2.20, 2l", "line 1 skipped: missing item name")]
    public void InvalidField_IsReported(string line, string expectedWarning)
    {
        var (invoice, warnings) = Run(line);

        Assert.Equal([expectedWarning], warnings);
        Assert.Equal(["Total: 0.00"], invoice);
    }

    [Fact]
    public void BlankLines_AreIgnoredButCounted()
    {
        var (invoice, warnings) = Run("Bread, 1.80, 1", "", "Milk");

        Assert.Equal(["line 3 skipped: expected 3 fields, found 1"], warnings);
        Assert.Equal(["Bread, 1.80, 1, 1.80", "Total: 1.80"], invoice);
    }

    [Fact]
    public void Total_IsTheSumOfThePrintedLineCosts()
    {
        var (invoice, _) = Run("Nuts, 0.05, 0.5kg", "Tea, 0.05, 0.5kg");

        Assert.Equal(
            ["Nuts, 0.05, 0.5kg, 0.03", "Tea, 0.05, 0.5kg, 0.03", "Total: 0.06"],
            invoice);
    }

    [Fact]
    public void MissingFile_IsReportedWithoutInvoice()
    {
        File.Delete(_inputFile);

        var (invoice, errors) = RunProgram(_inputFile);

        Assert.Empty(invoice);
        Assert.StartsWith("cannot read shopping list:", Assert.Single(errors));
    }

    [Fact]
    public void MissingArgument_PrintsUsage()
    {
        var (invoice, errors) = RunProgram();

        Assert.Empty(invoice);
        Assert.Equal(["usage: ShoppingList <shopping-list-file>"], errors);
    }

    private (string[] Invoice, string[] Warnings) Run(params string[] inputLines)
    {
        File.WriteAllLines(_inputFile, inputLines);
        return RunProgram(_inputFile);
    }

    private static (string[] Invoice, string[] Errors) RunProgram(params string[] args)
    {
        var originalOut = Console.Out;
        var originalError = Console.Error;
        using var output = new StringWriter();
        using var error = new StringWriter();
        try
        {
            Console.SetOut(output);
            Console.SetError(error);
            Program.Main(args);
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
