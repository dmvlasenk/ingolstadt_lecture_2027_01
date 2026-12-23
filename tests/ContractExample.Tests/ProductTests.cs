namespace ContractExample.Tests;

public sealed class ProductTests
{
    [Fact]
    public void NewProduct_IsEmpty()
    {
        var product = new Product();

        Assert.Equal("", product.Name);
        Assert.Equal(0, product.UnitPrice);
        Assert.Equal(0, product.Quantity);
    }

    [Fact]
    public void Setters_ChangeTheValuesAndTheTotalPrice()
    {
        var product = new Product();

        product.Name = "Apples";
        product.UnitPrice = 3.5;
        product.Quantity = 1.5;
        product.Initialize();

        Assert.Equal("Apples", product.Name);
        Assert.Equal(3.5, product.UnitPrice);
        Assert.Equal(1.5, product.Quantity);
        Assert.Equal(5.25, product.TotalPrice);
    }

    [Theory]
    [InlineData("")]
    [InlineData(null)]
    public void EmptyName_IsRejectedAndLeavesTheProductUnchanged(string? name)
    {
        var product = new Product { Name = "Milk" };

        Assert.ThrowsAny<ArgumentException>(() => product.Name = name!);

        Assert.Equal("Milk", product.Name);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(-0.01)]
    [InlineData(double.NaN)]
    public void InvalidUnitPrice_IsRejectedAndLeavesTheProductUnchanged(double unitPrice)
    {
        var product = new Product { UnitPrice = 2 };

        Assert.Throws<ArgumentOutOfRangeException>("UnitPrice", () => product.UnitPrice = unitPrice);

        Assert.Equal(2, product.UnitPrice);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(-0.01)]
    [InlineData(double.NaN)]
    public void InvalidQuantity_IsRejectedAndLeavesTheProductUnchanged(double quantity)
    {
        var product = new Product { Quantity = 3 };

        Assert.Throws<ArgumentOutOfRangeException>("Quantity", () => product.Quantity = quantity);

    }

    [Fact]
    public void Initialize_WithoutValues_ReportsTheViolatedInvariant()
    {
        var product = new Product();

        var error = Assert.Throws<InvalidOperationException>(() => product.Initialize());

        Assert.Equal("Invariant violated: UnitPrice > 0", error.Message);
    }

    [Fact]
    public void Initialize_WithoutQuantity_ReportsTheViolatedInvariant()
    {
        var product = new Product { UnitPrice = 2 };

        var error = Assert.Throws<InvalidOperationException>(() => product.Initialize());

        Assert.Equal("Invariant violated: Quantity > 0", error.Message);
    }

    [Fact]
    public void Initialize_WithoutName_ReportsTheViolatedInvariant()
    {
        var product = new Product { UnitPrice = 2, Quantity = 3 };

        var error = Assert.Throws<InvalidOperationException>(() => product.Initialize());

        Assert.Equal("Invariant violated: Name is not empty", error.Message);
    }

    [Fact]
    public void BeforeInitialization_ReadingTheTotalPriceThrows()
    {
        var product = new Product { UnitPrice = 2, Quantity = 3 };

        Assert.Throws<InvalidOperationException>(() => product.TotalPrice);
    }

    [Fact]
    public void AfterInitialization_EachChangeRecalculatesTheTotalPrice()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };

        product.Initialize();
        Assert.Equal(6, product.TotalPrice);

        product.UnitPrice = 4;
        Assert.Equal(12, product.TotalPrice);

        product.Quantity = 5;
        Assert.Equal(20, product.TotalPrice);
    }
}
