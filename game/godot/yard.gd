class_name YardUI extends Control
## The dockyard of a career: the ship as a drawing, and on it everything that can be bought for it. What is ours, what it costs and what it does to the numbers comes from the server (data/cruiser.ups, data/common.ups); here are only the places, the words and the lines.
const ICON := {
	gun = "M3 12h13M16 9v6M19 12h2M6 9v6",
	long = "M2 12h20M7 9v6M12 9v6M17 9v6",
	cool = "M12 3v18M4 7.5l16 9M20 7.5l-16 9",
	dark = "M13 3L6 13h5l-1 8 8-11h-6z",
	pierce = "M3 12h15M13 7l5 5-5 5M21 5v14",
	torp = "M3 12l4-3h10l4 3-4 3H7zM7 9l-3-3M7 15l-3 3",
	fan = "M4 12L20 5M4 12h16M4 12l16 7",
	load = "M5 8a8 8 0 1 1-1 6M5 3v5h5",
	seek = "M12 4a8 8 0 1 0 .1 0M12 9a3 3 0 1 0 .1 0M12 1v5M12 18v5",
	tur = "M4 18h12M6 18v-6h8v6M14 14l7-6",
	two = "M3 18h9M4 18v-5h6v5M10 14l5-4M13 21h8M14 21v-4h5v4M19 18l3-2",
	burst = "M12 3v5M12 16v5M3 12h5M16 12h5M6 6l3 3M15 15l3 3M18 6l-3 3M9 15l-3 3",
	cross = "M4 5l16 14M4 19L20 5",
	eye = "M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12zM12 10a2 2 0 1 0 .1 0",
	dish = "M5 5a10 10 0 0 0 14 14zM12 12l5-5M9 19l-2 3",
	multi = "M6 6h4v4H6zM14 6h4v4h-4zM6 14h4v4H6zM14 14h4v4h-4z",
	split = "M4 12h5l5-6h6M9 12l5 6h6",
	brain = "M4 18c4 0 3-12 8-12M12 6l5 5M12 6l6-1M15 13a3 3 0 1 0 .1 0",
	ghost = "M4 14l5-3h9l3 3-3 2H7zM7 7h9l3 2",
	heat = "M7 20c-3-5 3-6 0-12M12 20c-3-5 3-6 0-12M17 20c-3-5 3-6 0-12",
	hull = "M5 4h14v16H5zM5 12h14",
	armor = "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z",
	slope = "M4 20L14 4M10 20L20 4",
	laser = "M3 20L14 9M12 7l5 5M17 7l4-4",
	ring = "M12 3c4 0 5 4 5 9s-1 9-5 9-5-4-5-9 1-9 5-9M2 12h20",
	flip = "M4 8h13l-4-4M20 16H7l4 4",
	tank = "M8 4h8a4 4 0 0 1 0 0v16H8zM8 9h8M8 15h8",
	puff = "M12 12h9M12 8l-8-3M12 12H3M12 16l-8 3",
	cut = "M4 4l16 16M4 12h5M15 12h5",
	fin = "M8 3h8l2 18H6zM7 9h10M7 15h11M12 3v18",
	vent = "M4 20h16M8 16V5M5 8l3-3 3 3M16 16V5M13 8l3-3 3 3",
	core = "M12 4a8 8 0 1 0 .1 0M12 4v4M5 16l4-2M19 16l-4-2M12 10a2 2 0 1 0 .1 0",
	drop = "M7 3h10v8H7zM12 14v7M9 18l3 3 3-3",
	bell = "M20 9v6l-6-1v-4zM14 10L4 5v14l10-5",
	flame = "M20 9v6h-5V9zM15 9L3 12l12 3",
	pump = "M12 6a6 6 0 1 0 .1 0M12 12l4-3M3 6h9M21 18h-9",
	turn = "M19 12a7 7 0 1 1-3-6M16 2v4h4",
	rev = "M20 12H6M10 7l-5 5 5 5M2 5v14",
	tilt = "M12 20V9M12 9l-5-5M12 9l5-5",
	tail = "M3 12c3-5 6 0 9-4M3 12c3 5 6 0 9 4M14 9h7v6h-7z",
	hotg = "M3 17l5-3h9l3 3-3 2H7zM8 10c-2-3 2-3 0-7M14 10c-2-3 2-3 0-7",
	paint = "M4 4h13v6H4zM17 7h3v5h-9v3M9 15h4v6H9z",
	barrel = "M2 9h15v6H2zM17 7h4v10h-4zM7 9v6M12 9v6",
	first = "M3 12h9M9 8l4 4-4 4M17 6v12M21 6v12",
	react = "M7 4h10v16H7zM7 9h10M7 15h10M12 9v6",
	ribs = "M4 4h16v16H4zM4 4l16 16M20 4L4 20",
	wire = "M3 7h6v10h6V7h6",
	ram = "M2 12h8M10 5l9 7-9 7zM21 4v16",
	plate = "M3 7h18v10H3zM7 12h3M12 12h5",
	box = "M4 7l8-4 8 4v10l-8 4-8-4zM4 7l8 4 8-4M12 11v10",
	hook = "M12 3v9M12 12a4 4 0 1 1-4 4",
	fold = "M3 6c6 0 6 12 18 12M3 18c6 0 6-12 18-12"}
const PART := {
	torp = '<rect x="824" y="285" width="232" height="32" rx="5"/><path d="M882 285v32"/><path d="M940 285v32"/><path d="M998 285v32"/><path d="M1056 289l22 12-22 12"/><rect x="824" y="583" width="232" height="32" rx="5"/><path d="M882 583v32"/><path d="M940 583v32"/><path d="M998 583v32"/><path d="M1056 587l22 12-22 12"/>',
	snipe = '<rect x="800" y="292" width="400" height="22" rx="11"/><path d="M880 292v22"/><path d="M960 292v22"/><path d="M1040 292v22"/><path d="M1120 292v22"/><rect x="800" y="586" width="400" height="22" rx="11"/><path d="M880 586v22"/><path d="M960 586v22"/><path d="M1040 586v22"/><path d="M1120 586v22"/><path d="M1498 440h52v20h-52zM1515 434v32M1535 434v32"/>',
	guns = '<path d="M600 322h84l-10 -24h-58zM670 310h92"/><path d="M600 578h84l-10 24h-58zM670 590h92"/>',
	armor = '<rect x="561" y="329" width="180" height="13" rx="2"/><rect x="561" y="558" width="180" height="13" rx="2"/><path d="M621 329v13m0 216v13M681 329v13m0 216v13"/><rect x="1055" y="329" width="162" height="13" rx="2"/><rect x="1055" y="558" width="162" height="13" rx="2"/><path d="M1109 329v13m0 216v13M1163 329v13m0 216v13"/>',
	pd = '<circle cx="590" cy="331" r="5"/><path d="M590 331l16 -10"/><circle cx="590" cy="569" r="5"/><path d="M590 569l16 10"/><circle cx="630" cy="331" r="5"/><path d="M630 331l16 -10"/><circle cx="630" cy="569" r="5"/><path d="M630 569l16 10"/><circle cx="690" cy="331" r="5"/><path d="M690 331l16 -10"/><circle cx="690" cy="569" r="5"/><path d="M690 569l16 10"/><circle cx="1080" cy="331" r="5"/><path d="M1080 331l16 -10"/><circle cx="1080" cy="569" r="5"/><path d="M1080 569l16 10"/><circle cx="1120" cy="331" r="5"/><path d="M1120 331l16 -10"/><circle cx="1120" cy="569" r="5"/><path d="M1120 569l16 10"/><circle cx="1180" cy="331" r="5"/><path d="M1180 331l16 -10"/><circle cx="1180" cy="569" r="5"/><path d="M1180 569l16 10"/>',
	ring = '<ellipse cx="548" cy="450" rx="22" ry="158"/><ellipse cx="548" cy="450" rx="14" ry="146"/>',
	fins = '<path d="M526 340l-14-222h60l-10 222zM526 560l-14 222h60l-10-222zM353 340l12-222h-52l-8 222zM353 560l12 222h-52l-8-222zM512 192h58M518 266h48M518 634h48M512 708h58M313 192h48M308 266h48M308 634h48M313 708h48"/>',
	aux = '<rect x="392" y="536" width="96" height="44" rx="22"/><path d="M416 536v44M464 536v44M440 536v-14"/>',
	burn = '<path d="M105 330L62 316v110l43 8zM105 470l-43 8v110l43-14zM62 340l-46 31 46 31M62 502l-46 31 46 31"/>',
	dish = '<path d="M770 338l-14-26M756 312a20 20 0 0 1 22-14zM822 338l14-26M836 312a20 20 0 0 0-22-14zM770 562l-14 26M756 588a20 20 0 0 0 22 14zM822 562l14 26M836 588a20 20 0 0 1-22 14z"/>',
	ghost = '<path d="M860 329h34v12h-34zM860 559h34v12h-34zM877 329v-14M877 571v14"/>'}
const REFIT := [["", "torp", "guns", "snipe"], ["", "armor", "pd", "ring"], ["", "burn", "fins", "aux"], ["", "dish", "ghost", ""]]          # slot, choice -> what is drawn on the ship
## key: where on the 1600 x 900 sheet, icon, name, what it gives, what it takes
const NODE := {
	W = [1366, 450, "gun", "중심축 주포", "뱃머리에서 한 발", "쏘고 나면 6초 정전"], Wa = [1366, 262, "cool", "포신 냉각", "주포 충전 시간 -5%", ""], Wb = [1444, 262, "dark", "비상 회로", "주포 정전 중에도 포탑 2문이 쏜다", "주포 위력 -2%"],
	Wc = [1366, 184, "long", "저격 주포", "탄속 30 km/s, 한 발이 세 배 무겁다", "충전 5초 · 정전 12초"], Wd = [1444, 184, "pierce", "「마지막 못」", "주포탄이 표적을 뚫고 뒤쪽 배까지 간다 · 위력 +6%", ""],
	T = [1366, 640, "torp", "어뢰", "4발 · 발당 12,000", "주포 철거 · 맞으면 유폭"], Ta = [1444, 640, "seek", "늦은 점화", "어뢰가 레이저 앞에서 불을 끄고 숨는다", "재장전 +5%"], Tb = [1444, 718, "fan", "미끼 탄두", "어뢰마다 가짜가 한 발씩 붙는다", "위력 -5%"], Tc = [1366, 718, "load", "장전 레일", "어뢰 재장전 시간 -5%", ""],
	G = [1135, 450, "tur", "포탑 6문", "좌우 4문 · 위아래 2문", ""], Ga = [1135, 262, "barrel", "포신 교체", "포탑 한 발에 드는 전력 -4%", ""], Gb = [1135, 184, "two", "포격", "포탑 8문이 쉬지 않고 쏜다", "주포 철거"], Gc = [1213, 262, "burst", "근접신관", "포탑이 날아오는 미사일과 어뢰를 쏜다", "그동안 적함은 못 쏜다"], Gd = [1213, 184, "cross", "고속 장약", "포탄 속도 +15%", "한 발 전력 +4%"],
	E = [795, 450, "eye", "정밀 조준기", "적이 기동해도 조준이 덜 흔들린다", "한 척만 락온"], Ea = [795, 262, "dish", "배열 안테나", "조준 속도 +4% · 탐지 거리 +5%", ""], Eb = [717, 262, "multi", "다중 락온", "4척 동시 락온", "레이더 전력 1.4배"], Ec = [717, 184, "split", "표적 분담", "다중 락온: 나머지 표적도 똑같이 빨리 조준한다", "레이더 전력 +20%"], Ed = [795, 184, "brain", "예측핵", "적 기동을 미리 읽는다 · 요격 거리 1.6배", "켜면 전력 12%"], Ee = [873, 262, "ghost", "허상", "가짜 한 척 18초 · 적의 조준 절반", "축전기 30% · 재충전 180초"], Ef = [873, 184, "hotg", "뜨거운 허상", "허상이 내 열까지 흉내 낸다. 오래 봐도 모른다", "재충전 +30초"],
	D = [651, 450, "hull", "경량 선체", "가볍고 빠르다", ""], Da = [651, 640, "ribs", "격벽 보강", "선체와 장치 +5%", ""], Db = [573, 640, "armor", "중장갑", "옆면 장갑 한 겹 추가", "무게 +32%"], Dc = [573, 718, "slope", "경사판", "비스듬히 맞은 포탄이 튕겨 나간다", "무게 +4%"], Dd = [729, 640, "laser", "요격 레이저", "8문에서 16문 · 13 km", "포탄은 못 막는다"], De = [729, 718, "first", "어뢰 우선", "레이저가 어뢰부터, 1.35배 세게 태운다", "어뢰가 있으면 미사일은 나중에"], Df = [651, 718, "ring", "왜곡장", "주포탄이 휘어 나간다", "켜지면 전력 35% · 내 포도 막힌다"], Dg = [651, 796, "flip", "「되돌이」", "왜곡장에 든 주포탄이 쏜 배로 돌아간다", "한 번 쓰면 왜곡장 90초 정지"],
	P = [950, 450, "tank", "추진제 탱크", "4기", ""], Pa = [950, 640, "puff", "비상 분사", "주포탄이 닿기 전에 저절로 옆으로 비켜선다", "150초에 한 번"], Pb = [1028, 640, "react", "물 방벽", "추진제 탱크가 탄을 세 배 받아 낸다", ""],
	R = [440, 450, "core", "표준 기관", "5 GW", ""], Ra = [440, 262, "paint", "방열판 도장", "방열 +5%", ""], Rb = [362, 262, "fin", "대형 방열판", "방열 1.8배 · 열 한도 1.7배", "넓어서 잘 맞는다"], Rc = [362, 184, "vent", "열 분출", "과열 직전에 열 절반을 한 번에 뿜는다", "5초 동안 어디서나 보인다 · 90초에 한 번"], Rd = [440, 184, "react", "보조 원자로", "전력 1.5배", "부서지면 3초 뒤 폭발"], Re = [518, 184, "drop", "원자로 투척", "떼어 낸 보조 원자로가 표적으로 날아간다", ""], Rf = [518, 262, "wire", "굵은 전력선", "전력 +3%", ""],
	M = [196, 450, "bell", "주 엔진 4기", "역추진 겸용", ""], Ma = [196, 262, "tilt", "짐벌", "선회력 +5%", ""], Mb = [196, 640, "flame", "고출력 엔진", "추력 1.4배 · 선회력 1.5배", "엔진 열 3배"], Mc = [274, 640, "pump", "연료 펌프", "추력 +3% · 엔진 열 -4%", ""], Md = [274, 718, "turn", "뒤돌아 쏘기", "엔진을 끄면 선회력 1.25배", ""], Me = [196, 718, "tail", "꼬리 불꽃", "뒤에서 오는 미사일과 어뢰를 분사로 태운다", "엔진 열 +8%"], Mf = [118, 640, "rev", "역추진 덮개", "브레이크 1.5배", "브레이크 열도 1.5배"]}
## every other hull: a root over the part it is about (what kind of module), its branch up or down beside it (columns, rows)
const ROOT := {W = ["spinal", "gun", "주포", "뱃머리에서 한 발", "쏘고 나면 정전"], T = ["magazine", "torp", "어뢰", "4발", "맞으면 유폭"], S = ["launcher", "torp", "미사일", "락온한 적들에게 나눠 쏜다", ""], G = ["turret", "tur", "포탑", "알아서 쏜다", ""], E = ["sensor", "eye", "레이더", "찾고 조준한다", ""], D = ["core", "hull", "선체", "", ""], P = ["tank", "tank", "추진제 탱크", "", ""], R = ["reactor", "core", "원자로", "전력과 냉각", ""], M = ["engine", "bell", "주 엔진", "역추진 겸용", ""], H = ["", "box", "화물칸", "시장에서 산 물건을 싣는다", ""], B = ["", "ram", "충각", "V: 표적을 들이받는다", "부딪힐 때마다 앞이 깎인다"]}
const TWIG := {Wa = [0, 1], Wb = [0, 2], Wd = [1, 2], Ta = [0, 1], Tc = [1, 1], Tb = [1, 2], Sa = [0, 1], Sb = [1, 1], Sc = [0, 2], Ga = [0, 1], Gc = [0, 2], Gd = [1, 1], Ea = [0, 1], Eg = [-1, 1], Ec = [0, 2], Eh = [0, 2], Ef = [1, 1], Da = [0, 1], Dc = [-1, 1], De = [0, 2], Dh = [1, 1], Pa = [0, 1], Pb = [1, 1], Ra = [0, 1], Rc = [0, 2], Rf = [1, 1], Ma = [0, 1], Mc = [1, 1], Mf = [-1, 1], Md = [0, 2], Me = [1, 2], Ha = [0, 1], Hb = [0, 2], Hc = [1, 1], Hd = [1, 2], Gj = [-1, 1], Ej = [1, 2], Dj = [1, 2], Hj = [1, 1], Mk = [-1, 2], Ek = [1, 2], Dk = [1, 2], Hk = [1, 1], Wk = [1, 1], En = [1, 2], Ep = [1, 2], Dn = [1, 2], Hn = [1, 1], Er = [1, 2], Wn = [1, 1], Ba = [0, 1], Bb = [0, 2], Bc = [1, 1]}
const MORE := {Sa = ["load", "빠른 장전", "미사일 재장전 시간 -5%", ""], Sb = ["box", "탄약고 확장", "미사일 +25%", ""], Sc = ["burst", "무거운 탄두", "미사일 위력 +10%", "재장전 +4%"], Eg = ["fold", "완충 코일", "공간 접기 반동 -20%", ""], Eh = ["dish", "관측 장비", "탐사 보수 +50%p", ""], Dh = ["laser", "요격 레이저", "레이저 출력 +7%", ""], Ha = ["box", "화물칸 확장", "화물 +15%", ""], Hb = ["hook", "큰 갈고리", "난파선 수입 +60%p", ""],
	Gj = ["burst", "큰 충전통", "포탄 한 발이 비우는 전력 +12%", ""], Ej = ["dish", "먼 방해파", "감싸는 거리 1.5배", ""], Dj = ["armor", "세 번째 상자", "미사일과 어뢰 피해 -8%", ""], Hj = ["box", "우편 면허", "배송비 +8%", ""],
	Mk = ["fold", "예열 회로", "도약과 항행 준비 시간 -12%", ""], Ek = ["dish", "넓은 그물", "도주를 막는 거리 +15%", ""], Dk = ["hook", "긴 기중기", "아군을 고치는 거리 +20%", ""], Hk = ["box", "선단 계약", "화물 +8%", ""],
	Wk = ["pierce", "이중 탄두", "큰 배에 주는 주포 피해 +12%", ""], En = ["dish", "지휘 통신", "아군 포탑을 돕는 거리 +30%", ""], Ep = ["cool", "겹차양", "블랙홀에 더 가까이. 조사 수입 +15%", ""], Dn = ["hook", "여분 배선", "장치가 되살아나는 상태 +25%", ""],
	Hn = ["box", "단골 명함", "배송비 +10%", ""], Er = ["dark", "붉은 등", "해적이 더 일찍 항복한다", ""], Wn = ["long", "이중 가속", "빠를 때 주포에 붙는 위력 +15%", ""],
	Hc = ["cool", "배기 차폐", "적에게 잡히는 신호 -12%", ""], Hd = ["plate", "가짜 번호판", "매복과 추격을 만날 확률 -40%", ""], Ba = ["ribs", "겹친 앞판", "들이받는 위력 +8% · 내 피해 -15%", ""], Bb = ["puff", "측면 분사기", "달려들 때 표적을 40% 더 잘 따라간다", ""], Bc = ["load", "빠른 재점화", "돌진 재충전 시간 -30%", ""],
	Ec = ["split", "표적 분담", "락온한 표적을 모두 똑같이 빨리 조준한다", "레이더 전력 +20%"], Mc = ["pump", "연료 펌프", "추력 +3% · 엔진 열 -4%", ""]}
## px on the drawing for a metre, and the metre in its middle (as the pictures were made)
const DRAWN := [[5, 0], [.17784, -6.5], [7.836, -.9], [2.0376, .3], [.95194, -7.9], [12.572, 2.3], [8.2785, 3.3], [4.7763, -13.2], [7.1285, -.5], [5.3102, 9.8], [7.5098, 1.3], [11.0465, -.5], [7.0527, -.3], [8.1498, -.9], [5.4945, -8.7], [15.2943, 5.8], [4.9213, 5.8], [4.7397, -8.], [6.1296, -.1], [4.5332, 3.8], [2.2678, 7.8], [2.7922, .8], [1.5792, 4.8], [2.16779, -1.7], [1.44472, -7.2], [.84502, -3.2], [.97579, 17.8], [23.61226, -.8], [1.49545, 22.1], [.93116, 10.8]]
const WHERE := {Wd = "위험도 4 이상 난파선을 끝까지 뒤질 것", Dg = "위험도 4 이상 해적 소굴을 소탕할 것"}
const NO := {poor = "잔액 부족", far = "이어진 칸부터", loose = "정박하고 오세요", nowhere = "정박하고 오세요"}
const GN := Color(.56, .86, .60); const S := Vector2(1600, 900); const Z := 42.
var main: Node3D; var hud: HudBase; var data := {}; var node := NODE; var kind := -1; var tab := 0; var port := PortUI.new(); var tabs: Array = []; var tex := {}; var ship: Texture2D; var at := ""; var hover := false; var peek := {}; var pan := Vector2.ZERO; var k := 1.; var o := Vector2.ZERO; var hold := Vector2.INF; var moved := 0.; var but := Rect2(); var out := Rect2(); var part_a := {}; var line := ""; var line_t := 0.; var wide := 900.

func setup(m: Node3D, h: HudBase) -> void:
	main = m; hud = h; visible = false; mouse_filter = MOUSE_FILTER_STOP; set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	port.setup(self); add_child(port); for i in 3: var b := Button.new(); b.text = ["업그레이드", "함선", "시장"][i]; b.toggle_mode = true; b.focus_mode = FOCUS_NONE; add_child(b); tabs.append(b); b.pressed.connect(turn.bind(i))
	main.net.shipyard.connect(func(d): data = d; peek = {}; _lay(); if visible: _ask()); main.net.peek.connect(func(d): if d.k == at: peek = d.s)
func ours() -> bool: return data.size() > 0
func turn(i: int) -> void:
	tab = i; at = ""; line = ""; peek = {}; port.show_(i); main.sfx.play("click", -6); for j in 3: tabs[j].set_pressed_no_signal(j == i)
func _lay() -> void:                                ## where the nodes of this hull stand
	var q := int(data.k); if not data.N.has(at): at = ""
	if q == kind: return
	kind = q; ship = PortUI.pic(q); node = NODE; if q == 0: return
	node = {}; var mods: Array = JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % Fleet.TITLE[q])).mods; var L := []
	for key in ROOT:
		if not data.N.has(key): continue
		var X: Array = mods.filter(func(m): return m.type == ROOT[key][0]).map(func(m): return m.c[0]); var x := 0.; for z in X: x += z / X.size()
		if key == "B": x = Fleet.LONG[q] * .42
		L.append([clampf(800. + (x - DRAWN[q][1]) * DRAWN[q][0], 130., 1420.), key])
	L.sort_custom(func(a, b): return a[0] < b[0]); var gap := minf(150., 1290. / maxi(1, L.size() - 1))
	for i in range(1, L.size()): L[i][0] = maxf(L[i][0], L[i - 1][0] + gap)
	L[-1][0] = minf(L[-1][0], 1420.); for i in range(L.size() - 2, -1, -1): L[i][0] = minf(L[i][0], L[i + 1][0] - gap)
	for i in L.size():
		var r: String = L[i][1]; node[r] = [L[i][0], 450., ROOT[r][1], ROOT[r][2], ROOT[r][3], ROOT[r][4]]
		for key: String in TWIG: if key.left(1) == r and data.N.has(key): var d: Array = MORE.get(key, NODE[key].slice(2) if NODE.has(key) else []); node[key] = [L[i][0] + 78. * TWIG[key][0], (262. - 78. * (TWIG[key][1] - 1)) if i % 2 == 0 else 640. + 78. * (TWIG[key][1] - 1), d[0], d[1], d[2], d[3]]
func open(page := 0) -> void:
	if tex.is_empty(): _paint()
	visible = true; turn(page); pan = Vector2.ZERO; main.net.send("yard"); main.sfx.play("click"); hud.lift(); move_to_front(); main.mouse()
func close() -> void: if visible: visible = false; hud.lift(); main.mouse(); main.sfx.play("click", -4, .8)
func say(t: String) -> void: line = t; line_t = Net.now()
func _svg(body: String, box: Vector2, z: float, w: float, fill := "none") -> Texture2D:
	var im := Image.new(); im.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d"><g fill="%s" stroke="#fff" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round">%s</g></svg>' % [box.x, box.y, box.x, box.y, fill, w, body], z); im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func _paint() -> void:                              ## the line drawings, once
	for i in ICON: tex[i] = _svg('<path d="%s"/>' % ICON[i], Vector2(24, 24), 4., 1.9)
	for p in PART: tex["p_" + p] = _svg(PART[p], S, 1.25, 1.5); part_a[p] = 0.

# ------------------------------------------------------------------ what the server says of a node: [level, levels, off, cost, next to ours, slot, choice, 1 relic + 2 can be switched off]
func n(key: String) -> Array: return data.N[key].map(func(x): return int(x))
func fitted(key: String) -> bool: var q := n(key); return q[0] > 0 and (int(data.o[q[5]]) == q[6] if q[5] >= 0 else not q[2])
func _ask() -> void:
	peek = {}; if at: var q := n(at); if not (q[0] >= q[1] and q[5] < 0 and not q[7] & 2) and not (q[5] >= 0 and fitted(at)): main.net.send("peek " + at)
func act(key: String, button := false) -> void:     ## a click on the node buys or fits; only its button switches it off
	var q := n(key)
	if q[5] >= 0 and q[0]:
		if not fitted(key): main.net.send("fit " + key); main.sfx.play("lock", -2, .8)
	elif q[3] >= 0:
		if not q[4] and not q[0]: say(NO.far); main.sfx.play("unlock", -6)
		elif q[3] > data.cr: say(NO.poor); main.sfx.play("unlock", -6)
		else: main.net.send("buy " + key); main.sfx.play("lock", 0, 1.1)
	elif button and q[7] & 2 and q[0]: main.net.send("idle %s %d" % [key, 1 - q[2]]); main.sfx.play("click", 0, .8 if q[2] == 0 else 1.1)
func pick(p: Vector2) -> String:
	var q := (p - o) / k; var r := Z * .5 + (8. if Gfx.touch else 3.)
	for key in node: if absf(q.x - node[key][0]) < r and absf(q.y - node[key][1]) < r: return key
	return ""
func _gui_input(e: InputEvent) -> void:
	if data.is_empty(): return
	if tab: if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed and out.has_point(e.position): close()
	if tab: return
	if e is InputEventMouseMotion:
		if hold.is_finite(): moved += e.relative.length(); pan += e.relative; return
		if Gfx.touch: return
		var key := pick(e.position); if key and key != at: at = key; hover = true; _ask()
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed: hold = e.position; moved = 0.; return
		hold = Vector2.INF; if moved > 12.: return
		if out.has_point(e.position): close(); return
		if but.size.x > 0 and but.has_point(e.position): act(at, true); return
		var key := pick(e.position)
		if key == "": at = ""; peek = {}
		elif key == at: act(key)
		else: at = key; _ask(); main.sfx.play("click", -8)

func _process(dt: float) -> void:
	if not visible: return
	var N: Dictionary = main.st.get("nav", {}) if main.st.size() else {}; if N.is_empty() or not main.st.me.alive or not hud.docking.moored(): close(); return
	var fit := minf(size.x / S.x, size.y / S.y); k = maxf(fit, .8) if Gfx.touch else fit; var free := (S * k - size).max(Vector2.ZERO) / 2.; pan = pan.clamp(-free, free) if not hold.is_finite() or free != Vector2.ZERO else Vector2.ZERO; pan = pan.clamp(-free, free); o = (size - S * k) / 2. + pan
	for g in 4: for i in 4 if kind == 0 else 0: var p: String = REFIT[g][i]; if p and data.size(): var on: bool = int(data.o[g]) == i; var see: bool = at != "" and n(at)[5] == g and n(at)[6] == i; part_a[p] = lerpf(part_a[p], 1. if on else .45 if see else 0., 1. - exp(-dt * 8.))
	var m := clampf(size.x / 1600., .62, 1.6); var x := 0.; for b in tabs: b.add_theme_font_size_override("font_size", int(17 * m)); b.reset_size(); x += b.size.x + 6.
	x = (size.x - x) / 2.; for b in tabs: b.position = Vector2(x, 40 * m - b.size.y / 2.); x += b.size.x + 6.
	port.position = Vector2(40 * m, 84 * m); port.size = size - Vector2(80 * m, 104 * m); queue_redraw()

func T(p: Vector2, t: String, c: Color, sz: int, w := 400, al := 0) -> float:
	var f := HudBase.letters(w); var l := f.get_string_size(t, 0, -1, sz).x; draw_string(f, p - Vector2(l * al * .5, 0), t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c); return l
func _draw() -> void:
	UiKit.wall(self, Rect2(Vector2.ZERO, size), .55); if data.is_empty(): return
	if tab == 0: _tree()
	_head()
func _tree() -> void:
	var CY := HudBase.CY; var OR := HudBase.OR
	draw_set_transform(o, 0, Vector2(k, k)); UiKit.plate(self, Rect2(16, 84, 1568, 742), "panel")
	for x in range(118, 1560, 78): draw_line(Vector2(x, 110), Vector2(x, 800), Color(CY, .05), 1.)
	for y in range(145, 790, 78): draw_line(Vector2(44, y), Vector2(1556, y), Color(CY, .05), 1.)
	draw_texture_rect(ship, Rect2(50, 112, 1500, 675), false, Color(1, 1, 1, .72))
	for p in part_a: if kind == 0 and part_a[p] > .02: draw_texture_rect(tex["p_" + p], Rect2(Vector2.ZERO, S), false, Color(OR, part_a[p]))
	for l in data.L:
		var a: Array = node[l[0]]; var b: Array = node[l[1]]; var x := int(n(l[0])[0] > 0) + int(n(l[1])[0] > 0); var c: Color = OR if x == 2 else Color(.34, .48, .55) if x == 1 else Color(0, 0, 0, 0)
		var u := Vector2(a[0], a[1]); var v := Vector2(b[0], b[1]); var w := Vector2(u.x, v.y) if kind == 0 or l[0].length() > 1 else Vector2(v.x, u.y); UiKit.cable(self, PackedVector2Array([u, w, v]) if u != w and w != v else PackedVector2Array([u, v]), c)
	for key in node:
		var d: Array = node[key]; var q := n(key); var r := Rect2(d[0] - Z / 2, d[1] - Z / 2, Z, Z); var st := "_relic" if q[7] & 1 else "_off"; var i := Color(.40, .47, .52)
		if q[0] and fitted(key) and q[0] == q[1]: st = "_on"; i = Color(1, .95, .86)
		elif q[0]: st = "_relic" if q[7] & 1 else ""; i = OR
		elif q[4] and q[3] >= 0 and q[3] <= data.cr: st = "_can"; i = Color(.75, 1, .78)
		elif q[4]: st = "_relic" if q[7] & 1 else ""; i = CY
		UiKit.node(self, r.get_center(), 54., st); draw_texture_rect(tex[d[2]], Rect2(d[0] - 12.5, d[1] - 12.5, 25, 25), false, i)
		if q[1] > 1: for z in q[1]: var led := Rect2(d[0] - q[1] * 4.5 + z * 9, r.end.y + 7, 7, 4); draw_rect(led.grow(1.), Color(0, 0, 0, .8)); draw_rect(led, OR if z < q[0] else Color(.16, .20, .23))
		if key == at: for z in 4: var a := Vector2(1, 1).rotated(z * PI / 2).round(); var c := r.get_center() + a * 33.; draw_polyline(PackedVector2Array([c - Vector2(a.x * 12, 0), c, c - Vector2(0, a.y * 12)]), Color.WHITE, 2.5, true)
	draw_set_transform(Vector2.ZERO)
func _head() -> void:
	var DM := HudBase.DIM; var TX := HudBase.TX
	var m := clampf(size.x / 1600., .62, 1.6); var e := 40. * m
	UiKit.at(self, Rect2(0, 0, size.x, 80 * m), "head", m, Color(.72, .74, .78)); if tab == 0: UiKit.at(self, Rect2(e - 22 * m, size.y - 82 * m, minf(size.x - 2 * e + 44 * m, wide + 44 * m), 72 * m), "pane", m)
	var a := T(Vector2(e, 50 * m), Fleet.NAME[kind], TX, int(26 * m), 700); T(Vector2(e + a + 16 * m, 50 * m), "%s · %s" % [Fleet.YARD[kind], Fleet.size(kind)], DM.lightened(.15), int(15 * m))
	var cl := int(17 * m); out = Rect2(size.x - e - 88 * m, 20 * m, 88 * m, 40 * m); UiKit.at(self, out, "key", m); T(out.get_center() + Vector2(0, cl * .36), "닫기", TX, cl, 500, 1)
	var cx := out.position.x - 24 * m; T(Vector2(cx, 50 * m), "cr", DM.lightened(.15), int(15 * m), 400, 2); T(Vector2(cx - 26 * m, 50 * m), NavUI.comma(data.cr), TX, int(27 * m), 600, 2)
	if tab == 0: _stats(e, m); _card(m)
	if line and Net.now() - line_t < 2.: T(Vector2(size.x - e, size.y - 34 * m), line, HudBase.RD.lightened(.2), int(17 * m), 600, 2)

func _stats(e: float, m: float) -> void:
	var s: Dictionary = data.s; var x := e; var gun: int = 1 if data.N.has("T") and (kind or int(data.o[0]) == 1) else 0
	var L := [["어뢰 재장전" if gun == 1 else "주포 충전", "cyc", "%.2f초" if gun != 1 else "%.1f초", true], ["포탑 화력", "guns", "%d", false], ["가속", "g", "%.2f g", false], ["선회 90°", "turn", "%.1f초", true], ["제동", "brake", "%.2f g", false], ["전력", "pw", "%d%%", false], ["냉각", "ht", "%d%%", false], ["락온", "locks", "%d척", false], ["무게", "mass", "%d천 t", true]]
	if not data.N.has("W"): L.pop_front(); if data.N.has("T"): L.push_front(["어뢰 재장전", "cyc", "%.1f초", true])
	if data.N.has("H"): L[-1] = ["화물", "hold", "%d t", false]
	wide = 0.
	for l in L:
		var v := _of(s, l[1]); var w := _of(peek, l[1]) if peek.size() else v; T(Vector2(x, size.y - 56 * m), l[0], HudBase.DIM.lightened(.15), int(13 * m))
		var f := func(z: float) -> String: return "없음" if l[1] == "cyc" and z <= 0 else l[2] % z
		var t: String = f.call(v); var u: String = f.call(w); var a := T(Vector2(x, size.y - 32 * m), t, HudBase.TX, int(19 * m), 500); if u != t: a += 7 * m + T(Vector2(x + a + 7 * m, size.y - 32 * m), u, HudBase.TX if l[1] == "cyc" and (v <= 0 or w <= 0) else GN if (w < v) == l[3] else HudBase.RD.lightened(.12), int(15 * m), 600)
		x += maxf(a, HudBase.letters(400).get_string_size(l[0], 0, -1, int(13 * m)).x) + 30 * m; wide = x - e - 30 * m
func _of(s: Dictionary, key: String) -> float: return 100. * s.power / s.need if key == "pw" else 100. * s.cool / s.heat if key == "ht" else float(s[key])

func _card(m: float) -> void:
	but = Rect2(); if at == "" or data.is_empty(): return
	var d: Array = node[at]; var q := n(at); var w := 286. * m; var p := 16. * m; var b := HudBase.letters(400); var z := int(15 * m); var y := 34. * m; var H := func(t: String) -> float: return b.get_multiline_string_size(t, 0, w - 2 * p, z).y + 5 * m if t else 0.
	var txt := ""; var bg := "key_dead"; var c := HudBase.DIM.lightened(.3); var on := false; var right := ""
	if q[5] >= 0 and q[0]:
		on = not fitted(at); txt = "장착" if on else "장착 중"
		if on: bg = "key_go"; c = Color.WHITE
	elif q[3] >= 0:
		right = NavUI.comma(q[3]); on = (q[4] or q[0]) and q[3] <= data.cr; txt = "구입" if on else "연결 안 됨" if not q[4] and not q[0] else "%s 부족" % NavUI.comma(q[3] - data.cr); if on: bg = "key_go"; c = Color.WHITE
	elif q[7] & 1 and not q[0]: txt = WHERE[at]
	elif q[7] & 2: on = true; txt = "켜기" if q[2] else "끄기"; c = HudBase.TX; bg = "key"
	var bh := 42. * m if txt else 0.; var h: float = 48. * m + H.call(d[4]) + H.call(d[5]) + (bh + 14 * m if txt else 0.) + 2 * m
	var u: Vector2 = o + Vector2(d[0], d[1]) * k; var x: float = u.x + 50 * k; if x + w > size.x - 22 * m: x = u.x - 50 * k - w
	var r := Rect2(clampf(x, 22 * m, size.x - w - 22 * m), clampf(u.y - 21 * k, 66 * m, maxf(66 * m, size.y - 78 * m - h)), w, h); UiKit.at(self, r.grow(12 * m), "box", m)
	var a := T(r.position + Vector2(p, y - 5 * m), d[3], HudBase.TX, int(18 * m), 700); if q[1] > 1: T(r.position + Vector2(p + a + 8 * m, y - 5 * m), "%d / %d" % [q[0], q[1]], HudBase.DIM.lightened(.2), int(13 * m))
	y += 9 * m
	for t in [[d[4], HudBase.TX], [d[5], Color(1, .62, .56)]]: if t[0]: draw_multiline_string(b, r.position + Vector2(p, y + z * .95), t[0], HORIZONTAL_ALIGNMENT_LEFT, w - 2 * p, z, -1, t[1]); y += H.call(t[0])
	if txt:
		var g := Rect2(r.position + Vector2(p, h - bh - 14 * m), Vector2(w - 2 * p, bh)); UiKit.at(self, g, bg, m); var sz := z; while sz > 9 and HudBase.letters(600).get_string_size(txt, 0, -1, sz).x > g.size.x - 20 * m - (60 * m if right else 0.): sz -= 1
		T(g.position + Vector2(12 * m, bh / 2 + sz * .36), txt, c, sz, 600); if right: T(Vector2(g.end.x - 12 * m, g.get_center().y + z * .36), right, c, z, 600, 2)
		if on: but = g
