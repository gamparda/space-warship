class_name HudSide extends HudBase
## The panel with the state of our own ship. Redrawn only when a new report comes in.
var hud: Control; var want := 0.
func _draw() -> void: if main and main.st.size(): status(main.st.me, main.target())

func status(m: Dictionary, t: Dictionary) -> void:
	var D: Array = main.net.design.mods; var tech: bool = hud.big; var small: Array = (["field", "inertia", "nano", "phantom", "torp"] if tech else ["field", "phantom", "torp"]).filter(func(k): return main.net.has(k)); var h := (190. + 33. * ceili(m.tur.size() / 8.) if tech else 228.) + 22. * small.size(); var o := Vector2(14, size.y - h - 12); panel(Rect2(o, Vector2(318, h))); var tot := 0.; var sen := 0.; var sn := maxf(1, D.filter(func(x): return x.type == "sensor").size())
	for i in D.size(): tot += m.mods[i][0]; if D[i].type == "sensor": sen += m.mods[i][0] * m.mods[i][1] / sn
	tot /= D.size(); var y := 24.
	var rows := []
	if tech and "field" in small: rows.append(["왜곡장", m.load if m.col <= 0 else 1., "재가동 %d초" % ceili(m.col) if m.col > 0 else "부하 %d%%" % (m.load * 100) if m.fld > .05 else "꺼짐", RD if m.load > .7 or m.col > 0 else Color(.55, .5, 1)])
	if "inertia" in small: rows.append(["관성 부채", m.debt, "%d%%" % (m.debt * 100), RD if m.debt > .7 else Color(.5, .75, 1)])
	if "nano" in small: rows.append(["나노 재료", m.mat, "%d%%" % (m.mat * 100), Color(.3, .9, .7)])
	if "field" in small and not tech: rows.append(["왜곡장", m.fld if m.col <= .2 else 1., "재가동 %d초" % ceili(m.col) if m.col > .2 else "켜짐" if m.fld > .05 else "자동 대기", RD if m.col > .2 else Color(.55, .5, 1)])
	if "phantom" in small: rows.append(["허상", 1. - m.pcd / maxf(1, main.net.design.get("pcm", 180.)), "%d초" % m.pcd if m.pcd > 0 else "준비됨", Color(.4, .7, 1)])
	if "torp" in small: rows.append(["어뢰", 1. - m.trl / maxf(1, main.net.design.get("trm", 35.)), "%d초" % ceili(m.trl) if m.trl > 0 else "%d발 준비" % m.trn, OR])
	for r in [["열", m.heat, "%d%%" % (m.heat * 100), RD if m.heat > .8 else OR if m.heat > .5 else Color(.75, .6, .45)], ["축전기", m.e, "%d%%" % (m.e * 100), RD if m.dark > 0 else Color(.35, .65, 1)], ["추력", m.thr, "%.2f g" % m.g, TX], ["센서", sen, "%d%%" % (sen * 100), CY], ["함체", tot, "%d%%" % (tot * 100), RD if tot < .5 else GR.darkened(.15)]] + rows:
		txt(o + Vector2(12, y), r[0], DIM.lightened(.25), 13); draw_rect(Rect2(o + Vector2(76, y - 9), Vector2(150, 7)), Color(.09, .13, .16)); draw_rect(Rect2(o + Vector2(76, y - 9), Vector2(150 * clampf(r[1], 0, 1), 7)), r[3]); txt(o + Vector2(236, y), r[2], TX, 13)
		if r[0] == "추력" and not m.match: var tx: float = o.x + 76 + 150 * main.want; draw_colored_polygon(PackedVector2Array([Vector2(tx, o.y + y - 2), Vector2(tx - 5, o.y + y + 6), Vector2(tx + 5, o.y + y + 6)]), GR)
		y += 22
	txt(o + Vector2(12, y), "탄약 %d" % m.ammo, TX, 13); txt(o + Vector2(92, y), "미사일 %d" % m.mis, TX if m.mrl <= 0 else DIM, 13); txt(o + Vector2(176, y), "%d m/s" % m.vel.length(), TX, 13); txt(o + Vector2(256, y), "격침 %d" % m.kills, TX, 13); y += 14
	for i in m.tur.size():
		var u: Array = m.tur[i]; var x: Array = m.mods[u[0]]; var q := ["파괴", RD] if x[0] <= 0 else ["정전", RD] if not x[1] else ["과열", RD] if m.hot else ["차단", DIM] if m.dark > 0 or m.spool > 0 else ["%d%%" % (u[3] * 100), Color(.4, .68, 1)] if u[3] < 1 else ["멂", OR] if u[7] == m.tgt and t.has("pos") and t.pos.length() > main.net.design.get("reach", 1e9) else ["대기", DIM] if u[7] < 0 else ["사각", OR] if not u[4] else ["가림", OR] if u[6] else ["조준", GR] if u[5] else ["선회", TX]
		if tech:
			var p := o + Vector2(12 + (i % 8) * 37, y + (i / 8) * 33); draw_rect(Rect2(p, Vector2(34, 30)), Color(q[1], .5), false, 1); mid(p + Vector2(17, 12), str(i + 1), OR if u[7] >= 0 and u[7] == m.tgt else CY if u[7] >= 0 else DIM, 10); mid(p + Vector2(17, 26), q[0], q[1], 11)
			continue
		var tw := 49.5 if m.tur.size() <= 6 else 37.; var p := o + Vector2(12 + i * tw, y); draw_rect(Rect2(p, Vector2(tw - 4, 42)), LN, false, 1); mid(p + Vector2(tw / 2 - 2, 16), str(i + 1), DIM, 12); mid(p + Vector2(tw / 2 - 2, 34), q[0], q[1], 13 if tw > 40 else 11)
	txt(o + Vector2(12, h - 8), "%d fps" % hud.fps, Color(DIM, .7), 10)
	if m.get("nc", 1) > 1:
		var ready := 0; for k in main.st.trk: ready += int(k.get("lk", 0) and k.l >= 3 and k.get("alive", 1) != 0)
		var on := {}; for u in m.tur: if u[5] and u[7] >= 0: on[int(u[7])] = 1
		txt(o + Vector2(76, h - 8), "동시 락온 %d / %d척   포탑이 겨눈 적 %d척" % [ready, m.nc, on.size()], GR if ready > 1 else DIM.lightened(.2), 12)
