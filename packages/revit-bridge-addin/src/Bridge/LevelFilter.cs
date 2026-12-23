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

    private static string Shorten(string text) => text.Length <= MaxNameLength ? text : text.Substring(0, MaxNameLength) + "...";
}
