extends SceneTree
# Loop test of every track in audio/loops.json; how to run it: docs/handoff/audio.md
func _init():
	var base="res://audio/"
	var d=JSON.parse_string(FileAccess.get_file_as_string(base+"loops.json"))
	var n=0; var bad=0; var worst=99.0
	for k in d:
		if not d[k].loop: continue
		var p=base+"music/"+k+".ogg"
		if not FileAccess.file_exists(p): continue
		var s=AudioStreamOggVorbis.load_from_file(p); s.loop=true; s.loop_offset=d[k].loop_start
		var a=s.instantiate_playback(); a.start(s.get_length()-1.0); var b=s.instantiate_playback(); b.start(d[k].loop_start-1.0)
		var x=PackedVector2Array(); var y=PackedVector2Array()
		while x.size()<132300: x.append_array(a.mix_audio(1.0,2048)); y.append_array(b.mix_audio(1.0,2048))
		var best=-99.0
		for lag in range(-4,5):
			var e=0.0; var q=0.0
			for i in range(30000,130000,3):
				var u=x[i].x; var v=y[i+lag].x; e+=(u-v)*(u-v); q+=u*u
			best=max(best,10*log(q/(e+1e-12))/log(10))
		var jump=0.0; var typ=0.0
		for i in range(40000,50000): jump=max(jump,abs(x[i+1].x-x[i].x)); typ=max(typ,abs(y[i+1].x-y[i].x))
		n+=1; worst=min(worst,best)
		if best<12 or jump>typ*1.6 or abs(s.get_length()-d[k].length)>.02: bad+=1; print("BAD ",k," ",best," ",jump," ",typ," ",s.get_length())
	print(n," loops, ",bad," bad, worst match ",worst); quit()
