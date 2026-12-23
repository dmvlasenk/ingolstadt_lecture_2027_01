namespace ShoppingList.Data;

/// <summary>The goods to buy, in input order.</summary>
public sealed class ShoppingList
{
    private readonly List<Good> _goods = [];

    public IReadOnlyList<Good> Goods => _goods;

    public decimal Total => _goods.Sum(good => good.Cost);

    public void Add(Good good) => _goods.Add(good);
}
