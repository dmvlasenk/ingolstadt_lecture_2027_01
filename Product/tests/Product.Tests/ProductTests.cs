public sealed class ProductTests
{
    [Fact(DisplayName = "Name, UnitPrice und Quantity können gesetzt werden")]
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

    [Fact(DisplayName = "Lesen von TotalPrice vor Initialize() löst InvalidOperationException aus")]
    public void BeforeInitialization_ReadingTheTotalPriceThrows()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };

        Assert.Throws<InvalidOperationException>(() => product.TotalPrice);
    }

    [Fact(DisplayName = "TotalPrice wird nach dem Aufruf von Initialize() berechnet")]
    public void AfterInitialization_TotalPriceIsUnitPriceTimesQuantity()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };

        product.Initialize();

        Assert.Equal(6, product.TotalPrice);
    }

    [Fact(DisplayName = "TotalPrice wird aktualisiert, wenn sich UnitPrice oder Quantity ändert")]
    public void AfterInitialization_TotalPriceFollowsLaterChanges()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };
        product.Initialize();

        product.UnitPrice = 4;
        Assert.Equal(12, product.TotalPrice);

        product.Quantity = 5;
        Assert.Equal(20, product.TotalPrice);
    }

    [Fact(DisplayName = "IsInitialized ist erst nach dem Aufruf von Initialize() true")]
    public void IsInitialized_IsTrueOnlyAfterInitialize()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };
        Assert.False(product.IsInitialized);

        product.Initialize();

        Assert.True(product.IsInitialized);
    }
}
