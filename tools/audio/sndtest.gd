extends SceneTree
# Behaviour of src/snd.gd with music, jingles and quick changes. Silent: python tools/g.py --headless --time 60 -s res://tools/audio/sndtest.gd
var S
func wait(t): await create_timer(t).timeout
func st(tag): print(tag, " | now=", S.now, " m: play=", S._m.playing, " paused=", S._m.stream_paused, " db=%.0f" % S._m.volume_db, " pos=%.2f" % S._m.get_playback_position(), " old: play=", S._old.playing, " paused=", S._old.stream_paused, " j=", S._j.playing)
func _init(): run()
func run():
	await process_frame
	S = root.get_node_or_null("Snd")
	if S == null: S = load("res://src/snd.gd").new(); root.add_child(S)
	await process_frame
	var js = []
	for k in S.loops:
		if not S.loops[k].get("loop", false): js.append(k)
	print("jingles ", js)
	S.music("thornwick"); await wait(1.0); st("1 music")
	S.jingle(js[0]); await wait(.3); st("2 in jingle, want m paused, j")
	S._j.seek(S._j.stream.get_length() - .2); await wait(.6); st("3 after jingle, want m going on")
	S.jingle(js[0]); await wait(.2); S.music("shop"); await wait(.2); st("4 changed during jingle")
	S._j.seek(S._j.stream.get_length() - .2); await wait(.8); st("5 after, want shop playing")
	S.music("thornwick"); await wait(1.0); st("6 back, want playing and not paused, pos about 1")
	S.music("shop"); await wait(.1); S.music("thornwick"); await wait(1.0); st("7 quick there and back, db 0")
	S.music("", 0.02); await wait(.3); st("8 silence")
	quit()
