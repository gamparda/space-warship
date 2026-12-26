extends SceneTree
## Simple shapes of the two big hulls for see-through pictures of them (phantoms, the hologram on the bridge).
## godot --headless --path game/godot -s ../tools/ghost_mesh.gd
func _init() -> void:
	for q in [["titan", "Titan", 16000], ["spine", "Hull", 8000], ["dagger", "Dagger", 8000], ["longbow", "Longbow", 12600], ["quiver", "Quiver", 20000], ["sparrow", "Sparrow", 7000], ["mule", "Mule", 8000], ["ox", "Ox", 9000], ["aegis", "Aegis", 8000], ["heron", "Heron", 7000], ["wasp", "Wasp", 8000], ["magpie", "Magpie", 8000], ["badger", "Badger", 8000], ["boar", "Boar", 8000], ["porcupine", "Porcupine", 9000], ["swift", "Swift", 6000], ["moth", "Moth", 9000], ["rhino", "Rhino", 9000], ["jackal", "Jackal", 9000], ["greyhound", "Greyhound", 9000], ["wolfhound", "Wolfhound", 12000], ["hermit", "Hermit", 12000], ["mammoth", "Mammoth", 14000], ["crane", "Crane", 12000], ["tortoise", "Tortoise", 12000], ["mastiff", "Mastiff", 14000], ["hyena", "Hyena", 14000], ["finch", "Finch", 6000], ["vulture", "Vulture", 14000], ["cheetah", "Cheetah", 14000]]:
		if not ResourceLoader.exists("res://models/%s.glb" % q[0]): continue          # the two escorts: put their glb there for the moment
		var s: Node = load("res://models/%s.glb" % q[0]).instantiate(); var src: Mesh
		for m in s.find_children("*", "MeshInstance3D", true, false): if String(m.name).trim_suffix("_001").trim_suffix(".001") == q[1]: src = m.mesh
		var st := SurfaceTool.new(); var all := 0; st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for k in src.get_surface_count():
			var A := src.surface_get_arrays(k); var n := (A[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3; all += n; var B := []; B.resize(Mesh.ARRAY_MAX); B[0] = A[0]; B[1] = A[1]; B[Mesh.ARRAY_INDEX] = A[Mesh.ARRAY_INDEX]; var one := ArrayMesh.new(); one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, B); st.append_from(one, 0, Transform3D.IDENTITY)
		st.set_smooth_group(-1); st.index(); var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, st.commit_to_arrays()); im.generate_lods(60., 0., []); var best := -1; var got := []
		for i in im.get_surface_lod_count(0): var n := im.get_surface_lod_indices(0, i).size() / 3; got.append(n); if best < 0 or absi(n - q[2]) < absi(got[best] - q[2]): best = i
		var A := im.get_surface_arrays(0); var I := im.get_surface_lod_indices(0, best); var map := {}; var V := PackedVector3Array(); var N := PackedVector3Array(); var J := PackedInt32Array()
		for i in I:
			if not map.has(i): map[i] = V.size(); V.append(A[0][i]); N.append(A[1][i])
			J.append(map[i])
		var o := []; o.resize(Mesh.ARRAY_MAX); o[0] = V; o[1] = N; o[Mesh.ARRAY_INDEX] = J; var out := ArrayMesh.new(); out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o)
		ResourceSaver.save(out, "res://models/lod/%s_far.res" % q[1], ResourceSaver.FLAG_COMPRESS); print("GHOST %s %d triangles -> %d, choices %s, box %s was %s" % [q[1], all, J.size() / 3, got, out.get_aabb().size, src.get_aabb().size]); s.free()
	quit()
