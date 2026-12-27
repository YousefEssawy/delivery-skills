namespace Shop.Bll.Users;
public class UserService(IUserRepository users)
{
    public Task CreateAsync(CreateUserRequest request, CancellationToken ct) => Task.CompletedTask;
}
