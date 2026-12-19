extends Node
# Props radiate into the street. The wind is a stereo bed with a different level under cover.
var wind: AudioStreamPlayer
var spots: Array[AudioStreamPlayer3D] = []
var feet: Array[AudioStreamPlayer] = []
var clips: Dictionary = {}
var player: CharacterBody3D
var last_position: Vector3
var distance := 0.0
var foot := 0
var muted := false
var active := true

func looped(key: String) -> AudioStreamWAV:
    var sample := load("res://sound/%s.wav" % key) as AudioStreamWAV
    sample.loop_mode = AudioStreamWAV.LOOP_FORWARD
    sample.loop_begin = 0
    sample.loop_end = roundi(sample.get_length() * sample.mix_rate)
    return sample

func spot(key: String, x: float, north: float, height: float, radius: float, db: float, offset: float = 0.) -> void:
    var emitter := AudioStreamPlayer3D.new()
    emitter.stream = looped(key)
    emitter.name = key
    emitter.position = Vector3(x,height,-north)
    emitter.volume_db = db
    emitter.unit_size = radius*.29
    emitter.max_distance = radius
    emitter.max_db = db + 2.
    add_child(emitter)
    emitter.play(offset)
    spots.append(emitter)

func start(walker: CharacterBody3D) -> void:
    player = walker
    last_position = player.global_position
    wind = AudioStreamPlayer.new()
    wind.stream = looped("gale_low")
    wind.volume_db = -28.
    add_child(wind)
    wind.play()
    spot("chapel_leaks",-4.54,37.64,1.58,14.,-14.)
    spot("toll",-16.45,40.5,9.1,53.,-20.)
    spot("loose_tin",-10.12,-3.8,4.66,19.,-17.)
    spot("loose_tin",31.,3.4,6.54,18.,-17.,17.35)
    spot("tether",10.46,3.14,4.12,16.,-21.,11.4)
    spot("tether",45.9,71.46,1.2,24.,-16.)
    spot("reedwater",15.,67.,-1.4,31.,-21.)
    spot("reedwater",41.,70.2,-1.42,32.,-22.,15.1)
    spot("reedwater",40.42,90.34,-1.3,25.,-19.,8.1)
    spot("tether",41.4,92.13,1.78,15.,-18.,4.55)
    spot("loose_tin",40.87,111.2,4.63,20.,-20.,7.67)
    spot("chapel_leaks",32.46,112.6,1.49,13.,-12.,3.17)
    spot("reedwater",22.,103.3,-1.45,17.,-21.,14.6)
    for key in ["dirt","brick","deck"]:
        for i in 3:
            var label: String = key+str(i)
            clips[label] = load("res://sound/%s.wav" % label)
    for i in 2:
        var source := AudioStreamPlayer.new()
        add_child(source)
        feet.append(source)

func set_active(enabled: bool) -> void:
    active = enabled
    wind.stream_paused = not active or muted
    for emitter in spots:
        emitter.stream_paused = not active or muted
    for source in feet:
        source.stream_paused = not active or muted
    last_position = player.global_position

func toggle_mute() -> void:
    muted = not muted
    set_active(active)

func _physics_process(delta: float) -> void:
    if not player or muted or not active:
        return
    var p := player.global_position
    var x := p.x
    var y := -p.z
    var nave := x > -19.2 and x < 4.2 and y > 35.45 and y < 45.6
    var flats := x > 7.74 and x < 15.55 and y > 1.86 and y < 10.7
    var post := x > -15.9 and x < -7.25 and y > -5.02 and y < 3.6
    var mill := x > 28.27 and x < 38.1 and y > -.31 and y < 6.9
    var bridge := y > 64. and y < 105.6 and x > 12.8 and x < 49.1 and p.y > -1.25
    var pump := x > 29. and x < 43. and y > 110. and y < 121.
    var sheltered := nave or flats or post or mill or pump
    var level := -28.0 if sheltered else (-15.8 if bridge else -19.0)
    wind.volume_db = move_toward(wind.volume_db,level,delta*9.)
    var stride := Vector2(p.x-last_position.x,p.z-last_position.z).length()
    last_position = p
    if not player.is_on_floor() or stride > .34:
        distance = 0.
        return
    distance += stride
    var running := Vector2(player.velocity.x,player.velocity.z).length() > 3.65
    if distance < (.76 if player.crouched else (1.48 if running else 1.28)):
        return
    distance = 0.0
    var material := "deck" if bridge or post else ("brick" if sheltered else "dirt")
    var source := feet[foot%2]
    source.stream = clips[material+str(foot%3)]
    source.pitch_scale = .91+.047*((foot*5)%6)
    source.volume_db = -24. if player.crouched else (-12. if running else -16.5)
    source.play()
    foot += 1

func stop_all() -> void:
    active = false
    if wind:
        wind.stop()
        wind.stream = null
    for emitter in spots:
        emitter.stop()
        emitter.stream = null
    for source in feet:
        source.stop()
        source.stream = null
    clips.clear()
