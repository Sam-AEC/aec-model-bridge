using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

namespace RevitBridge.Bridge;

/// <summary>The modal window that keeps Revit from serving queued requests.</summary>
public sealed class BlockingDialog
{
    public BlockingDialog(string title) => Title = title;

    /// <summary>Window title, ASCII-escaped. Never empty.</summary>
    public string Title { get; }
}

/// <summary>
/// Reports a modal window that blocks the Revit UI thread (issue 371). While one is open, Revit raises no
/// external events, so every queued request waits without a visible reason. Uses Win32 calls only: request
/// threads call this while the UI thread is blocked, where the Revit API is not allowed.
/// </summary>
internal static class ModalDialogProbe
{
    internal const string Untitled = "(untitled window)";
    private const int MaxTitleLength = 200;

    internal readonly struct WindowInfo
    {
        public WindowInfo(string title, bool visible, bool enabled)
        {
            Title = title;
            Visible = visible;
            Enabled = enabled;
        }

        public string Title { get; }
        public bool Visible { get; }
        public bool Enabled { get; }
    }

    /// <summary>The dialog blocking the window, or null when there is none or it cannot be told.</summary>
    public static BlockingDialog? Find(IntPtr mainWindow)
    {
        try
        {
            if (mainWindow == IntPtr.Zero || !IsWindow(mainWindow)) return null;
            if (IsWindowEnabled(mainWindow)) return null;

            var windows = new List<WindowInfo>();
            var popup = GetLastActivePopup(mainWindow);
            if (popup != IntPtr.Zero && popup != mainWindow) windows.Add(Read(popup));
            // A WPF dialog without an owner is not a popup of the main window; it is on the same thread.
            EnumThreadWindows(GetWindowThreadProcessId(mainWindow, IntPtr.Zero), (handle, _) =>
            {
                if (handle != mainWindow && handle != popup) windows.Add(Read(handle));
                return true;
            }, IntPtr.Zero);
            return Choose(false, windows);
        }
        catch (Exception)
        {
            // A diagnostic must never fail the request that asked for it.
            return null;
        }
    }

    /// <summary>
    /// Picks the window to name. Revit also disables its main window during some long operations, so a
    /// disabled main window alone is not reported: a visible window that takes input must be there too.
    /// </summary>
    internal static BlockingDialog? Choose(bool mainWindowEnabled, IEnumerable<WindowInfo> windows)
    {
        if (mainWindowEnabled) return null;
        var untitled = false;
        foreach (var window in windows)
        {
            if (!window.Visible || !window.Enabled) continue;
            if (!string.IsNullOrWhiteSpace(window.Title)) return new BlockingDialog(ToAscii(window.Title.Trim()));
            untitled = true;
        }
        return untitled ? new BlockingDialog(Untitled) : null;
    }

    internal static string ToAscii(string text)
    {
        var result = new StringBuilder();
        foreach (var c in text.Length > MaxTitleLength ? text.Substring(0, MaxTitleLength) : text)
        {
            if (c >= ' ' && c <= '~') result.Append(c);
            else result.Append("\\u").Append(((int)c).ToString("x4"));
        }
        return result.ToString();
    }

    private static WindowInfo Read(IntPtr handle)
    {
        // InternalGetWindowText reads the stored title. GetWindowText would send a message to the blocked thread.
        var title = new StringBuilder(512);
        InternalGetWindowText(handle, title, title.Capacity);
        return new WindowInfo(title.ToString(), IsWindowVisible(handle), IsWindowEnabled(handle));
    }

    private delegate bool EnumWindowsCallback(IntPtr handle, IntPtr parameter);

    [DllImport("user32.dll")] private static extern bool IsWindow(IntPtr handle);
    [DllImport("user32.dll")] private static extern bool IsWindowEnabled(IntPtr handle);
    [DllImport("user32.dll")] private static extern bool IsWindowVisible(IntPtr handle);
    [DllImport("user32.dll")] private static extern IntPtr GetLastActivePopup(IntPtr handle);
    [DllImport("user32.dll")] private static extern uint GetWindowThreadProcessId(IntPtr handle, IntPtr processId);
    [DllImport("user32.dll")] private static extern bool EnumThreadWindows(uint threadId, EnumWindowsCallback callback, IntPtr parameter);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] private static extern int InternalGetWindowText(IntPtr handle, StringBuilder text, int capacity);
}
