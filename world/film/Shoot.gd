extends SceneTree
# Physical coordinates in track.json: easting, northing, eye height above survey datum.
# Separate process: no first-person input, no HUD, no changes to the saved player.
const TRACK := "res://film/track.json"
var lens: Camera3D
var output: String
var story: bool
var samples: int
var live_scene: Node
var written := 0
var glass := CameraAttributesPractical.new()

func _initialize() -> void:
    call_deferred("shoot")

func coord(point: Array) -> Vector3:
    return Vector3(point[0], point[2], -float(point[1]))

func arc(points: Array, t: float) -> Vector3:
    return coord(points[0]).bezier_interpolate(coord(points[0]).lerp(coord(points[1]), 2./3.), coord(points[2]).lerp(coord(points[1]), 2./3.), coord(points[2]), t)

func place(cut: Dictionary, t: float) -> void:
    # Ease without coming to a complete halt on either side of a cut.
    var s := lerpf(t, smoothstep(0., 1., t), .30)
    lens.position = arc(cut.p, s)
    lens.look_at(arc(cut.aim, s), Vector3.UP)
    lens.fov = float(cut.fov)
    glass.dof_blur_far_enabled = cut.has("focus")
    if glass.dof_blur_far_enabled:
        glass.dof_blur_far_distance = lerpf(cut.focus[0], cut.focus[1], s)
        glass.dof_blur_far_transition = 2.1
        glass.dof_blur_amount = cut.focus[2]

func problem(message: String) -> void:
    push_error(message)
    quit(1)

func shoot() -> void:
    var args := OS.get_cmdline_user_args()
    if not args.has("--film"):
        problem("Use the film launcher; missing --film")
        return
    story = args.has("--board")
    samples = 1 if story or args.has("--single") else 2
    var folder := "film-board/" if story else ("film-single/" if samples == 1 else "film-frames/")
    var north := args.has("--north")
    if north:
        folder = "north-" + folder
    output = ProjectSettings.globalize_path("res://../cache/" + folder)
    if DirAccess.make_dir_recursive_absolute(output) != OK:
        problem("Could not prepare output")
        return
    var track: Array = JSON.parse_string(FileAccess.get_file_as_string("res://film/north.json" if north else TRACK))
    live_scene = load("res://Main.tscn").instantiate()
    root.add_child(live_scene)
    while not live_scene.startup_done:
        await process_frame
    if live_scene.interactive or live_scene.hud or live_scene.player.is_physics_processing():
        problem("The explorer is still active")
        return
    lens = Camera3D.new()
    lens.name = "Dolly"
    lens.attributes = glass
    lens.near = .045
    lens.far = 365.
    live_scene.add_child(lens)
    lens.make_current()
    root.use_taa = not story
    if not story:
        root.scaling_3d_scale = 1.25
        root.msaa_3d = Viewport.MSAA_2X
    var offset := 0
    var started := Time.get_ticks_msec()
    var selected := ""
    for arg in args:
        if arg.begins_with("--take="):
            selected = arg.trim_prefix("--take=")
    for shot in track:
        var cut: Dictionary = shot
        var count := int(cut.frames) * samples
        if not selected.is_empty() and not String(cut.id) in selected.split(","):
            offset += count
            continue
        print("SHOT | ", cut.id, " | start=", offset, " samples=", count, " elapsed_ms=", Time.get_ticks_msec()-started)
        place(cut, 0.)
        for i in (3 if story else 14):
            await process_frame
        var n := 5 if story else count
        for i in n:
            var u := float(i) / float(n-1) if story else (float(i) + .5) / float(n)
            place(cut, u)
            if story:
                await process_frame
            await RenderingServer.frame_post_draw
            var frame: Image = root.get_texture().get_image()
            var target := ("%s_%02d.jpg" % [cut.id,i]) if story else ("%06d.jpg" % [offset+i])
            if frame == null or frame.is_empty() or frame.save_jpg(output + target, .985) != OK:
                problem("Export failed: " + target)
                return
            written += 1
            if i < n-1:
                await process_frame
        offset += count
    print("FILM OK | images=", written, " | samples=", samples, " | raster=", root.size, " | ms=", Time.get_ticks_msec()-started)
    quit(0 if written > 0 else 1)
