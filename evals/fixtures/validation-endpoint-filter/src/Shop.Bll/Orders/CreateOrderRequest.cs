namespace Shop.Bll.Orders;
public record CreateOrderRequest(Guid CustomerId, List<OrderLine> Lines, string? Note);
public record OrderLine(Guid ProductId, int Quantity);
public record UpdateOrderRequest(Guid OrderId, string? Note);
