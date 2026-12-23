namespace ContractExample.Tests;

public sealed class GoodTests
{
    [Fact]
    public void NewGood_IsEmpty()
    {
        var good = new Good();

        Assert.Equal("", good.Name);
        Assert.Equal(0, good.UnitPrice);
        Assert.Equal(0, good.Quantity);
    }

    [Fact]
    public void Setters_ChangeTheValuesAndTheTotalPrice()
    {
        var good = new Good();

        good.Name = "Apples";
        good.UnitPrice = 3.5;
        good.Quantity = 1.5;
        good.Initialize();

        Assert.Equal("Apples", good.Name);
        Assert.Equal(3.5, good.UnitPrice);
        Assert.Equal(1.5, good.Quantity);
        Assert.Equal(5.25, good.TotalPrice);
    }

    [Theory]
    [InlineData("")]
    [InlineData(null)]
    public void EmptyName_IsRejectedAndLeavesTheGoodUnchanged(string? name)
    {
        var good = new Good { Name = "Milk" };

        Assert.ThrowsAny<ArgumentException>(() => good.Name = name!);

        Assert.Equal("Milk", good.Name);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(-0.01)]
    [InlineData(double.NaN)]
    public void InvalidUnitPrice_IsRejectedAndLeavesTheGoodUnchanged(double unitPrice)
    {
        var good = new Good { UnitPrice = 2 };

        Assert.Throws<ArgumentOutOfRangeException>("UnitPrice", () => good.UnitPrice = unitPrice);

        Assert.Equal(2, good.UnitPrice);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(-0.01)]
    [InlineData(double.NaN)]
    public void InvalidQuantity_IsRejectedAndLeavesTheGoodUnchanged(double quantity)
    {
        var good = new Good { Quantity = 3 };

        Assert.Throws<ArgumentOutOfRangeException>("Quantity", () => good.Quantity = quantity);

    }

    [Fact]
    public void Initialize_WithoutValues_ReportsTheViolatedInvariant()
    {
        var good = new Good();

        var error = Assert.Throws<InvalidOperationException>(() => good.Initialize());

        Assert.Equal("Invariant violated: UnitPrice > 0", error.Message);
    }

    [Fact]
    public void Initialize_WithoutQuantity_ReportsTheViolatedInvariant()
    {
        var good = new Good { UnitPrice = 2 };

        var error = Assert.Throws<InvalidOperationException>(() => good.Initialize());

        Assert.Equal("Invariant violated: Quantity > 0", error.Message);
    }

    [Fact]
    public void Initialize_WithoutName_ReportsTheViolatedInvariant()
    {
        var good = new Good { UnitPrice = 2, Quantity = 3 };

        var error = Assert.Throws<InvalidOperationException>(() => good.Initialize());

        Assert.Equal("Invariant violated: Name is not empty", error.Message);
    }

    [Fact]
    public void BeforeInitialization_ReadingTheTotalPriceThrows()
    {
        var good = new Good { UnitPrice = 2, Quantity = 3 };

        Assert.Throws<InvalidOperationException>(() => good.TotalPrice);
    }

    [Fact]
    public void AfterInitialization_EachChangeRecalculatesTheTotalPrice()
    {
        var good = new Good { Name = "Milk", UnitPrice = 2, Quantity = 3 };

        good.Initialize();
        Assert.Equal(6, good.TotalPrice);

        good.UnitPrice = 4;
        Assert.Equal(12, good.TotalPrice);

        good.Quantity = 5;
        Assert.Equal(20, good.TotalPrice);
    }

    [Fact]
    public void IsInitialized_IsTrueOnlyAfterInitialize()
    {
        var good = new Good { Name = "Milk", UnitPrice = 2, Quantity = 3 };
        Assert.False(good.IsInitialized);

        good.Initialize();

        Assert.True(good.IsInitialized);
    }

    [Fact]
    public void FailedInitialize_LeavesTheGoodUninitialized()
    {
        var good = new Good { UnitPrice = 2, Quantity = 3 };

        Assert.Throws<InvalidOperationException>(() => good.Initialize());

        Assert.False(good.IsInitialized);
        Assert.Throws<InvalidOperationException>(() => good.TotalPrice);
    }
}
