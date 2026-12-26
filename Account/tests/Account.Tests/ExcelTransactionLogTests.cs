using ClosedXML.Excel;

/// <summary>Tests of <see cref="ExcelTransactionLog"/>: they read the written file back.</summary>
public sealed class ExcelTransactionLogTests : IDisposable
{
    private static readonly Transaction First = new(new DateTime(2027, 1, 15, 10, 30, 5), 30.50m, 1969.50m);
    private static readonly Transaction Second = new(new DateTime(2027, 1, 15, 10, 31, 0), 20m, 1949.50m);

    private readonly string _folder = Directory.CreateTempSubdirectory("AccountTests").FullName;

    private string FilePath => Path.Combine(_folder, "transactions.xlsx");

    public void Dispose() => Directory.Delete(_folder, recursive: true);

    [Fact(DisplayName = "Konstruktor: neue Datei enthält nur die Kopfzeile")]
    public void Constructor_NewFile_WritesOnlyHeader()
    {
        _ = new ExcelTransactionLog(FilePath);

        using var workbook = new XLWorkbook(FilePath);
        var header = workbook.Worksheets.Single().Row(1);
        Assert.Equal(
            ["Time", "Withdrawal", "Balance"],
            header.CellsUsed().Select(cell => cell.GetString()));
        Assert.Empty(ReadTransactions());
    }

    [Fact(DisplayName = "Append: jede Transaktion steht in einer eigenen Zeile, in der richtigen Reihenfolge")]
    public void Append_SeveralTimes_WritesOneRowPerTransaction()
    {
        var log = new ExcelTransactionLog(FilePath);

        log.Append(First);
        log.Append(Second);

        Assert.Equal([First, Second], ReadTransactions());
    }

    [Fact(DisplayName = "Konstruktor: Transaktionen früherer Programmläufe werden überschrieben")]
    public void Constructor_ExistingFile_RemovesEarlierTransactions()
    {
        new ExcelTransactionLog(FilePath).Append(First);

        _ = new ExcelTransactionLog(FilePath);

        Assert.Empty(ReadTransactions());
    }

    [Fact(DisplayName = "Append: gesperrte Datei führt zu IOException und bleibt unverändert")]
    public void Append_FileLocked_ThrowsIOExceptionAndKeepsFile()
    {
        var log = new ExcelTransactionLog(FilePath);
        log.Append(First);

        using (new FileStream(FilePath, FileMode.Open, FileAccess.ReadWrite, FileShare.None))
        {
            Assert.ThrowsAny<IOException>(() => log.Append(Second));
        }

        Assert.Equal([First], ReadTransactions());
    }

    private List<Transaction> ReadTransactions()
    {
        using var workbook = new XLWorkbook(FilePath);
        return workbook.Worksheets.Single().RowsUsed().Skip(1)
            .Select(row => new Transaction(
                row.Cell(1).GetDateTime(),
                row.Cell(2).GetValue<decimal>(),
                row.Cell(3).GetValue<decimal>()))
            .ToList();
    }
}
