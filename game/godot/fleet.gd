class_name Fleet extends RefCounted
## Every hull there is, in the order the server counts them (HULLS in server/main.cpp): what it is called, who builds it, what it is for.
const NAME := ["순양함", "전함", "구축함", "저격함", "항공모함", "초계정", "예인선", "화물선", "호위함", "탐사선", "요격함", "밀수선", "포함", "충각함", "미사일함"]
const LONG := [300, 8000, 182, 700, 1500, 110, 150, 280, 200, 240, 160, 130, 200, 170, 260]
const YARD := ["지구 공창", "출처 불명", "지구 공창", "켄타우루스 조선", "지구 공창", "지구 공창", "타이탄 중공업", "타이탄 중공업", "지구 공창", "켄타우루스 조선", "켄타우루스 조선", "변방 개조소", "타이탄 중공업", "변방 개조소", "타이탄 중공업"]
const ROLE := ["주포 1 · 포탑 6 · 부품 교체 가능", "주포 1 · 포탑 16 · 워프", "어뢰 4 · 돌진", "주포 1 · 사거리 300 km", "함재기 24", "포탑 1 · 미사일 8", "포탑 1 · 갈고리와 기중기", "포탑 2 · 화물 160 t", "레이저 12 · 미사일 60 · 락온 3척", "포탑 1 · 레이더 1.8배", "주포 1 · 21 g · 돌진", "포탑 1 · 잘 안 들킴 · 화물 60 t", "포탑 4 · 두꺼운 뱃머리", "들이받기 · 포탑 1 · 돌진", "미사일 72 · 한 번에 18발"]
const TIP := ["고장 나도 돌아온다. 그래서 다들 탄다.", "주인은 아무도 모른다. 문은 열려 있었다.", "45 km까지 붙어서 어뢰를 쏟고 빠진다. 어뢰통에 맞으면 끝이다.", "쏘고 나면 14초 정전. 그 안에 붙은 적이 이긴다.", "포탑 4문이 전부다. 싸움은 함재기가 한다.", "처음 타는 배. 도망은 잘 친다.", "난파선에서 남들보다 2.5배를 떼어 온다.", "느리다. 화물이 장갑 노릇을 한다.", "미사일은 거의 못 뚫고 들어온다. 주포에는 약하다.", "공간을 접어도 덜 아프다. 탐사비는 2.5배.", "제일 빠르다. 맞으면 제일 먼저 부서진다.", "해적이 잘 못 알아본다. 짐칸 번호판은 세 번 갈았다.", "마주 보고 싸우면 이긴다. 뒤를 잡히면 끝이다.", "V를 누르면 알아서 받으러 간다. 느린 배일수록 잘 맞는다.", "네 번 쏘면 빈 배다. 멀리서 쏘고 빠진다."]
const TITLE := ["design", "titan", "destroyer", "sniper", "carrier", "patrol", "tug", "freighter", "frigate", "survey", "interceptor", "smuggler", "gunboat", "ram", "missile"]
const ORDER := [5, 6, 7, 9, 11, 8, 10, 13, 12, 2, 0, 14, 3, 4, 1]      ## as the shop lists them, cheap ones first
const PICK := [1, 0, 2, 3, 4, 5, 10, 8, 12, 13, 14, 11, 6, 7, 9]       ## as the start screen lists them
static func size(k: int) -> String: return "%d m" % LONG[k] if LONG[k] < 1000 else "%.1f km" % (LONG[k] / 1000.) if LONG[k] % 1000 else "%d km" % (LONG[k] / 1000)
static func title(k: int) -> String: return size(k) + " " + NAME[k]
