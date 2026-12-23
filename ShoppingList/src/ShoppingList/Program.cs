using ShoppingList.Reading;
using ShoppingList.Reports;

namespace ShoppingList;

public static class Program
{
    private const int Success = 0;
    private const int Failure = 1;

    public static int Main(string[] args)
    {
        if (args.Length != 1)
        {
            Console.Error.WriteLine("usage: ShoppingList <shopping-list-file>");
            return Failure;
        }

        try
        {
            using var input = new StreamReader(args[0]);
            var parser = new ShoppingListParser(input, Console.Error);
            var report = new ShoppingListReport(Console.Out);

            var shoppingList = parser.Read();
            report.Write(shoppingList);
            return Success;
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            Console.Error.WriteLine($"cannot read shopping list: {exception.Message}");
            return Failure;
        }
    }
}
