"""The inside of the 700 m sniper: three decks on the back of the great gun, long and wide. A gallery on the axis of every deck, a second passage to port on one deck and to starboard on another; the gun room where the breech lies open.   python plan_sn.py [OUT.png]"""
from plan_kit import *
P = Plan('_sn', ['', '3층 생활 · 연구', '2층 지휘 · 관측', '1층 주포 · 동력', ''], 3, -120., -45., 25, 1.3,
    segs={1: [('h', 7, 4, 20), ('h', 11, 5, 18), ('v', 5, 7, 11), ('v', 12, 7, 11), ('v', 18, 7, 11)], 2: [('h', 7, 4, 19), ('h', 3, 5, 18), ('v', 5, 3, 7), ('v', 18, 3, 7)], 3: [('h', 7, 2, 20)]},
    places=[(1, 'u', 7, -94.5, 4.5, ['stairs_aft', 'crew1', 'crew2', 'stairs_fwd', 'dome']), (1, 'd', 7, -84.6, -47.4, ['greenhouse', 'wc_women']), (1, 'd', 7, -42.6, -11.4, ['lab', 'wc_men']), (1, 'd', 11, -88., -8., ['mess', 'galley', 'gym', 'lounge']), (1, 'u', 11, -58.6, -47.2, ['armory']), 
            (2, 'u', 7, -84.6, -11.4, ['stairs_aft', 'navcomp', 'briefing', 'stairs_fwd']), (2, 'd', 7, -94.5, -4.5, ['radar', 'medbay', 'sensors']), (2, 'u', 3, -88., -8., ['captain', 'officers', 'astronomy']), (2, 'd', 3, -84.6, -11.4, ['comms', 'servers', 'wc2']),
            (3, 'u', 7, -106., 6., ['coolant', 'stairs_aft', 'capacitors', 'suits', 'stairs_fwd', 'gun_sn']), (3, 'd', 7, -106., 4.5, ['pumps', 'radiator', 'switchgear', 'workshop', 'stores', 'airlock'])],
    ends=[(2, 'r', (19, 7), 'bridge_sn'), (3, 'l', (2, 7), 'reactor_sn')], stairs=dict(stairs_aft=(-79., 7, 'u'), stairs_fwd=(-32., 7, 'u')),
    kor=dict(bridge_sn='함교', reactor_sn='원자로실', gun_sn='주포 정비실'), bridge='bridge_sn', reactor='reactor_sn', ship='sniper.ship', shift=-150., floor2=16.5)
if __name__ == '__main__': P.main()
