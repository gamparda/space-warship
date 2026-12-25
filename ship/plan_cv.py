"""The inside of the 1.5 km carrier: three decks amidships, between the six tunnels. The flight deck below with the hangar, its workshop, stores and magazine; command in the middle; the crew on top.   python plan_cv.py [OUT.png]"""
from plan_kit import *
P = Plan('_cv', ['', '3층 생활 · 연구', '2층 지휘 · 관제', '1층 격납 · 동력', ''], 3, -120., -45., 27, 1.3,
    segs={1: [('h', 7, 4, 21), ('h', 11, 5, 18), ('v', 5, 7, 11), ('v', 12, 7, 11), ('v', 18, 7, 11)], 2: [('h', 7, 4, 21), ('h', 3, 5, 20), ('v', 5, 3, 7), ('v', 20, 3, 7)], 3: [('h', 7, 2, 24)]},
    places=[(1, 'u', 7, -94.5, 12., ['stairs_aft', 'crew1', 'laundry', 'crew2', 'stairs_fwd', 'dome']), (1, 'd', 7, -84.6, -47.4, ['greenhouse', 'wc_women']), (1, 'd', 7, -42.6, -11.4, ['lab', 'wc_men']), (1, 'd', 11, -88., -8., ['mess', 'galley', 'gym', 'lounge']), (1, 'u', 11, -58.6, -47.2, ['armory']),
            (2, 'u', 7, -84.6, .6, ['stairs_aft', 'navcomp', 'ready', 'briefing', 'stairs_fwd']), (2, 'd', 7, -94.5, 6., ['radar', 'medbay', 'surgery', 'sensors']), (2, 'u', 3, -88., 4., ['captain', 'officers', 'astronomy']), (2, 'd', 3, -84.6, .6, ['comms', 'servers', 'wc2']),
            (3, 'u', 7, -106., 28., ['coolant', 'stairs_aft', 'engine_ctl', 'capacitors', 'switchgear', 'stairs_fwd', 'suits', 'cargo']), (3, 'd', 7, -106., 28., ['pumps', 'hangar', 'workshop', 'magazine', 'stores', 'airlock'])],
    ends=[(2, 'r', (21, 7), 'bridge_ca'), (3, 'l', (2, 7), 'reactor_sn')], stairs=dict(stairs_aft=(-79., 7, 'u'), stairs_fwd=(-20., 7, 'u')),
    kor=dict(bridge_ca='함교', reactor_sn='원자로실'), bridge='bridge_ca', reactor='reactor_sn', ship='carrier.ship', shift=0., floor2=1.)
if __name__ == '__main__': P.main()
