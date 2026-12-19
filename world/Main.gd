extends Node3D

const SURVEY_FILE := "res://geometry/survey.json"
const BINARY_FILE := "res://geometry/parish.bin"
const PlayerScript := preload("res://Player.gd")
const HudScript := preload("res://Hud.gd")
const ValleySound := preload("res://ValleySound.gd")
var soundscape: ValleySound
const Arrival := preload("res://Arrival.gd")
var loading: Arrival
var startup_done := false

var interactive := false
var window_active := false
var capture_frame := -1
var wants_look := true
var player: CharacterBody3D
var hud: CanvasLayer
var landmarks: Array = []
var spawn_position: Array = [0.0, -29.0, 0.12]
var flicker_lights: Array[OmniLight3D] = []
var flicker_base: Array[float] = []
var scene_clock := 0.0
var walk_test_name := "main"
var walk_test_running := false
var walk_test_advancing := true
var walk_test_points: Array = []
var walk_test_index := 0
var walk_test_frames := 0
var walk_test_stalled := 0
var walk_test_last_position := Vector3.ZERO
var walk_test_lines: Array[String] = []

func _ready() -> void:
    var load_start := Time.get_ticks_msec()
    var user_args := OS.get_cmdline_user_args()
    var playing := not (user_args.has("--film") or user_args.has("--capture-route") or user_args.has("--capture-once") or user_args.has("--walk-test"))
    if playing:
        loading = Arrival.new()
        add_child(loading)
        await loading.show_progress("正在进入河谷", 1.)
    _setup_environment()
    _load_environment_data()
    if loading:
        await loading.show_progress("正在载入地貌", 4.)
    await _load_geometry()
    print("Geometry ready in ms: ", Time.get_ticks_msec() - load_start)
    await _load_scanned_props()
    _load_chapel_icon()
    _load_lights()
    if loading:
        await loading.show_progress("正在准备视角与声音", 98.)
    _create_player()
    if not user_args.has("--film"):
        _create_hud()
    print("ASH PARISH | loaded walkable scene | ms: ", Time.get_ticks_msec() - load_start)
    if loading:
        loading.hide()
        loading.queue_free()
        loading = null
    interactive = playing
    if interactive:
        get_tree().auto_accept_quit = false
        soundscape = ValleySound.new()
        add_child(soundscape)
        soundscape.start(player)
        window_active = get_window().has_focus()
        get_window().focus_entered.connect(_on_focus.bind(true))
        get_window().focus_exited.connect(_on_focus.bind(false))
        _sync_controls()
    else:
        player.set_physics_process(false)
    startup_done = true
    if user_args.has("--capture-route"):
        call_deferred("_capture_route")
    elif user_args.has("--capture-once"):
        call_deferred("_capture_single_view")
    elif user_args.has("--walk-test"):
        call_deferred("_start_walk_test")

func _physics_process(delta: float) -> void:
    if walk_test_running:
        _advance_walk_test(delta)

func _start_walk_test() -> void:
    if hud:
        hud.visible = false
    player.set_physics_process(false)
    var routes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://routes.json"))
    for key in routes:
        if OS.get_cmdline_user_args().has("--walk-" + key):
            walk_test_name = key
    walk_test_points = routes[walk_test_name]
    walk_test_index = 0
    walk_test_frames = 0
    walk_test_advancing = true
    walk_test_stalled = 0
    walk_test_last_position = player.global_position
    walk_test_lines = ["ASH PARISH walk test | %d checkpoints" % walk_test_points.size()]
    walk_test_running = true
    print("Walk test started: ", walk_test_name, " (", walk_test_points.size(), " points)")

func _advance_walk_test(delta: float) -> void:
    if not walk_test_advancing:
        return
    if walk_test_index >= walk_test_points.size():
        walk_test_running = false
        walk_test_lines.append("PASS | reached all checkpoints")
        var output := FileAccess.open("res://../checks/walk-test-%s.log" % walk_test_name, FileAccess.WRITE)
        if output:
            output.store_string("\n".join(walk_test_lines) + "\n")
        print("Walk test PASS: reached all checkpoints; final position ", player.global_position)
        get_tree().quit()
        return
    var point: Array = walk_test_points[walk_test_index]
    var target := Vector3(float(point[1]), player.global_position.y, -float(point[2]))
    var difference := target - player.global_position
    difference.y = 0.0
    var remaining := difference.length()
    var bridge_deck_checkpoint := String(point[0]) in ["bridge ramp upper landing", "bridge deck center", "mid-bridge overlook", "fracture", "look back to parish", "west landing"]
    var crossing_surface := walk_test_name == "crossing" and walk_test_index >= 26 and walk_test_index < 58
    if bridge_deck_checkpoint and remaining <= 0.30 and player.is_on_floor() and absf(player.position.y - 1.095) > 0.12:
        _fail_walk_test("off the deck at %s" % String(point[0]), remaining, player.position.y-1.095)
        return
    if remaining <= 0.19 and player.is_on_floor():
        var elevation_error := player.global_position.y - float(point[3])
        if absf(elevation_error) > (0.10 if bridge_deck_checkpoint else (0.13 if crossing_surface else 0.36)):
            _fail_walk_test(String(point[0]), remaining, elevation_error)
            return
        var note := "PASS | %02d %s | %.2fm horizontal | %.2fm elevation | standing=%s | xyz=%s" % [walk_test_index + 1, String(point[0]), remaining, elevation_error, str(player.is_on_floor()), str(player.position)]
        walk_test_lines.append(note)
        print(note)
        walk_test_advancing = false
        if not OS.get_cmdline_user_args().has("--no-photos"):
            await _capture_walk_checkpoint(point)
        walk_test_index += 1
        walk_test_frames = 0
        walk_test_stalled = 0
        walk_test_advancing = true
        return
    walk_test_frames += 1
    if walk_test_frames > 1800:
        _fail_walk_test(String(point[0]), remaining)
        return
    var direction := difference.normalized()
    player.rotation.y = atan2(-direction.x, -direction.z)
    player.velocity.x = direction.x * 3.25
    player.velocity.z = direction.z * 3.25
    if player.is_on_floor():
        player.velocity.y = -0.35
    else:
        player.velocity.y -= 19.0 * delta
    var before := player.global_position
    player.move_and_slide()
    var moved := player.global_position.distance_to(before)
    if moved < 0.001:
        walk_test_stalled += 1
    else:
        walk_test_stalled = 0
    if walk_test_stalled > 45:
        _fail_walk_test(String(point[0]), remaining)

func _fail_walk_test(label: String, remaining: float, elevation_error: float = 0.0) -> void:
    walk_test_running = false
    var note := "FAIL | %s | %.2fm remaining | elevation error %.2fm | position %s" % [label, remaining, elevation_error, str(player.global_position)]
    walk_test_lines.append(note)
    var output := FileAccess.open("res://../checks/walk-test-%s.log" % walk_test_name, FileAccess.WRITE)
    if output:
        output.store_string("\n".join(walk_test_lines) + "\n")
    push_error("Walk test failed: " + note)
    get_tree().quit(1)

func _process(delta: float) -> void:
    scene_clock += delta
    for i in range(flicker_lights.size()):
        flicker_lights[i].light_energy = flicker_base[i] * (0.93 + 0.07 * sin(scene_clock * 7.2 + float(i) * 2.1))
    if hud and player:
        hud.update_location(player.global_position, player.rotation.y)

func _notification(what: int) -> void:
    if what == NOTIFICATION_WM_CLOSE_REQUEST and interactive and soundscape:
        interactive = false
        Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
        soundscape.stop_all()
        await get_tree().create_timer(.48).timeout
        get_tree().quit()

func _on_focus(active: bool) -> void:
    if not interactive:
        return
    window_active = active
    _sync_controls()

func _sync_controls() -> void:
    var exploring: bool = window_active and wants_look and not hud.map_open
    if exploring and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
        capture_frame = Engine.get_process_frames()
    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if exploring else Input.MOUSE_MODE_VISIBLE
    player.set_physics_process(exploring)
    if not exploring:
        player.velocity.x = 0.0
        player.velocity.z = 0.0
    hud.show_capture_state(exploring)
    soundscape.set_active(window_active)

func _input(event: InputEvent) -> void:
    # Captured mouse events land on the reticle. Handle look before GUI hit testing.
    if not interactive or not window_active:
        return
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode == KEY_TAB or (hud.map_open and event.keycode == KEY_ESCAPE):
            hud.toggle_map()
            if not hud.map_open:
                wants_look = true
            _sync_controls()
        elif event.keycode == KEY_ESCAPE:
            wants_look = Input.mouse_mode != Input.MOUSE_MODE_CAPTURED
            _sync_controls()
        elif event.keycode == KEY_M:
            soundscape.toggle_mute()
        elif event.keycode == KEY_F and not hud.map_open and wants_look:
            player.flashlight.visible = not player.flashlight.visible
        else:
            return
    elif hud.map_open:
        return
    elif event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
        if not wants_look or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
            wants_look = true
            _sync_controls()
    elif event is InputEventMouseMotion and wants_look and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        # Capturing can send a synthetic recenter from the desktop cursor. Discard only
        # that acquisition frame, never the first movement after the player has waited.
        if Engine.get_process_frames() > capture_frame:
            player.look_motion(event)
    else:
        return
    get_viewport().set_input_as_handled()

func _setup_environment() -> void:
    var sky_material := PanoramaSkyMaterial.new()
    sky_material.panorama = load("res://media/sky.jpg") as Texture2D
    sky_material.energy_multiplier = 1.31
    var sky := Sky.new()
    sky.sky_material = sky_material
    var env := Environment.new()
    env.background_mode = Environment.BG_SKY
    env.sky = sky
    env.sky_rotation = Vector3(0.0, deg_to_rad(180.), 0.0)
    env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
    env.ambient_light_sky_contribution = 0.80
    env.ambient_light_energy = 0.92
    env.reflected_light_source = Environment.REFLECTION_SOURCE_BG
    env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    env.adjustment_enabled = true
    env.adjustment_brightness = 1.055
    env.adjustment_contrast = 1.055
    env.adjustment_saturation = 0.81
    env.ssr_enabled = true
    env.ssr_max_steps = 48
    env.ssr_fade_in = 0.18
    env.ssr_fade_out = 1.3
    env.ssao_enabled = true
    env.ssao_radius = 1.55
    env.ssao_intensity = 1.12
    env.ssao_power = 1.18
    env.ssao_detail = 0.55
    env.ssil_enabled = true
    env.ssil_radius = 4.5
    env.ssil_intensity = 0.56
    env.volumetric_fog_enabled = true
    env.volumetric_fog_density = 0.0075
    env.volumetric_fog_albedo = Color(0.69, 0.74, 0.79)
    env.volumetric_fog_emission = Color(0.27, 0.30, 0.31)
    env.volumetric_fog_emission_energy = 0.08
    env.volumetric_fog_anisotropy = 0.52
    env.volumetric_fog_length = 150.0
    env.volumetric_fog_detail_spread = 2.0
    env.volumetric_fog_ambient_inject = 0.54
    env.fog_enabled = true
    env.fog_light_color = Color(0.61, 0.66, 0.67)
    env.fog_light_energy = 0.74
    env.fog_height = -0.45
    env.fog_height_density = 0.08
    env.glow_enabled = true
    env.glow_intensity = .35
    env.glow_bloom = .035
    env.fog_density = 0.00365
    env.fog_sky_affect = 0.15
    var world_env := WorldEnvironment.new()
    world_env.environment = env
    add_child(world_env)

    var sun := DirectionalLight3D.new()
    sun.name = "Low winter sun through cloud"
    sun.rotation_degrees = Vector3(-17.5, 143.0, 0.0)
    sun.light_color = Color(1.0, 0.866, 0.703)
    sun.light_energy = 2.06
    sun.light_angular_distance = 0.8
    sun.shadow_enabled = true
    sun.directional_shadow_max_distance = 115.0
    sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
    sun.directional_shadow_blend_splits = true
    sun.shadow_bias = 0.045
    sun.shadow_normal_bias = 1.1
    add_child(sun)

func _load_environment_data() -> void:
    if not FileAccess.file_exists(SURVEY_FILE):
        return
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SURVEY_FILE))
    if parsed is Dictionary:
        landmarks = parsed.get("landmarks", [])
        spawn_position = parsed.get("spawn", spawn_position)

# Kit.put emits Godot single-precision packed-array headers and a byte count.
# Let the engine decode a contiguous record instead of copying millions of floats
# individually in script. Validate the exact type/length before decoding a Variant.
var verify_payloads := OS.get_cmdline_user_args().has("--verify-payloads")
var checked_payloads := 0

func _read_packed(peer: StreamPeerBuffer, kind: int, stride: int) -> Variant:
    var size := peer.get_u32()
    if size < 8 or size > peer.get_available_bytes():
        push_error("Invalid mesh record length at byte %d" % peer.get_position())
        return null
    var packet := peer.get_data(size)
    var bytes: PackedByteArray = packet[1]
    if packet[0] != OK or bytes.decode_u32(0) != kind or bytes.decode_u32(4) * stride != size - 8:
        push_error("Mismatched mesh record at byte %d" % (peer.get_position() - size))
        return null
    var values: Variant = bytes.decode_var(0, false)
    if typeof(values) != kind:
        push_error("Unable to decode packed mesh data")
        return null
    if verify_payloads:
        if var_to_bytes(values) != bytes:
            push_error("Mesh data changed during decode")
        checked_payloads += 1
    return values

func _read_indices(peer: StreamPeerBuffer) -> PackedInt32Array:
    var size := peer.get_u32()
    if size % 12 != 0 or size > peer.get_available_bytes():
        push_error("Invalid triangle index length")
        return PackedInt32Array()
    var packet := peer.get_data(size)
    var bytes: PackedByteArray = packet[1]
    var values := bytes.to_int32_array()
    if verify_payloads:
        if values.to_byte_array() != bytes:
            push_error("Triangle indices changed during decode")
        checked_payloads += 1
    return values

func _load_geometry() -> void:
    var bytes := FileAccess.get_file_as_bytes(BINARY_FILE)
    if bytes.is_empty():
        push_error("The scene geometry is missing. Run studio/build_world.py first.")
        return
    var peer := StreamPeerBuffer.new()
    peer.big_endian = false
    peer.data_array = bytes
    var count := peer.get_u32()
    var material_cache: Dictionary = {}
    for i in range(count):
        if loading and Time.get_ticks_msec() - loading.last_tick > 110:
            await loading.show_progress("正在载入聚落与地貌", 5. + 62. * peer.get_position() / bytes.size())
        var key_length := peer.get_u32()
        var key := peer.get_utf8_string(key_length)
        var positions: PackedVector3Array = _read_packed(peer, TYPE_PACKED_VECTOR3_ARRAY, 12)
        var normals: PackedVector3Array = _read_packed(peer, TYPE_PACKED_VECTOR3_ARRAY, 12)
        var uvs: PackedVector2Array = _read_packed(peer, TYPE_PACKED_VECTOR2_ARRAY, 8)
        var colors: PackedColorArray = _read_packed(peer, TYPE_PACKED_COLOR_ARRAY, 16)
        var tangents: PackedFloat32Array = _read_packed(peer, TYPE_PACKED_FLOAT32_ARRAY, 4)
        var indices := _read_indices(peer)
        var arrays: Array = []
        arrays.resize(Mesh.ARRAY_MAX)
        arrays[Mesh.ARRAY_VERTEX] = positions
        arrays[Mesh.ARRAY_NORMAL] = normals
        arrays[Mesh.ARRAY_TEX_UV] = uvs
        arrays[Mesh.ARRAY_COLOR] = colors
        arrays[Mesh.ARRAY_TANGENT] = tangents
        arrays[Mesh.ARRAY_INDEX] = indices
        var array_mesh := ArrayMesh.new()
        array_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
        var names := key.split(":", false, 1)
        var material_name := names[1] if names.size() > 1 else "brick"
        if not material_cache.has(material_name):
            material_cache[material_name] = _make_material(material_name)
        array_mesh.surface_set_material(0, material_cache[material_name] as Material)
        var instance := MeshInstance3D.new()
        instance.name = "Batch_%03d_%s" % [i, key.replace(":", "_")]
        instance.mesh = array_mesh
        instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
        if names[0] in ["herb", "scatter", "thicket"]:
            instance.visibility_range_end = 64.0
            instance.visibility_range_end_margin = 6.0
            instance.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
        add_child(instance)

    if loading:
        await loading.show_progress("正在载入道路与室内通道", 68.)
    var collision_faces: PackedVector3Array = _read_packed(peer, TYPE_PACKED_VECTOR3_ARRAY, 12)
    if collision_faces.size() > 0:
        var shape := ConcavePolygonShape3D.new()
        shape.set_faces(collision_faces)
        var body := StaticBody3D.new()
        body.name = "Walkable parish collision"
        body.collision_layer = 1
        body.collision_mask = 1
        var collider := CollisionShape3D.new()
        collider.shape = shape
        body.add_child(collider)
        add_child(body)
    if peer.get_available_bytes() != 0:
        push_error("Unexpected trailing mesh data")
    if verify_payloads:
        print("Mesh payloads checked byte for byte: ", checked_payloads)
    print("Geometry batches: ", count, " | collision triangles: ", collision_faces.size() / 3)

func _texture(path: String) -> Texture2D:
    if ResourceLoader.exists(path):
        return load(path) as Texture2D
    return null

func _make_material(material_name: String) -> Material:
    if material_name == "sedge":
        var grass := ShaderMaterial.new()
        grass.shader = load("res://shaders/sedge.gdshader")
        return grass
    if material_name == "land":
        var ground := ShaderMaterial.new()
        ground.shader = load("res://shaders/terrain.gdshader")
        ground.set_shader_parameter("weather", _texture("res://media/weather.jpg"))
        ground.set_shader_parameter("survey_map", _texture("res://media/survey.png"))
        for pair in [["grass_tex", "grass"], ["grass_n", "grass_n"], ["earth_tex", "earth"], ["earth_n", "earth_n"], ["mud_tex", "mud"], ["mud_n", "mud_n"], ["track_tex", "track"], ["track_n", "track_n"], ["asphalt_tex", "asphalt"], ["asphalt_n", "asphalt_n"], ["dust_tex", "dust"], ["dust_n", "dust_n"], ["burn_tex", "black"]]:
            ground.set_shader_parameter(pair[0], _texture("res://media/%s.jpg" % pair[1]))
        return ground
    if material_name == "lake":
        var water := ShaderMaterial.new()
        water.shader = load("res://shaders/water.gdshader")
        water.set_shader_parameter("weather", _texture("res://media/weather.jpg"))
        return water
    if material_name == "distant":
        var distant := ShaderMaterial.new()
        distant.shader = load("res://shaders/distant.gdshader")
        distant.set_shader_parameter("rock_tex", _texture("res://media/rock.jpg"))
        distant.set_shader_parameter("rock_n", _texture("res://media/rock_n.jpg"))
        distant.set_shader_parameter("rock_rough", _texture("res://media/rock_rough.jpg"))
        return distant
    if material_name in ["post_enamel", "store_enamel", "pump_enamel", "pipe_enamel"]:
        var sign_mat := StandardMaterial3D.new()
        sign_mat.albedo_texture = _texture("res://media/%s.jpg" % material_name)
        sign_mat.roughness = 0.69
        sign_mat.metallic = 0.22
        sign_mat.vertex_color_use_as_albedo = true
        return sign_mat
    if material_name == "sash":
        var remnant := ShaderMaterial.new()
        remnant.shader = load("res://shaders/sash.gdshader")
        remnant.set_shader_parameter("weather", _texture("res://media/weather.jpg"))
        return remnant
    if material_name == "glass":
        var pane := StandardMaterial3D.new()
        pane.albedo_color = Color(.16,.21,.225,1.0)
        pane.roughness = .145
        pane.metallic = .47
        return pane
    if material_name == "wicklight":
        var fire := ShaderMaterial.new()
        fire.shader = load("res://shaders/wick.gdshader")
        return fire
    if material_name == "wax":
        var wax := StandardMaterial3D.new()
        wax.vertex_color_use_as_albedo = true
        wax.roughness = .49
        wax.emission_enabled = true
        wax.emission = Color(.085,.048,.017)
        wax.emission_energy_multiplier = .27
        return wax
    if material_name == "signal":
        var lens := StandardMaterial3D.new()
        lens.albedo_color = Color("d77833")
        lens.emission_enabled = true
        lens.emission = Color("ff8e30")
        lens.emission_energy_multiplier = 4.0
        return lens
    var surface := ShaderMaterial.new()
    var is_coach := material_name == "coach"
    material_name = {"coach":"tarnish", "iron":"tarnish", "rubber":"black", "copper":"red", "flint":"rock", "oak":"timber"}.get(material_name,material_name)
    var sculpted_bark := material_name in ["bole", "limb"]
    if sculpted_bark:
        material_name = "bark"
    surface.shader = load("res://shaders/surface.gdshader")
    surface.set_shader_parameter("coach", is_coach)
    surface.set_shader_parameter("bole", sculpted_bark)
    surface.set_shader_parameter("dry_wood", material_name in ["timber", "plank", "oak", "bark"])
    surface.set_shader_parameter("weather", _texture("res://media/weather.jpg"))
    surface.set_shader_parameter("render_color", _texture("res://media/lime.jpg"))
    surface.set_shader_parameter("render_n", _texture("res://media/lime_n.jpg"))
    surface.set_shader_parameter("flaking", {"brick":0.147,"brick2":0.05,"peel":0.26,"cement":0.095,"stone":0.07}.get(material_name,0.0))
    surface.set_shader_parameter("iron", 1.0 if material_name in ["tarnish", "tin", "red"] else 0.0)
    var albedo := _texture("res://media/%s.jpg" % material_name)
    if albedo == null:
        push_error("Unresolved surface: " + material_name)
        albedo = _texture("res://media/stone.jpg")
    surface.set_shader_parameter("albedo_tex", albedo)
    surface.set_shader_parameter("normal_tex", _texture("res://media/%s_n.jpg" % material_name))
    surface.set_shader_parameter("roughness_tex", _texture("res://media/%s_rough.jpg" % material_name))
    surface.set_shader_parameter("ao_tex", _texture("res://media/%s_ao.jpg" % material_name))
    surface.set_shader_parameter("metal_tex", _texture("res://media/%s_metal.jpg" % material_name))
    surface.set_shader_parameter("normal_depth", 0.84 if sculpted_bark else 0.68)
    surface.set_shader_parameter("metallic_scale", 0.72 if material_name in ["iron", "tarnish", "tin", "red", "copper"] else 0.12)
    return surface

func _world_position(survey_position: Array) -> Vector3:
    return Vector3(float(survey_position[0]), float(survey_position[2]), -float(survey_position[1]))

func _load_scanned_props() -> void:
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SURVEY_FILE))
    if not parsed is Dictionary:
        return
    var models: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://models/polyhaven/manifest.json"))
    var model_paths: Dictionary = {}
    for asset in models:
        model_paths[asset] = "res://models/polyhaven/%s/%s" % [asset, models[asset]["model_file"]]
    var kits: Dictionary = {}
    var instances := 0
    var total: int = parsed.get("scanned_props", []).size()
    var aged_materials := {}
    for spec in parsed.get("scanned_props", []):
        if loading and Time.get_ticks_msec() - loading.last_tick > 110:
            await loading.show_progress("正在载入近景与植被", 72. + 24. * instances / maxf(1., total))
        if not spec is Dictionary or not model_paths.has(spec.get("asset", "")):
            push_error("Unregistered environment model " + str(spec))
            continue
        var asset := String(spec["asset"])
        if not kits.has(asset):
            kits[asset] = load(model_paths[asset]) as PackedScene
        var packed: PackedScene = kits[asset]
        if packed == null:
            push_warning("Could not import scanned set dressing: " + String(spec["asset"]))
            continue
        var instance := packed.instantiate() as Node3D
        if instance == null:
            push_warning("Scanned asset did not produce a Node3D: " + String(spec["asset"]))
            continue
        var position: Array = spec.get("position", [0.0, 0.0, 0.0])
        var rotation: Array = spec.get("rotation_degrees", [0.0, 0.0, 0.0])
        var piece := String(spec.get("piece", ""))
        if not piece.is_empty():
            # Library scans contain a whole row of samples. Select just ONE, at its own pivot.
            var selected := instance.find_child(piece, true, false) as MeshInstance3D
            if not selected:
                push_error("Missing scan piece: " + piece)
                instance.free()
                continue
            var isolated := MeshInstance3D.new()
            isolated.mesh = selected.mesh
            instance.free()
            instance = isolated
            instance.visibility_range_end = 72.0
            instance.visibility_range_end_margin = 7.0
        instance.name = "PolyHaven_" + String(spec["asset"])
        instance.position = Vector3(float(position[0]), float(position[2]), -float(position[1]))
        instance.rotation_degrees = Vector3(float(rotation[0]), float(rotation[1]), float(rotation[2]))
        var scale_value: float = float(spec.get("scale", 1.0))
        instance.scale = Vector3.ONE * scale_value
        add_child(instance)
        instances += 1
        # Damp wood and exposed stones share the valley's muted palette. Keep the
        # source scan unmodified: other instances can still be used independently.
        if spec["asset"] in ["dead_tree_trunk", "dead_tree_trunk_02", "tree_stump_01", "tree_stump_02", "pine_roots", "rock_moss_set_02", "rock_moss_set_01"]:
            var parts := instance.find_children("*", "MeshInstance3D", true, false)
            if instance is MeshInstance3D:
                parts.append(instance)
            for part in parts:
                for index in part.mesh.get_surface_count():
                    var raw: Material = part.get_active_material(index)
                    if raw is StandardMaterial3D:
                        if aged_materials.has(raw):
                            part.set_surface_override_material(index, aged_materials[raw])
                            continue
                        var damp := raw.duplicate() as StandardMaterial3D
                        damp.albedo_color = Color(.70,.705,.70) if spec["asset"] == "dead_tree_trunk_02" else Color(.84,.835,.81)
                        damp.metallic_specular = .16
                        damp.normal_scale = .76
                        aged_materials[raw] = damp
                        part.set_surface_override_material(index, damp)
        # The enamel on exposed drums is chalky and darkened, not identical new blue paint.
        if spec["asset"] == "barrel_03":
            var tones := [Color(.56,.52,.446),Color(.55,.43,.327),Color(.44,.456,.392),Color(.67,.598,.525)]
            for part in instance.find_children("*", "MeshInstance3D", true, false):
                for index in part.mesh.get_surface_count():
                    var source: Material = part.get_active_material(index)
                    if source is StandardMaterial3D:
                        var aged := source.duplicate() as StandardMaterial3D
                        aged.albedo_color = tones[abs(roundi(instance.position.x*3.17)) % tones.size()]
                        aged.roughness = .98
                        part.set_surface_override_material(index, aged)
        var collider_size: Array = spec.get("collider_size", [])
        if collider_size.size() == 3:
            var body := StaticBody3D.new()
            var shape_node := CollisionShape3D.new()
            var shape := BoxShape3D.new()
            shape.size = Vector3(float(collider_size[0]), float(collider_size[1]), float(collider_size[2]))
            shape_node.shape = shape
            shape_node.position.y = float(spec.get("collider_center_y", 0.0))
            body.add_child(shape_node)
            instance.add_child(body)
    print("Scan instances: ", instances, " | kits: ", kits.size())

func _load_chapel_icon() -> void:
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SURVEY_FILE))
    if not parsed is Dictionary:
        return
    var panel: Variant = parsed.get("icon_panel", {})
    if not panel is Dictionary:
        return
    var texture := load("res://media/icon_chapel_weathered.jpg") as Texture2D
    if texture == null:
        push_warning("Could not load the chapel's public-domain icon texture")
        return
    var quad := QuadMesh.new()
    var size: Array = panel.get("size", [1.74, 3.12])
    quad.size = Vector2(float(size[0]), float(size[1]))
    var material := StandardMaterial3D.new()
    material.albedo_texture = texture
    material.roughness = 0.98
    material.metallic = 0.0
    material.cull_mode = BaseMaterial3D.CULL_DISABLED
    material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
    material.emission_enabled = true
    material.emission = Color(0.20, 0.13, 0.075)
    material.emission_energy_multiplier = 0.22
    var icon := MeshInstance3D.new()
    icon.name = "Weathered_Sinai_icon"
    icon.mesh = quad
    icon.material_override = material
    icon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var position: Array = panel.get("position", [3.30, 40.5, 4.63])
    icon.position = Vector3(float(position[0]), float(position[2]), -float(position[1]))
    icon.rotation.y = -PI * 0.5
    add_child(icon)

func _load_lights() -> void:
    if not FileAccess.file_exists(SURVEY_FILE):
        return
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SURVEY_FILE))
    if not parsed is Dictionary:
        return
    for light_data in parsed.get("lights", []):
        if light_data.size() < 8:
            continue
        var light := OmniLight3D.new()
        light.position = _world_position(light_data.slice(0, 3))
        light.light_color = Color(light_data[3], light_data[4], light_data[5])
        light.light_energy = float(light_data[6])
        light.omni_range = float(light_data[7])
        light.omni_attenuation = 1.2
        light.shadow_enabled = false
        add_child(light)
        if light_data.size() > 8 and bool(light_data[8]):
            flicker_lights.append(light)
            flicker_base.append(float(light_data[6]))

func _create_player() -> void:
    player = CharacterBody3D.new()
    player.name = "Explorer"
    player.set_script(PlayerScript)
    player.position = Vector3(float(spawn_position[0]), float(spawn_position[2]) + 0.12, -float(spawn_position[1]))
    player.rotation.y = 0.118
    var collider := CollisionShape3D.new()
    var capsule := CapsuleShape3D.new()
    capsule.radius = 0.31
    capsule.height = 1.78
    collider.shape = capsule
    collider.position.y = 0.89
    player.add_child(collider)
    var camera := Camera3D.new()
    camera.name = "FirstPersonCamera"
    camera.position.y = 1.61
    camera.fov = 58.0
    camera.rotation.x = 0.023
    camera.near = 0.06
    camera.far = 365.0
    player.add_child(camera)
    var flashlight := SpotLight3D.new()
    flashlight.name = "Flashlight"
    flashlight.position = Vector3(0.10, -0.11, -0.12)
    flashlight.rotation_degrees.x = -2.0
    flashlight.light_color = Color(0.77, 0.82, 0.84)
    flashlight.light_energy = 3.1
    flashlight.spot_range = 27.0
    flashlight.spot_angle = 36.0
    flashlight.spot_angle_attenuation = 1.6
    flashlight.shadow_enabled = true
    flashlight.visible = false
    camera.add_child(flashlight)
    add_child(player)

func _create_hud() -> void:
    hud = HudScript.new()
    add_child(hud)
    hud.set_landmarks(landmarks)



func _capture_single_view() -> void:
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    var shot := get_viewport().get_texture().get_image()
    var output_path := ProjectSettings.globalize_path("res://../checks/scene-first-frame.png")
    print("Capture result: ", shot.save_png(output_path), " | ", output_path)
    get_tree().quit()

func _capture_walk_checkpoint(point: Array) -> void:
    var camera := player.get_node("FirstPersonCamera") as Camera3D
    camera.rotation = Vector3.ZERO
    var intended_views := {
        "southern verge": Vector3(-11.96, 2.,17.17),
        "truck track": Vector3(-12.1, 2.,17.71),
        "truck shoulder": Vector3(-21., 1.5,29.4),
        "former thorns": Vector3(-18.73,1.7,27.69),
        "weathered stump": Vector3(-19.41,.54,28.69),
        "log approach": Vector3(-21.24,.16,27.41),
        "edge of furrow": Vector3(-19.33,.23,27.96),
        "grass hollow": Vector3(-24.65,1.1,34.2),
        "village sightline": Vector3(-13.41,2.72,16.28),
        "gate approach": Vector3(-25.15,.86,36.11),
        "stone gap": Vector3(-28.5,1.35,39.4),
        "upper bank": Vector3(-23.55,2.1,32.5),
        "outer slope": Vector3(-11.2,4.25,9.5),
        "orchard return": Vector3(-22.5,2.4,30.),
        "through gap": Vector3(-16.,2.14,18.1),
        "north of gate": Vector3(-23.3,.48,27.29),
        "west of log": Vector3(-20.33,.29,27.13),
        "behind trunk": Vector3(-19.1,.51,27.53),
        "lorry return": Vector3(-12.,1.44,17.3),
        "lorry rear": Vector3(-12.2,1.61,17.17),
        "old lane": Vector3(-10.9,3.37,4.5),
        "truck junction":Vector3(-11.57, 2.16, 5.13),
        "postal alley":Vector3(-10.7, 3.48, 3.22),
        "postal canopy":Vector3(-11.61, 2.38, 4.71),
        "postal sill":Vector3(-12.51, 1.58, .21),
        "sorting room":Vector3(-14.82, 1.62, .38),
        "letters corridor":Vector3(-8., 2.12, 2.82),
        "post rear garden":Vector3(-11.17, 3.14, -2.15),
        "alley return":Vector3(-7.91, 2.86, .72),
        "burned lane":Vector3(-8.68, 3.11, 1.66),
        "facing flats":Vector3(10.82, 3.86, -4.53),
        "flats corner":Vector3(11.1, 4.11, -4.14),
        "flats approach":Vector3(11.49, 3.21, -3.38),
        "courtyard entrance":Vector3(11.28, 2.35, -2.97),
        "flats sill":Vector3(10.39, 1.81, -5.62),
        "lost bedroom":Vector3(8.27, 2.45, -2.54),
        "heating riser":Vector3(13.51, 1.48, -9.13),
        "flats north yard":Vector3(10.12, 3.87, -8.07),
        "old garden":Vector3(13.48, 3.42, -8.05),
        "parish return":Vector3(-7.84, 4.28, -34.42),
        "gate crossroad":Vector3(-7.7, 3.34, -29.12),
        "gate verge":Vector3(-9., 4.86, -36.41),
        "southern approach": Vector3(-6.5, 3.2, -40.5),
        "checkpoint gate": Vector3(-6.5, 4.0, -40.5),
        "chapel approach": Vector3(-6.5, 4.3, -40.5),
        "south nave door": Vector3(2.8, 3.1, -40.5),
        "nave interior": Vector3(4.2, 4.1, -40.5),
        "apse approach": Vector3(4.3, 3.6, -40.5),
        "apse threshold": Vector3(4.3, 3.8, -40.5),
        "inside apse": Vector3(-3.8, 3.8, -40.5),
        "nave return": Vector3(-10.9, 2.0, -35.8),
        "chapel exit": Vector3(7.0, 2.5, -43.0),
        "south-east loop": Vector3(-6.5, 4.0, -40.5),
        "east road north bend": Vector3(14.5, 2.2, -70.5),
        "river approach": Vector3(14.5, 2.2, -70.5),
        "station causeway": Vector3(14.5, 2.2, -70.5),
        "low-water shore": Vector3(14.5, 2.2, -70.5),
        "bridge ramp footing": Vector3(35.0, 2.0, -71.4),
        "bridge ramp middle": Vector3(35.0, 2.0, -71.4),
        "bridge ramp upper landing": Vector3(35.0, 2.0, -71.4),
        "mid-bridge overlook": Vector3(-6.5, 4.0, -40.5),
        "south churchyard edge": Vector3(-7.2, 4.6, -36.9),
        "east nave outer corner": Vector3(-4.7, 4.3, -37.6),
        "granary road junction": Vector3(20.0, 1.86, -36.7),
        "village north-south road": Vector3(17.7, 1.74, -12.2),
        "north block lane": Vector3(29.2, 1.81, -18.4),
        "granary west threshold": Vector3(34., 2.91, -2.94),
        "granary through aisle": Vector3(36.8, 2.87, -1.86),
        "service bay": Vector3(42.3, 2.9, -95),
        "upper catwalk": Vector3(40, 3.2, -104),
        "down to the main": Vector3(51.87, 1.74, -71.6),
        "pipe brackets": Vector3(42.3, 0.78, -89.0),
        "east valve": Vector3(38.6, 1.75, -89.16),
        "west valve": Vector3(41.35, 2.05, -91.29),
        "crane foot": Vector3(36, 4.4, -110.6),
        "north crossing": Vector3(36, 4.9, -111.0),
        "embankment ramp": Vector3(35.78, 4.32, -111.31),
        "north landing": Vector3(36, 4.67, -110.28),
        "pump approach": Vector3(35.13, 3.52, -110.6),
        "pump threshold": Vector3(33.13, 3.13, -114.45),
        "intake": Vector3(32.1, 2.71, -112.42),
        "coupling": Vector3(39.64, 3.44, -117),
        "under crane": Vector3(34.31, 3.57, -119.13),
        "switchgear": Vector3(31.21, 2.83, -119.9),
        "hall return": Vector3(35.98, 2.65, -109.55),
        "west aisle": Vector3(27.94, 2.41, -116.0),
        "side portal": Vector3(24.0, 2.92, -114.21),
        "west yard": Vector3(30.6, 4.14, -115.31),
        "alder bank": Vector3(28.66, 3.66, -110.39),
        "mooring": Vector3(-13.0, 6.24, -40.5),
        "quay return": Vector3(39.7, 4.73, -111.13),
        "spalled brick": Vector3(40.2, 4.13, -111.4),
        "river path": Vector3(39.82, 1.41, -90),
        "head of ramp": Vector3(39.4, 1.29, -86),
        "return pipe": Vector3(40.8, 1.36, -87.36),
        "chamber turn": Vector3(43.85, 1.22, -89.45),
        "valve return": Vector3(44.08, 1.71, -72.14),
        "south crossing": Vector3(47.31, 1.27, -71.5),
        "climb to rails": Vector3(43.41, 2.35, -71.67),
        "back through bay": Vector3(25.4, 2.85, -71.72),
        "fracture": Vector3(53.7, 1.05, -71.95)
    }
    var label := String(point[0]).to_lower().replace(" ", "_")
    camera.fov = 39. if String(point[0]) == "mooring" else 58.
    camera.rotation.x = 0.023
    if intended_views.has(String(point[0])):
        var direction: Vector3 = intended_views[String(point[0])] - camera.global_position
        if direction.length_squared() > 0.001:
            player.rotation.y = atan2(-direction.x, -direction.z)
            camera.rotation.x = clampf(atan2(direction.y, Vector2(direction.x, direction.z).length()), -.65, .62)
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    var image := camera.get_viewport().get_texture().get_image()
    var prefix := "walk" if walk_test_name == "main" else "walk_"+walk_test_name
    var output_path := ProjectSettings.globalize_path("res://../checks/%s_%02d_%s.png" % [prefix, walk_test_index + 1, label])
    var result := image.save_png(output_path)
    var note := "SCREENSHOT | %02d %s | %s | %s" % [walk_test_index + 1, label, str(result), output_path]
    walk_test_lines.append(note)
    print(note)


func _capture_route() -> void:
    if hud:
        hud.visible = false
    player.set_physics_process(false)
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SURVEY_FILE))
    if not parsed is Dictionary:
        push_error("Could not read camera survey for route capture")
        get_tree().quit()
        return
    var shots: Array = parsed.get("shots", [])
    if OS.get_cmdline_user_args().has("--grove"):
        shots = JSON.parse_string(FileAccess.get_file_as_string("res://tests/grove.json"))
    if OS.get_cmdline_user_args().has("--north"):
        shots = shots.filter(func(row: Array): return String(row[0]).begins_with("north_"))
    for shot_data in shots:
        if shot_data.size() < 8:
            continue
        await _capture_survey_view(shot_data)
    print("Route capture complete: %d views" % shots.size())
    get_tree().quit()

func _capture_survey_view(shot_data: Array) -> void:
    var camera := player.get_node("FirstPersonCamera") as Camera3D
    var label := String(shot_data[0]).to_lower().replace(" ", "_")
    # Survey shots store x/north/eye-elevation, independent of local ground height.
    player.position = Vector3(float(shot_data[1]), 0.0, -float(shot_data[2]))
    player.rotation = Vector3.ZERO
    camera.position = Vector3(0.0, float(shot_data[3]), 0.0)
    camera.fov = float(shot_data[7])
    var target := Vector3(float(shot_data[4]), float(shot_data[6]), -float(shot_data[5]))
    camera.look_at(target, Vector3.UP)
    await get_tree().process_frame
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    var image := get_viewport().get_texture().get_image()
    var output_path := ProjectSettings.globalize_path("res://../checks/route_%s.png" % label)
    print("Route view %s: %s" % [label, image.save_png(output_path)])




