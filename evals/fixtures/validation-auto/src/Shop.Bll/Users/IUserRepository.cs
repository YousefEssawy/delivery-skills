namespace Shop.Bll.Users;
public interface IUserRepository { Task<bool> EmailExistsAsync(string email, CancellationToken ct); }
