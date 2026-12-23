using System;
using RevitBridge.Bridge;
using Xunit;

namespace RevitBridge.Tests;

public class ModalDialogProbeTests
{
    private static ModalDialogProbe.WindowInfo Window(string title, bool visible = true, bool enabled = true)
        => new(title, visible, enabled);

    [Fact]
    public void Names_the_dialog_when_the_main_window_is_disabled()
        => Assert.Equal("Unresolved References", ModalDialogProbe.Choose(false, new[] { Window("Unresolved References") })?.Title);

    [Fact]
    public void Reports_nothing_while_the_main_window_takes_input()
        => Assert.Null(ModalDialogProbe.Choose(true, new[] { Window("Properties") }));

    [Fact]
    public void A_disabled_main_window_without_a_usable_window_is_not_a_dialog()
        => Assert.Null(ModalDialogProbe.Choose(false, new[] { Window("hidden", visible: false), Window("disabled", enabled: false) }));

    [Fact]
    public void Prefers_a_titled_window_and_still_reports_an_untitled_one()
    {
        Assert.Equal("Save As", ModalDialogProbe.Choose(false, new[] { Window(""), Window("Save As") })?.Title);
        Assert.Equal(ModalDialogProbe.Untitled, ModalDialogProbe.Choose(false, new[] { Window(" ") })?.Title);
    }

    [Fact]
    public void Title_is_ascii_and_bounded()
    {
        Assert.Equal("Opslaan \\u2013 x", ModalDialogProbe.ToAscii("Opslaan – x"));
        Assert.Equal(200, ModalDialogProbe.ToAscii(new string('a', 900)).Length);
    }

    [Fact]
    public void No_window_handle_means_no_dialog() => Assert.Null(ModalDialogProbe.Find(IntPtr.Zero));
}
