extends CharacterBody3D

const MOUSE_SPEED := 0.00165
const WALK_SPEED := 3.25
const SPRINT_SPEED := 5.15
const CROUCH_SPEED := 1.65
const GRAVITY := 19.0

var camera: Camera3D
var flashlight: SpotLight3D
var look_pitch := 0.023
var standing_camera_height := 1.61
var crouched_camera_height := 1.10
var crouched := false
var dry_footing: Vector3

func _ready() -> void:
    dry_footing = position
    camera = get_node("FirstPersonCamera") as Camera3D
    flashlight = camera.get_node("Flashlight") as SpotLight3D

func turn_view(amount: Vector2) -> void:
    rotate_y(-amount.x)
    look_pitch = clampf(look_pitch - amount.y, -1.40, 1.25)
    camera.rotation.x = look_pitch

func look_motion(event: InputEventMouseMotion) -> void:
    # Use raw screen motion for the same sensitivity at different viewport scales.
    var pixels := event.screen_relative if event.screen_relative != Vector2.ZERO else event.relative
    turn_view(pixels * MOUSE_SPEED)

func _physics_process(delta: float) -> void:
    var arrows := Vector2(
        float(Input.is_key_pressed(KEY_RIGHT)) - float(Input.is_key_pressed(KEY_LEFT)),
        float(Input.is_key_pressed(KEY_DOWN)) - float(Input.is_key_pressed(KEY_UP))
    )
    if not arrows.is_zero_approx():
        turn_view(arrows.normalized() * delta * 1.65)
    crouched = Input.is_key_pressed(KEY_CTRL)
    var target_height := crouched_camera_height if crouched else standing_camera_height
    camera.position.y = lerp(camera.position.y, target_height, min(delta * 9.0, 1.0))
    var input_axis := Vector2(
        float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)),
        float(Input.is_key_pressed(KEY_W)) - float(Input.is_key_pressed(KEY_S))
    )
    if input_axis.length_squared() > 1.0:
        input_axis = input_axis.normalized()
    var speed := CROUCH_SPEED if crouched else (SPRINT_SPEED if Input.is_key_pressed(KEY_SHIFT) else WALK_SPEED)
    var forward := -global_basis.z
    var right := global_basis.x
    var wish := (right * input_axis.x + forward * input_axis.y)
    wish.y = 0.0
    wish = wish.normalized() if wish.length_squared() > 0.001 else Vector3.ZERO
    velocity.x = move_toward(velocity.x, wish.x * speed, 16.0 * delta)
    velocity.z = move_toward(velocity.z, wish.z * speed, 16.0 * delta)
    if is_on_floor():
        if Input.is_key_pressed(KEY_SPACE):
            velocity.y = 4.7
        else:
            velocity.y = -0.35
    else:
        velocity.y -= GRAVITY * delta
    move_and_slide()
    # Keep a grounded return point outside the flood zone. Never record a jump or underwater footing.
    if global_position.y < -2.02:
        global_position = dry_footing + Vector3.UP * .08
        velocity = Vector3.ZERO
    elif is_on_floor() and global_position.y > -1.19 and get_floor_normal().y > .83:
        dry_footing = global_position
