using FluentValidation;
namespace Shop.Bll.Customers;
public class CreateCustomerRequestValidator : AbstractValidator<CreateCustomerRequest>
{
    public CreateCustomerRequestValidator()
    {
        RuleFor(x => x.Name).NotEmpty().WithErrorCode(ErrorCodes.NameRequired).MaximumLength(100).WithErrorCode(ErrorCodes.NameTooLong);
    }
}
public record CreateCustomerRequest(string Name);
