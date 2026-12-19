namespace ShoppingList.Data;

/// <summary>The products to buy, in input order.</summary>
public sealed class ShoppingList
{
    private readonly List<Product> _products = [];

    public IReadOnlyList<Product> Products => _products;

    public decimal Total => _products.Sum(product => product.Cost);

    public void Add(Product product) => _products.Add(product);
}
