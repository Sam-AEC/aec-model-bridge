using System;
using System.Linq;
using System.Reflection;
using RevitBridge.Bridge;
using Xunit;

namespace RevitBridge.Tests;

public class LevelFilterTests
{
    private static readonly string[] Levels = { "Parking", "L1 - Block 35", "L1 - Block 37", "L2" };

    [Theory]
    [InlineData("L2", 3)]
    [InlineData("l1 - block 35", 1)]
    public void Finds_the_level_by_its_whole_name(string name, int index)
        => Assert.Equal(index, LevelFilter.IndexOf(name, Levels));

    // An unknown level must never mean "no filter": a read would return, and a batch write change, the whole category.
    [Theory]
    [InlineData("L1")]
    [InlineData("")]
    [InlineData(null)]
    public void An_unknown_level_is_refused_and_the_message_names_the_levels(string? name)
    {
        var error = Assert.Throws<ArgumentException>(() => LevelFilter.IndexOf(name, Levels));
        Assert.Contains("L1 - Block 35", error.Message);
        Assert.Contains("whole level name", error.Message);
    }

    [Fact]
    public void The_message_stays_short_in_a_model_with_many_levels()
    {
        var many = new string[500];
        for (var i = 0; i < many.Length; i++) many[i] = "Level " + i;
        var error = Assert.Throws<ArgumentException>(() => LevelFilter.IndexOf(new string('x', 5000), many));
        Assert.True(error.Message.Length < 1500, error.Message.Length.ToString());
        Assert.Contains("and 470 more", error.Message);
    }

    [Fact]
    public void A_batch_write_needs_at_least_one_known_filter_key()
    {
        LevelFilter.CheckBatchKeys(new[] { "category", "level" });
        Assert.Contains("every element", Assert.Throws<ArgumentException>(() => LevelFilter.CheckBatchKeys(new string[0])).Message);
        Assert.Contains("'levels'", Assert.Throws<ArgumentException>(() => LevelFilter.CheckBatchKeys(new[] { "category", "levels" })).Message);
    }

    [Fact]
    public void No_command_skips_the_filter_when_the_level_is_unknown()
    {
        var root = typeof(LevelFilterTests).Assembly.GetCustomAttributes<AssemblyMetadataAttribute>().First(a => a.Key == "RepoRoot").Value!;
        var source = System.IO.File.ReadAllText(System.IO.Path.Combine(
            root, "packages", "revit-bridge-addin", "src", "Bridge", "BridgeCommandFactory.cs"));
        Assert.DoesNotContain("if (level != null)\n                query", source.Replace("\r\n", "\n"));
    }
}
