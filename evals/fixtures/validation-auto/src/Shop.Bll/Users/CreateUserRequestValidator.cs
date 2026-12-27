using FluentValidation;
namespace Shop.Bll.Users;
public record CreateUserRequest(string Email);
public class CreateUserRequestValidator : AbstractValidator<CreateUserRequest>
{
    public CreateUserRequestValidator()
    {
        RuleFor(x => x.Email).NotEmpty().EmailAddress().WithErrorCode("EMAIL_INVALID");
    }
}
