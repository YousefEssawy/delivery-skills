public class ProductServiceTests
{
    [Fact]
    public async Task GetAsync_UnknownId_ThrowsNotFound()
    {
        // Arrange
        var service = new ProductService(Mock.Of<IProductRepository>());
        // Act
        var act = () => service.GetAsync(Guid.NewGuid(), default);
        // Assert
        await Assert.ThrowsAsync<NotFoundException>(act);
    }
}
