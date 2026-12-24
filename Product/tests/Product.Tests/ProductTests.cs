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


    [Fact(DisplayName = "TotalPrice ist UnitPrice mal Quantity")]
    public void TotalPrice_IsUnitPriceTimesQuantity()
    {
        var product = new Product { Name = "Milk", UnitPrice = 2, Quantity = 3 };

        Assert.Equal(6, product.TotalPrice);
    }

}
