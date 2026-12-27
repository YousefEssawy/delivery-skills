namespace Shop.Bll;

public record InvoiceDto(Guid Id, decimal Total);
public record CreateInvoiceRequest(Guid OrderId);

public interface IInvoiceService
{
    Task<InvoiceDto> GetAsync(Guid id, CancellationToken ct);
    Task<InvoiceDto> CreateAsync(CreateInvoiceRequest request, Guid userId, CancellationToken ct);
    Task DeleteAsync(Guid id, Guid userId, CancellationToken ct);
}
