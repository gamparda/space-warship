extends SceneTree
## Cuts the door surrounds out of the room models, so that they can stay when the room behind a shut door is not drawn.
## Run again after exporting the interior and importing it (it reads the imported models):   godot --headless --path game/godot -s tools/door_frames.gd
func _init() -> void:
	for r in ["bridge", "reactor"]:
		var x: Array = JSON.parse_string(FileAccess.get_file_as_string("res://models/interior_%s.json" % r)).doors
		var s: Node = load("res://models/interior_%s.glb" % r).instantiate(); var src: Mesh = s.find_children("*", "MeshInstance3D", true, false)[0].mesh; var out := ArrayMesh.new(); var n := 0; var all := 0
		for k in src.get_surface_count():
			var a := src.surface_get_arrays(k); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var keep := PackedInt32Array(); var at := {}; var ids := PackedInt32Array(); all += I.size() / 3
			for t in range(0, I.size(), 3):
				if not x.any(func(d): return [0, 1, 2].all(func(j): return absf(V[I[t + j]].x - d[0]) <= 1.3) or [0, 1, 2].all(func(j): var v := V[I[t + j]]; return absf(v.x - d[0]) <= 3. and absf(v.z) < 2.6 and v.y > -.3 and v.y < 4.)): continue
				for j in 3:
					var i := I[t + j]
					if not at.has(i): at[i] = ids.size(); ids.append(i)
					keep.append(at[i])
			if keep.is_empty(): continue
			for c in a.size():
				if a[c] == null or c == Mesh.ARRAY_INDEX: continue
				var w: int = a[c].size() / V.size(); var b = a[c].duplicate(); b.resize(ids.size() * w)
				for q in ids.size(): for e in w: b[q * w + e] = a[c][ids[q] * w + e]
				a[c] = b
			a[Mesh.ARRAY_INDEX] = keep; out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); n += keep.size() / 3
		s.free(); print("%s: %d of %d triangles, error %d" % [r, n, all, ResourceSaver.save(out, "res://models/interior_frame_%s.res" % r, ResourceSaver.FLAG_COMPRESS)])
	quit()
