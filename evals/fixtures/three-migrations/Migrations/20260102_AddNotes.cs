public partial class AddNotes : Migration {
    protected override void Up(MigrationBuilder b) => b.AddColumn<string>("Notes", "Orders", nullable: true);
    protected override void Down(MigrationBuilder b) => b.DropColumn("Notes", "Orders");
}
