using ClosedXML.Excel;

/// <summary>Writes transactions to an Excel file, one row per transaction.</summary>
internal sealed class ExcelTransactionLog
{
    private const string AmountFormat = "0.00##";

    private readonly string _path;

    /// <summary>Creates the file with only the header row; an existing file is overwritten.</summary>
    /// <param name="path">The .xlsx file.</param>
    /// <exception cref="IOException">The file cannot be accessed, for example because it is open in Excel.</exception>
    public ExcelTransactionLog(string path)
    {
        _path = path;

        using var workbook = CreateWorkbook();
        workbook.SaveAs(path);
    }

    /// <summary>Adds the transaction below the existing rows and saves the file.</summary>
    /// <exception cref="IOException">The file cannot be accessed, for example because it is open in Excel.</exception>
    public void Append(Transaction transaction)
    {
        using var workbook = new XLWorkbook(_path);
        var sheet = workbook.Worksheet(1);
        var row = sheet.Row(sheet.LastRowUsed()!.RowNumber() + 1);

        row.Cell(1).SetValue(transaction.Time).Style.DateFormat.Format = "yyyy-mm-dd hh:mm:ss";
        row.Cell(2).SetValue(transaction.Withdrawal).Style.NumberFormat.Format = AmountFormat;
        row.Cell(3).SetValue(transaction.Balance).Style.NumberFormat.Format = AmountFormat;

        workbook.SaveAs(_path);
    }

    private static XLWorkbook CreateWorkbook()
    {
        var workbook = new XLWorkbook();
        var sheet = workbook.AddWorksheet("Transactions");

        sheet.Cell(1, 1).Value = "Time";
        sheet.Cell(1, 2).Value = "Withdrawal";
        sheet.Cell(1, 3).Value = "Balance";
        sheet.Row(1).Style.Font.Bold = true;
        sheet.Column(1).Width = 20;
        sheet.Columns(2, 3).Width = 14;

        return workbook;
    }
}
