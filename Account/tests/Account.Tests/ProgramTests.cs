using System.Diagnostics;
using ClosedXML.Excel;

/// <summary>Tests of the console program: they run it with the given input in a temporary folder.</summary>
public sealed class ProgramTests : IDisposable
{
    private readonly string _folder = Directory.CreateTempSubdirectory("AccountTests").FullName;

    public void Dispose() => Directory.Delete(_folder, recursive: true);

    [Theory(DisplayName = "Unzulässige Abhebung: Meldung statt Absturz, danach geht es weiter")]
    [InlineData("-300", "Cannot withdraw -300. Balance: 100")]
    [InlineData("0", "Cannot withdraw 0. Balance: 100")]
    [InlineData("100.01", "Cannot withdraw 100.01. Balance: 100")]
    public void InvalidWithdrawal_IsReportedAndProgramContinues(string withdrawal, string message)
    {
        var (exitCode, output) = RunProgram("100", withdrawal, "30", "");

        Assert.Equal(0, exitCode);
        Assert.Contains(message, output);
        Assert.Contains("Balance: 70", output);
        Assert.Equal([30m], ReadWithdrawals());
    }

    [Fact(DisplayName = "Negativer Anfangssaldo: Meldung statt Absturz, danach neue Eingabe")]
    public void NegativeInitialBalance_IsReportedAndAskedAgain()
    {
        var (exitCode, output) = RunProgram("-5", "100", "30", "");

        Assert.Equal(0, exitCode);
        Assert.Contains("Cannot open an account with the balance -5.", output);
        Assert.Contains("Balance: 70", output);
    }

    private (int ExitCode, string Output) RunProgram(params string[] inputLines)
    {
        var startInfo = new ProcessStartInfo("dotnet", [typeof(Account).Assembly.Location])
        {
            WorkingDirectory = _folder,
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
        };
        using var process = Process.Start(startInfo)!;

        foreach (var line in inputLines)
        {
            process.StandardInput.WriteLine(line);
        }

        process.StandardInput.Close();
        var output = process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        return (process.ExitCode, output);
    }

    private List<decimal> ReadWithdrawals()
    {
        using var workbook = new XLWorkbook(Path.Combine(_folder, "transactions.xlsx"));
        return workbook.Worksheets.Single().RowsUsed().Skip(1)
            .Select(row => row.Cell(2).GetValue<decimal>())
            .ToList();
    }
}
