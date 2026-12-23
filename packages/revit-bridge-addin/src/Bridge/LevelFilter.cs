using System;
using System.Collections.Generic;
using System.Linq;

namespace RevitBridge.Bridge;

/// <summary>Finds the level a filter names. An unknown name is refused: skipping the filter would select the whole model.</summary>
internal static class LevelFilter
{
    private const int MaxNamesShown = 30;
    private const int MaxNameLength = 40;

    public static int IndexOf(string? wanted, IReadOnlyList<string> levelNames)
    {
        for (var i = 0; i < levelNames.Count; i++)
            if (levelNames[i].Equals(wanted, StringComparison.OrdinalIgnoreCase)) return i;

        var shown = string.Join(", ", levelNames.Take(MaxNamesShown).Select(n => "'" + Shorten(n) + "'"));
        var more = levelNames.Count > MaxNamesShown ? $" and {levelNames.Count - MaxNamesShown} more" : "";
        throw new ArgumentException(
            $"No level is named '{Shorten(wanted ?? "")}'. Nothing was read or changed. Use the whole level name. Levels: {shown}{more}.");
    }

    private static readonly string[] BatchKeys = { "category", "type_id", "level", "parameter_filter" };

    /// <summary>Refuses a batch-write filter that is empty or has a key this tool does not know: both would widen the write.</summary>
    public static void CheckBatchKeys(IEnumerable<string> keysWithValue)
    {
        var keys = keysWithValue.ToList();
        var unknown = keys.FirstOrDefault(k => !BatchKeys.Contains(k));
        if (keys.Count > 0 && unknown == null) return;
        throw new ArgumentException(
            (unknown == null ? "The filter is empty, so it would select every element." : $"Unknown filter key '{Shorten(unknown)}'.")
            + " Nothing was changed. Use at least one of: " + string.Join(", ", BatchKeys) + ".");
    }

    private static string Shorten(string text) => text.Length <= MaxNameLength ? text : text.Substring(0, MaxNameLength) + "...";
}
