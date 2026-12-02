extends Node
## Autoload AudioService (doc §8.5): procedural SFX only — no external
## audio files. Tones are synthesized into AudioStreamWAV at runtime.
## Gentle sounds only: nothing startling or punitive for mistakes.

const MIX_RATE: int = 22050

var _sfx_player: AudioStreamPlayer
var _music_player: AudioStreamPlayer
var _music_stream: AudioStream

## Redesign Slice 1: real music loop (CC0, see ART_CREDITS.md).
## "Cheesy Loop 1" by Tozan, opengameart.org/node/144127, 49 s Ogg.
## The file is a binary and travels via web-UI upload like the PNGs;
## if it is missing, the game falls back to the procedural loop.
const MUSIC_FILE: String = "res://assets/audio/music_loop.ogg"
const MUSIC_CREDIT: String = "Cheesy Loop 1 by Tozan (CC0, opengameart.org/node/144127)"


func _ready() -> void:
	_sfx_player = AudioStreamPlayer.new()
	_sfx_player.bus = "Master"
	add_child(_sfx_player)
	_music_player = AudioStreamPlayer.new()
	_music_player.bus = "Master"
	_music_player.volume_db = -14.0
	add_child(_music_player)
	_music_stream = _load_music_loop()
	_apply_settings()


## Real CC0 loop file when it exists, procedural lullaby otherwise.
func _load_music_loop() -> AudioStream:
	if ResourceLoader.exists(MUSIC_FILE):
		var file_stream: AudioStream = load(MUSIC_FILE) as AudioStream
		if file_stream != null:
			if file_stream is AudioStreamOggVorbis:
				(file_stream as AudioStreamOggVorbis).loop = true
			elif file_stream is AudioStreamWAV:
				(file_stream as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
			return file_stream
	return _make_music_loop()


## True when the real music file is present in the project.
func has_real_music() -> bool:
	return ResourceLoader.exists(MUSIC_FILE)


## "file" when the real loop plays, "procedural" for the synth fallback.
func music_source() -> String:
	return "file" if has_real_music() else "procedural"


func music_credit() -> String:
	return MUSIC_CREDIT


func _apply_settings() -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node == null:
		return
	_sfx_player.volume_db = 0.0 if save_node.sound_enabled else -80.0
	if save_node.music_enabled:
		if not _music_player.playing:
			_music_player.stream = _music_stream
			_music_player.play()
	else:
		_music_player.stop()


func refresh_settings() -> void:
	_apply_settings()


func _tone(freqs: Array, note_len: float, wave: String = "sine", volume: float = 0.5) -> AudioStreamWAV:
	var total: int = int(MIX_RATE * note_len * freqs.size())
	var data: PackedByteArray = PackedByteArray()
	data.resize(total * 2)
	var idx: int = 0
	for n in freqs.size():
		var freq: float = float(freqs[n])
		var samples: int = int(MIX_RATE * note_len)
		for i in samples:
			var t: float = float(i) / MIX_RATE
			var env: float = 1.0 - float(i) / float(samples)
			env *= env
			var s: float = 0.0
			if wave == "sine":
				s = sin(TAU * freq * t)
			elif wave == "triangle":
				s = asin(sin(TAU * freq * t)) * 0.9
			else:
				s = sin(TAU * freq * t)
			var v: int = int(clampf(s * env * volume, -1.0, 1.0) * 32767.0)
			data.encode_s16(idx * 2, v)
			idx += 1
	var stream: AudioStreamWAV = AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = MIX_RATE
	stream.stereo = false
	stream.data = data
	return stream


func _make_music_loop() -> AudioStreamWAV:
	# Soft 8-note lullaby loop (C major pentatonic), ~4 seconds, loops.
	var notes: Array = [523.25, 587.33, 659.25, 783.99, 659.25, 587.33, 523.25, 392.0]
	return _tone(notes, 0.5, "triangle", 0.22)


func _play(stream: AudioStreamWAV) -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node != null and not save_node.sound_enabled:
		return
	_sfx_player.stream = stream
	_sfx_player.play()


func play_click() -> void:
	_play(_tone([880.0], 0.07, "sine", 0.35))


func play_correct() -> void:
	_play(_tone([523.25, 659.25, 783.99], 0.12, "sine", 0.5))


func play_wrong() -> void:
	# Gentle low "try again" — soft, never harsh.
	_play(_tone([330.0, 262.0], 0.16, "sine", 0.35))


func play_hint() -> void:
	_play(_tone([659.25, 880.0], 0.1, "sine", 0.4))


func play_unlock() -> void:
	_play(_tone([392.0, 523.25, 659.25, 783.99, 1046.5], 0.11, "triangle", 0.45))


func play_reward() -> void:
	_play(_tone([523.25, 659.25, 783.99, 1046.5, 1318.5], 0.12, "triangle", 0.45))


func play_star() -> void:
	_play(_tone([1046.5, 1318.5], 0.12, "sine", 0.45))
