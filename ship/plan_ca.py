"""The inside of the 300 m cruiser: three decks above the spinal gun. Aft block, the way between the tanks, forward block; the bridge at the head of the aft block, the reactor behind the neck.   python plan_ca.py [OUT.png]"""
from plan_kit import *
P = Plan('_ca', ['', '3층 생활', '2층 지휘 · 감시', '1층 기관 · 무장', ''], 3, -120., -31., 33, 1.15,
    segs={1: [('h', 5, 9, 31), ('h', 2, 9, 18), ('v', 9, 2, 5), ('v', 18, 2, 5)], 2: [('h', 5, 9, 17), ('h', 5, 27, 31)], 3: [('h', 5, 6, 31)]},
    places=[(1, 'd', 5, -66.5, -3.5, ['crew1', 'mess', 'galley']), (1, 'u', 5, -61.2, -10.8, ['stairs_aft', 'crew2', 'wc_women', 'stairs_mid']), (1, 'd', 2, -61.2, -55.6, ['armory']), (1, 'd', 2, -37.6, -10.8, ['wc_men', 5.4]), (1, 'u', 5, 37.5, 71.5, ['stairs_fwd', 'lounge']), (1, 'd', 5, 37.5, 71.5, ['pods', 'servers']),
            (2, 'u', 5, -67.5, -14.5, ['stairs_aft', 'captain', 'ready', 'stairs_mid']), (2, 'd', 5, -67.5, -14.5, ['medbay', 'comms', 'wc5']), (2, 'u', 5, 37.5, 71.5, ['stairs_fwd', 'sensors']), (2, 'd', 5, 37.5, 71.5, ['lasers']),
            (3, 'u', 5, -67.5, -3.5, ['stairs_aft', 'pumps', 'switchgear', 'stairs_mid', 'brig']), (3, 'd', 5, -67.5, -3.5, ['engine_ctl', 'capacitors', 'workshop']), (3, 'u', 5, 37.5, 71.5, ['stairs_fwd', 'missiles']), (3, 'd', 5, 37.5, 71.5, ['magazine'])],
    ends=[(2, 'r', (17, 5), 'bridge_ca'), (3, 'l', (6, 5), 'reactor_ca')], stairs=dict(stairs_aft=(-58.3, 5, 'u'), stairs_mid=(-19.6, 5, 'u'), stairs_fwd=(42., 5, 'u')),
    kor=dict(bridge_ca='함교', reactor_ca='원자로실'), bridge='bridge_ca', reactor='reactor_ca', ship='spine.ship', shift=17., floor2=7.6)
if __name__ == '__main__': P.main()
