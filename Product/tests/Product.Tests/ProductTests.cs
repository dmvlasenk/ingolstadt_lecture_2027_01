public sealed class ProductTests
{
    [Fact]
    public void Properties_CanBeSetFromOutside()
    {
        var product = new Product();

        product.Name = "Apples";
        product.UnitPrice = 3.5;
        product.Quantity = 1.5;

        Assert.Equal("Apples", product.Name);
        Assert.Equal(3.5, product.UnitPrice);
        Assert.Equal(1.5, product.Quantity);
    }

    [Fact]
    public void BeforeInitialization_ReadingTheTotalPriceThrows()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };

        Assert.Throws<InvalidOperationException>(() => product.TotalPrice);
    }

    [Fact]
    public void AfterInitialization_TotalPriceIsUnitPriceTimesQuantity()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };

        product.Initialize();

        Assert.Equal(6, product.TotalPrice);
    }

    [Fact]
    public void AfterInitialization_TotalPriceFollowsLaterChanges()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };
        product.Initialize();

        product.UnitPrice = 4;
        Assert.Equal(12, product.TotalPrice);

        product.Quantity = 5;
        Assert.Equal(20, product.TotalPrice);
    }
}
