// Runs the registered FluentValidation validator of every action argument and answers 422 with the error codes.
public class ValidationFilter(IServiceProvider services) : IAsyncActionFilter
{
    public async Task OnActionExecutionAsync(ActionExecutingContext context, ActionExecutionDelegate next)
    {
        foreach (var argument in context.ActionArguments.Values.Where(a => a is not null))
        {
            var type = typeof(IValidator<>).MakeGenericType(argument!.GetType());
            if (services.GetService(type) is not IValidator validator) continue;
            var result = await validator.ValidateAsync(new ValidationContext<object>(argument), context.HttpContext.RequestAborted);
            if (!result.IsValid)
            {
                context.Result = new UnprocessableEntityObjectResult(result.Errors.Select(e => e.ErrorCode));
                return;
            }
        }
        await next();
    }
}
