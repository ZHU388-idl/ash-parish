extends SceneTree
# Run in a real window, with the real HUD and the OS cursor locked. Use viewport
# dispatch (not direct calls to the controller), including the pixel at the reticle.
var failures := 0
var scene: Node
var body: CharacterBody3D
var eye: Camera3D

func _initialize() -> void:
    call_deferred("run")

func check(ok: bool, label: String) -> void:
    print("PASS | " if ok else "FAIL | ", label, " | mode=", Input.mouse_mode, " yaw=", body.rotation.y, " pitch=", eye.rotation.x)
    if not ok:
        failures += 1

func motion(d: Vector2) -> void:
    var e := InputEventMouseMotion.new()
    e.position = root.get_visible_rect().get_center()
    e.global_position = e.position
    e.relative = d
    e.screen_relative = d
    root.push_input(e, true)

func key(k: Key) -> void:
    for down in [true, false]:
        var e := InputEventKey.new()
        e.keycode = k
        e.pressed = down
        root.push_input(e, true)

func click() -> void:
    for down in [true, false]:
        var e := InputEventMouseButton.new()
        e.button_index = MOUSE_BUTTON_LEFT
        e.position = root.get_visible_rect().get_center()
        e.global_position = e.position
        e.pressed = down
        root.push_input(e, true)

func photo(tag: String) -> void:
    await process_frame
    await RenderingServer.frame_post_draw
    var out := ProjectSettings.globalize_path("res://../checks/controls_" + tag + ".png")
    check(root.get_texture().get_image().save_png(out) == OK, "render " + tag)

func run() -> void:
    scene = load("res://Main.tscn").instantiate()
    root.add_child(scene)
    var samples := 0
    var maximum := 0.
    while not scene.startup_done:
        await process_frame
        if scene.loading:
            maximum = maxf(maximum, scene.loading.track.value)
            samples += 1
            if samples == 5:
                await RenderingServer.frame_post_draw
                root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../checks/controls_loading.png"))
    body = scene.get_node("Explorer")
    eye = body.get_node("FirstPersonCamera")
    check(samples >= 2 and maximum >= 68. and not scene.loading, "loading advances and clears")
    for i in 8:
        await process_frame
    print("window focus=", root.has_focus(), " initial mode=", Input.mouse_mode)
    if not root.has_focus():
        root.focus_entered.emit()
    if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
        click()
    check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and eye.current, "start or first click captures active camera")
    await photo("01_start")
    check(scene.hud.header.visible and scene.hud.shortcuts.visible and not scene.hud.header.get_global_rect().intersects(scene.hud.shortcuts.get_global_rect()), "controls clear of location name")
    var yaw := body.rotation.y
    var pitch := eye.rotation.x
    motion(Vector2(430, -130))
    check(body.rotation.y < yaw - 0.35 and eye.rotation.x > pitch + 0.1, "right + up through center HUD")
    await photo("02_right_up")
    motion(Vector2(-700, 240))
    check(body.rotation.y > yaw + 0.25 and eye.rotation.x < pitch - 0.09, "left + down through center HUD")
    await photo("03_left_down")
    key(KEY_ESCAPE)
    yaw = body.rotation.y
    motion(Vector2(250, 40))
    check(Input.mouse_mode == Input.MOUSE_MODE_VISIBLE and body.rotation.y == yaw, "Esc releases and blocks look")
    click()
    await process_frame
    motion(Vector2(150, 0))
    check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and body.rotation.y < yaw - 0.1, "click reticle resumes")
    key(KEY_TAB)
    await photo("04_map")
    var bounds := root.get_visible_rect()
    var rect: Rect2 = scene.hud.map_frame.get_global_rect()
    check(bounds.encloses(rect) and scene.hud.map_frame.visible, "map fits the active window")
    check(not scene.hud.header.visible and not scene.hud.shortcuts.visible and not scene.hud.footer.visible, "map hides exploration overlay")
    yaw = body.rotation.y
    click()
    motion(Vector2(-100, -20))
    check(Input.mouse_mode == Input.MOUSE_MODE_VISIBLE and body.rotation.y == yaw and scene.hud.map_open, "map blocks motion and clicks")
    key(KEY_TAB)
    await process_frame
    motion(Vector2(-100, 0))
    check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and body.rotation.y > yaw + 0.08, "map close resumes")
    check(scene.hud.header.visible and scene.hud.shortcuts.visible, "map restores exploration overlay")
    root.focus_exited.emit()
    yaw = body.rotation.y
    motion(Vector2(-200, 0))
    check(Input.mouse_mode == Input.MOUSE_MODE_VISIBLE and body.rotation.y == yaw, "focus loss releases")
    root.focus_entered.emit()
    await process_frame
    motion(Vector2(100, 0))
    check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and body.rotation.y < yaw - 0.08, "focus return resumes")
    key(KEY_ESCAPE)
    root.focus_exited.emit()
    root.focus_entered.emit()
    check(Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "respect manual Esc across focus changes")
    click()
    key(KEY_TAB)
    root.focus_exited.emit()
    root.focus_entered.emit()
    check(scene.hud.map_open and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "map remains open across focus changes")
    key(KEY_ESCAPE)
    check(not scene.hud.map_open and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "Esc closes map into play")
    await process_frame
    motion(Vector2(0,-2000))
    check(is_equal_approx(eye.rotation.x, 1.25), "pitch upper stop")
    motion(Vector2(0,2400))
    check(is_equal_approx(eye.rotation.x, -1.4), "pitch lower stop")
    check(scene.soundscape.wind.playing and scene.soundscape.spots.size() == 13 and scene.soundscape.clips.size() == 9, "spatial beds and footstep variants loaded")
    key(KEY_M)
    check(scene.soundscape.wind.stream_paused, "mute ambience")
    key(KEY_M)
    check(not scene.soundscape.wind.stream_paused, "resume ambience")
    key(KEY_F)
    check(eye.get_node("Flashlight").visible, "flashlight remains available")
    key(KEY_F)
    check(not eye.get_node("Flashlight").visible, "flashlight switches off")
    key(KEY_ESCAPE)
    check(not body.is_physics_processing(), "no drift while released")
    click()
    check(body.is_physics_processing(), "movement resumes after capture")
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    # Check the live map arrow on the far bank and the dry-footing recovery path separately.
    body.global_position = Vector3(23., .64, -106.5)
    body.rotation.y = -PI/2.
    key(KEY_TAB)
    await process_frame
    await process_frame
    var panel := scene.hud.map_panel as TextureRect
    var arrow := scene.hud.bearing as Polygon2D
    var span := minf(panel.size.x, panel.size.y)
    var expected := (panel.size - Vector2.ONE*span)*.5 + Vector2(117.,23.5)*(span/192.)
    check(arrow.position.distance_to(expected) < 1. and absf(arrow.rotation-PI/2.) < .01, "live north-bank marker and bearing")
    await photo("05_north")
    key(KEY_TAB)
    root.focus_entered.emit()
    click()
    for i in 12:
        await physics_frame
    check(body.is_on_floor() and body.position.y > .4, "mooring has ground contact")
    body.position = Vector3(34.,-2.3,-88.)
    for i in 6:
        await physics_frame
    check(body.position.distance_to(Vector3(23.,.63,-106.5)) < .3, "return from deep water to last dry footing")
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    scene.soundscape.stop_all()
    scene.queue_free()
    await create_timer(.65).timeout
    print("CONTROL TEST | failures=", failures)
    quit(1 if failures else 0)


