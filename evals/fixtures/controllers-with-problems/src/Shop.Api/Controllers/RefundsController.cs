using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Shop.Api.Controllers;

[ApiController]
[Route("api/v1/refunds")]
public class RefundsController(IRefundService service) : ControllerBase
{
    [HttpPost("create-refund")]
    public async Task<IActionResult> CreateRefund([FromBody] CreateRefundRequest request, [FromQuery] Guid userId)
    {
        try { return Ok(await service.CreateAsync(request, userId)); }
        catch (Exception) { return Ok(new { success = false }); }
    }
}
