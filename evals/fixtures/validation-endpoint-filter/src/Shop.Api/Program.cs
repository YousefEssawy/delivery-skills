using FluentValidation;
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddValidatorsFromAssemblyContaining<CreateCustomerRequestValidator>();
builder.Services.AddControllers(o => o.Filters.Add<ValidationFilter>());
var app = builder.Build();
app.MapControllers();
app.Run();
