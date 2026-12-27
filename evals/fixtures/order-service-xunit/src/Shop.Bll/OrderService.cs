namespace Shop.Bll;

public class OrderService(IOrderRepository orders, IPaymentClient payments)
{
    public async Task CancelAsync(Guid orderId, Guid userId, CancellationToken ct)
    {
        var order = await orders.FindAsync(orderId, ct) ?? throw new NotFoundException("ORDER_NOT_FOUND");
        if (order.UserId != userId) throw new ForbiddenException("NOT_YOUR_ORDER");
        if (order.Status == OrderStatus.Shipped) throw new ConflictException("ORDER_ALREADY_SHIPPED");
        if (order.PaidAmount > 0) await payments.RefundAsync(order.Id, order.PaidAmount, ct);
        order.Status = OrderStatus.Cancelled;
        await orders.SaveAsync(ct);
    }
}
