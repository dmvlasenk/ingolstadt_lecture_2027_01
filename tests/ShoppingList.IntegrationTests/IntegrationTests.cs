using System.Diagnostics;

namespace ShoppingList.IntegrationTests;

/// <summary>
/// Runs the real ShoppingList program as a separate process.
/// Contract: the invoice goes to standard output, warnings go to standard error.
/// </summary>
/// <remarks>
/// Every <c>data/&lt;group&gt;/&lt;case&gt;.in</c> (groups: <c>success</c>, <c>fail</c>) is one test case: the program must exit with 0
/// and print <c>&lt;case&gt;.out</c>; standard error must match <c>&lt;case&gt;.err</c>
/// if it exists, or be empty. Line endings and surrounding whitespace are ignored.
/// </remarks>
public sealed class IntegrationTests
{
    private const string DataDirectory = "data";
    private static readonly TimeSpan _timeout = TimeSpan.FromSeconds(30);

    public static TheoryData<string> Cases()
    {
        var cases = new TheoryData<string>();
        var directory = Path.Combine(AppContext.BaseDirectory, DataDirectory);
        foreach (var input in Directory.GetFiles(directory, "*.in", SearchOption.AllDirectories).Order())
        {
            // Relative path without extension, e.g. "success/HappyPath"
            var relative = Path.GetRelativePath(directory, input);
            cases.Add(Path.ChangeExtension(relative, null).Replace('\\', '/'));
        }

        return cases;
    }

    [Theory]
    [MemberData(nameof(Cases))]
    public void ReportMatchesReference(string caseName)
    {
        var basePath = Path.Combine(AppContext.BaseDirectory, DataDirectory, caseName);

        var result = RunProgram(basePath + ".in");

        Assert.True(result.ExitCode == 0, $"exit code {result.ExitCode}, stderr:\n{result.Error}");
        Assert.Equal(ReadExpected(basePath + ".err"), Normalize(result.Error));
        Assert.Equal(ReadExpected(basePath + ".out"), Normalize(result.Output));
    }

    [Fact]
    public void ErrorNoArgs()
    {
        var result = RunProgram();

        Assert.NotEqual(0, result.ExitCode);
        Assert.Equal("usage: ShoppingList <shopping-list-file>", Normalize(result.Error));
        Assert.Empty(result.Output);
    }

    [Fact]
    public void ErrorMissingFile()
    {
        var missingFile = Path.Combine(AppContext.BaseDirectory, DataDirectory, "does_not_exist.txt");

        var result = RunProgram(missingFile);

        Assert.NotEqual(0, result.ExitCode);
        Assert.StartsWith("cannot read shopping list:", Normalize(result.Error));
        Assert.Empty(result.Output);
    }

    private sealed record ProgramResult(int ExitCode, string Output, string Error);

    /// <summary>Starts the built program with "dotnet ShoppingList.dll" and waits for it.</summary>
    private static ProgramResult RunProgram(params string[] args)
    {
        var startInfo = new ProcessStartInfo(DotnetHost())
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
        };
        startInfo.ArgumentList.Add(Path.Combine(AppContext.BaseDirectory, "ShoppingList.dll"));
        foreach (var arg in args)
        {
            startInfo.ArgumentList.Add(arg);
        }

        using var process = Process.Start(startInfo)
            ?? throw new InvalidOperationException("cannot start the ShoppingList program");
        var output = process.StandardOutput.ReadToEndAsync();
        var error = process.StandardError.ReadToEndAsync();
        if (!process.WaitForExit(_timeout))
        {
            process.Kill(entireProcessTree: true);
            throw new TimeoutException($"ShoppingList did not finish within {_timeout}");
        }

        return new ProgramResult(process.ExitCode, output.Result, error.Result);
    }

    /// <summary>The dotnet host that runs the tests, or "dotnet" from the PATH.</summary>
    private static string DotnetHost() =>
        Environment.GetEnvironmentVariable("DOTNET_HOST_PATH") is { Length: > 0 } host ? host : "dotnet";

    private static string ReadExpected(string path) =>
        File.Exists(path) ? Normalize(File.ReadAllText(path)) : string.Empty;

    private static string Normalize(string text) => text.ReplaceLineEndings("\n").Trim();
}
