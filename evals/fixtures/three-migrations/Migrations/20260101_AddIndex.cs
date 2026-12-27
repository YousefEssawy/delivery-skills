public partial class AddIndex : Migration {
    protected override void Up(MigrationBuilder b) => b.CreateIndex("IX_Orders_CreatedAt", "Orders", "CreatedAt");
    protected override void Down(MigrationBuilder b) => b.DropIndex("IX_Orders_CreatedAt", "Orders");
}
