public partial class BackfillDisplayName : Migration {
    protected override void Up(MigrationBuilder b) =>
        b.Sql("UPDATE Users SET DisplayName = Username WHERE DisplayName IS NULL");
    protected override void Down(MigrationBuilder b) { }
}
