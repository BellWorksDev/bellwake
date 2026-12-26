extends SceneTree
# Records what the game plays across the loop jump of every track (20 s before, 20 s after), silently, as raw PCM.
# Run by joins.py.
func _init():
	var out=OS.get_cmdline_user_args()[0]
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://audio/loops.json"))
	var rate=int(AudioServer.get_mix_rate()); var n=0
	for k in d:
		if not d[k].loop or not ResourceLoader.exists("res://audio/music/"+k+".ogg"): continue
		var s=load("res://audio/music/"+k+".ogg"); s.loop=true; s.loop_offset=d[k].loop_start
		var a=s.instantiate_playback(); a.start(s.get_length()-20.0)
		var f=FileAccess.open(out+"/"+k+".raw",FileAccess.WRITE); var left=rate*40
		while left>0:
			var b=a.mix_audio(1.0,2048); f.store_buffer(b.to_byte_array()); left-=2048
		n+=1
	print(n," recorded at ",rate); quit()
