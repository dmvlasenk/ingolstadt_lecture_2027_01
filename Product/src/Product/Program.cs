using System.Globalization;

var product = new Product
{
    Name = ReadText("Name: "),
    UnitPrice = ReadNumber("Unit price: "),
    Quantity = ReadNumber("Quantity: "),
};

product.Initialize();

Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"Total Price {product.Name}: {product.TotalPrice:G15}"));

static string ReadText(string prompt)
{
    Console.Write(prompt);
    return Console.ReadLine() ?? "";
}

static double ReadNumber(string prompt)
{
    while (true)
    {
        Console.Write(prompt);
        var line = Console.ReadLine();

        if (line is null)
        {
            Console.Error.WriteLine("The input ended before all values were entered.");
            Environment.Exit(1);
        }

        if (double.TryParse(line, NumberStyles.Float, CultureInfo.InvariantCulture, out var number) && double.IsFinite(number))
        {
            return number;
        }

        Console.WriteLine("Please enter a number, for example 2.5.");
    }
}
