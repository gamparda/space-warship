extends SceneTree
## Turns the tables made by ship/make_lods.py into engine meshes.  godot --headless --path game/godot --script tools/pack_lods.gd -- LODDIR
func order(p: PackedVector3Array, n: PackedVector3Array, c: PackedColorArray, L: Array) -> Array:
	## same triangles in the order the graphics card likes, corners in the order they are first used
	for l in L:
		var st := SurfaceTool.new(); var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_INDEX] = l[1]; st.create_from_arrays(a); st.optimize_indices_for_cache(); l[1] = st.commit_to_arrays()[Mesh.ARRAY_INDEX]
	var to := PackedInt32Array(); to.resize(p.size()); to.fill(-1); var P := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray()
	for l in L:
		var I: PackedInt32Array = l[1]
		for k in I.size():
			var i := I[k]
			if to[i] < 0: to[i] = P.size(); P.append(p[i]); if n.size(): N.append(n[i])
			if C.size() < P.size() and c.size(): C.append(c[i])
			I[k] = to[i]
		l[1] = I
	return [P, N, C, L]
func build(p: PackedVector3Array, n: PackedVector3Array, c: PackedColorArray, L: Array) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = p; if n.size(): a[Mesh.ARRAY_NORMAL] = n
	if c.size(): a[Mesh.ARRAY_COLOR] = c
	a[Mesh.ARRAY_INDEX] = L[0][1]; var lods := {}; for k in range(1, L.size()): lods[L[k][0] * 1.4] = L[k][1]          # 1.4: switch while the error is still under 0.7 pixel
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], lods); return m
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var dir := a[0]
	for f in DirAccess.get_files_at(dir):
		if not f.ends_with(".lod"): continue
		var h := FileAccess.open(dir + "/" + f, FileAccess.READ); var nv := h.get_32(); var nl := h.get_32(); var t := h.get_buffer(nv * 40).to_float32_array(); var p := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var L := []
		for i in nv: var o := i * 10; p.append(Vector3(t[o], t[o + 1], t[o + 2])); n.append(Vector3(t[o + 3], t[o + 4], t[o + 5]).normalized()); c.append(Color(t[o + 6], t[o + 7], t[o + 8], t[o + 9]))
		for k in nl: var e := h.get_float(); var q := h.get_32(); L.append([e, h.get_buffer(q * 4).to_int32_array()])
		for l in L: for i in range(0, l[1].size(), 3): var x: int = l[1][i + 1]; l[1][i + 1] = l[1][i + 2]; l[1][i + 2] = x          # Godot winds the other way
		var S := []; for l in L: S.append([l[0], l[1].duplicate()])
		var r := order(p, n, c, L); var m := build(r[0], r[1], r[2], r[3])
		var at := {}; var w := PackedVector3Array(); var to := PackedInt32Array()                    # shadows and depth only need places
		for v in p:
			if not at.has(v): at[v] = w.size(); w.append(v)
			to.append(at[v])
		for l in S: var I: PackedInt32Array = l[1]; for k in I.size(): I[k] = to[I[k]]; l[1] = I
		r = order(w, PackedVector3Array(), PackedColorArray(), S); m.shadow_mesh = build(r[0], r[1], r[2], r[3])
		ResourceSaver.save(m, "res://models/lod/" + f.get_basename() + ".res", ResourceSaver.FLAG_COMPRESS); print("PACK ", f, " ", nv, " corners, ", nl, " levels")
	quit()
