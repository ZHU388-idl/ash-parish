extends CanvasLayer
# An actual readout of the world bundle, independent of the explorer and HUD.
var track: ProgressBar
var section: Label
var last_tick := 0

func _ready() -> void:
    layer = 20
    var paper := ColorRect.new()
    paper.color = Color("14191b")
    add_child(paper)
    paper.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var area := CenterContainer.new()
    paper.add_child(area)
    area.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var block := VBoxContainer.new()
    block.custom_minimum_size.x = 336
    block.add_theme_constant_override("separation", 12)
    area.add_child(block)
    var title := Label.new()
    title.text = "灰潮镇    /    ASH PARISH"
    title.add_theme_font_size_override("font_size", 26)
    title.add_theme_color_override("font_color", Color("ddcba8"))
    block.add_child(title)
    track = ProgressBar.new()
    track.show_percentage = false
    track.custom_minimum_size.y = 3
    for key in ["background", "fill"]:
        var swatch := StyleBoxFlat.new()
        swatch.bg_color = Color("424541") if key == "background" else Color("b59565")
        track.add_theme_stylebox_override(key, swatch)
    block.add_child(track)
    section = Label.new()
    section.add_theme_color_override("font_color", Color("b3b6af"))
    section.add_theme_font_size_override("font_size", 14)
    block.add_child(section)

func show_progress(note: String, percent: float) -> void:
    last_tick = Time.get_ticks_msec()
    track.value = percent
    section.text = "%s   ·   %d%%" % [note, roundi(percent)]
    await get_tree().process_frame
