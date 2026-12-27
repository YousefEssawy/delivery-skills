public record SignUpRequest(string Email, string Password, string? Phone, string? ReferralCode);
public class SignUpRequestValidator : AbstractValidator<SignUpRequest>
{
    public SignUpRequestValidator()
    {
        RuleFor(x => x.Email).NotEmpty().EmailAddress().WithErrorCode("EMAIL_INVALID");
        RuleFor(x => x.Password).NotEmpty().MinimumLength(8).WithErrorCode("PASSWORD_TOO_SHORT");
    }
}
