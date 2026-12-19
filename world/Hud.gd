extends CanvasLayer

var landmarks: Array = []
var map_open := false
var map_panel: TextureRect
var bearing: Polygon2D
var shortcuts: Label
var header: PanelContainer
var footer: Label
var reticle: ColorRect
var resume_label: Label
var location_label: Label
var map_frame: PanelContainer
var nearby_cache := "灰潮镇外缘 · 旧省道"
var update_clock := 0.0

func _ready() -> void:
    layer = 10
    _build_ui()
    get_viewport().size_changed.connect(_fit_screen)
    _fit_screen()
    # This layer is informational only, including the two pixels at screen center.
    for item in find_children("*", "Control", true, false):
        item.mouse_filter = Control.MOUSE_FILTER_IGNORE

func set_landmarks(items: Array) -> void:
    landmarks = items

func _build_ui() -> void:
    var top := PanelContainer.new()
    header = top
    top.position = Vector2(30, 24)
    top.custom_minimum_size = Vector2(246, 77)
    var style := StyleBoxFlat.new()
    style.bg_color = Color(0.025, 0.035, 0.039, 0.76)
    style.border_color = Color(0.68, 0.62, 0.49, 0.52)
    style.set_border_width_all(1)
    style.set_corner_radius_all(4)
    style.content_margin_left = 16
    style.content_margin_right = 16
    style.content_margin_top = 8
    style.content_margin_bottom = 8
    top.add_theme_stylebox_override("panel", style)
    var stack := VBoxContainer.new()
    stack.add_theme_constant_override("separation", 2)
    var title := Label.new()
    title.text = "ASH PARISH  /  灰潮镇"
    title.add_theme_font_size_override("font_size", 17)
    title.add_theme_color_override("font_color", Color(0.87, 0.81, 0.67))
    stack.add_child(title)
    location_label = Label.new()
    location_label.text = nearby_cache
    location_label.add_theme_font_size_override("font_size", 13)
    location_label.add_theme_color_override("font_color", Color(0.75, 0.79, 0.77))
    stack.add_child(location_label)
    top.add_child(stack)
    add_child(top)

    var controls := Label.new()
    shortcuts = controls
    controls.anchor_left = 1.0
    controls.anchor_right = 1.0
    controls.offset_left = -640
    controls.offset_right = -28
    controls.offset_top = 27
    controls.offset_bottom = 53
    controls.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
    controls.text = "WASD 行走  ·  鼠标环视  ·  F 手电  ·  Shift 奔跑  ·  Ctrl 蹲伏  ·  Tab 地图  ·  M 静音  ·  Esc 释放鼠标"
    controls.add_theme_font_size_override("font_size", 13)
    controls.add_theme_color_override("font_color", Color(0.83, 0.84, 0.80, 0.88))
    controls.add_theme_color_override("font_outline_color", Color(0.04, 0.05, 0.05, 0.84))
    controls.add_theme_constant_override("outline_size", 4)
    add_child(controls)

    reticle = ColorRect.new()
    reticle.color = Color(0.92, 0.84, 0.67, 0.72)
    add_child(reticle)
    reticle.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
    reticle.offset_left = -1
    reticle.offset_top = -1
    reticle.offset_right = 1
    reticle.offset_bottom = 1

    resume_label = Label.new()
    resume_label.text = "点击画面或按 Esc 继续环视"
    resume_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    resume_label.add_theme_color_override("font_color", Color("eadfc7"))
    resume_label.add_theme_color_override("font_outline_color", Color("161b1b"))
    resume_label.add_theme_constant_override("outline_size", 6)
    resume_label.visible = false
    add_child(resume_label)
    resume_label.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
    resume_label.offset_left = -240
    resume_label.offset_right = 240
    resume_label.offset_top = 32
    resume_label.offset_bottom = 70

    footer = Label.new()
    footer.anchor_top = 1.0
    footer.anchor_bottom = 1.0
    footer.offset_left = 30
    footer.offset_right = 520
    footer.offset_top = -36
    footer.offset_bottom = -12
    footer.text = "ORIGINAL VOLGA-INSPIRED ENVIRONMENT  ·  POLY HAVEN MATERIALS / CC0"
    footer.add_theme_font_size_override("font_size", 10)
    footer.add_theme_color_override("font_color", Color(0.74, 0.73, 0.68, 0.70))
    add_child(footer)

    map_frame = PanelContainer.new()
    map_frame.anchor_left = 0.5
    map_frame.anchor_top = 0.5
    map_frame.anchor_right = 0.5
    map_frame.anchor_bottom = 0.5
    map_frame.offset_left = -430
    map_frame.offset_top = -335
    map_frame.offset_right = 430
    map_frame.offset_bottom = 335
    map_frame.visible = false
    var map_style := StyleBoxFlat.new()
    map_style.bg_color = Color(0.055, 0.063, 0.061, 0.97)
    map_style.border_color = Color(0.75, 0.68, 0.52, 0.85)
    map_style.set_border_width_all(1)
    map_style.set_corner_radius_all(5)
    map_style.content_margin_left = 12
    map_style.content_margin_right = 12
    map_style.content_margin_top = 12
    map_style.content_margin_bottom = 12
    map_frame.add_theme_stylebox_override("panel", map_style)
    map_panel = TextureRect.new()
    map_panel.texture = load("res://media/map.png") as Texture2D
    map_panel.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    map_panel.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    map_frame.add_child(map_panel)
    add_child(map_frame)
    bearing = Polygon2D.new()
    bearing.polygon = PackedVector2Array([Vector2(0,-12),Vector2(7,8),Vector2(0,5),Vector2(-7,8)])
    bearing.color = Color("fffbe6")
    var edge := Line2D.new()
    edge.points = bearing.polygon
    edge.closed = true
    edge.width = 3.0
    edge.default_color = Color("1d3238")
    bearing.add_child(edge)
    map_panel.add_child(bearing)

func _fit_screen() -> void:
    var viewport_size := get_viewport().get_visible_rect().size
    var span := maxf(128., minf(900., minf(viewport_size.x, viewport_size.y) - 44.))
    map_frame.offset_left = -span * .5
    map_frame.offset_top = -span * .5
    map_frame.offset_right = span * .5
    map_frame.offset_bottom = span * .5
    var narrow := viewport_size.x < 1100.
    header.custom_minimum_size.x = 246 if narrow else 335
    header.reset_size()
    header.position = Vector2(16., 16.) if narrow else Vector2(30., 24.)
    shortcuts.text = "WASD 行走  ·  鼠标环视  ·  F 手电  ·  Tab 地图  ·  Esc 释放鼠标" if narrow else "WASD 行走  ·  鼠标环视  ·  F 手电  ·  Shift 奔跑  ·  Ctrl 蹲伏  ·  Tab 地图  ·  M 静音  ·  Esc 释放鼠标"
    var available := viewport_size.x - header.position.x - header.size.x - 38.
    shortcuts.offset_left = -18. - clampf(available, 0., 720.)
    shortcuts.offset_right = -18.
    shortcuts.visible = not map_open and available >= shortcuts.get_combined_minimum_size().x
    header.visible = not map_open
    footer.visible = not map_open and viewport_size.x >= 540.

func show_capture_state(captured: bool) -> void:
    reticle.visible = captured
    resume_label.visible = not map_open and not captured

func toggle_map() -> void:
    map_open = not map_open
    map_frame.visible = map_open
    _fit_screen()

func update_location(player_position: Vector3, yaw: float) -> void:
    if map_open:
        var span := minf(map_panel.size.x, map_panel.size.y)
        bearing.position = (map_panel.size - Vector2.ONE*span)*.5 + Vector2(player_position.x+94.,130.+player_position.z)*(span/192.)
        bearing.rotation = -yaw
    update_clock += get_process_delta_time()
    if update_clock < 0.28 or location_label == null:
        return
    update_clock = 0.0
    var map_pos := Vector2(player_position.x, -player_position.z)
    var closest := 99999.0
    var label := "灰潮镇外缘 · 旧省道"
    for landmark in landmarks:
        var coords: Array = landmark.get("position", [999.0, 999.0])
        var distance := map_pos.distance_to(Vector2(float(coords[0]), float(coords[1])))
        if distance < closest and distance < float(landmark.get("radius", 10.0)):
            closest = distance
            label = String(landmark.get("name", label))
    if label != nearby_cache:
        nearby_cache = label
        location_label.text = label
