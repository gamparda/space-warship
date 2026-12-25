"""The inside of a harbour station: a ring of passages on three decks. One comes in at the lock on the lowest, beside the dock and the stores; missions, food and the control room are in the middle, beds on top.   python plan_st.py [OUT.png]
The station has no hull of cells, so the check against one (that of the carrier) only says that it is not absurdly large."""
from plan_kit import *
P = Plan('_st', ['', '3층 숙소 · 연구', '2층 광장 · 관제', '1층 부두 · 정비', ''], 3, -60., -45., 20, 1.3,
    segs={1: [('h', 4, 2, 12), ('v', 12, 4, 10), ('h', 10, 6, 16)], 2: [('h', 4, 2, 17), ('h', 10, 2, 17), ('v', 2, 4, 10), ('v', 17, 4, 10)], 3: [('h', 4, 2, 17), ('h', 10, 2, 17), ('v', 2, 4, 10), ('v', 17, 4, 10)]},
    places=[(1, 'u', 4, -48., 17., ['crew1', 'stairs_aft', 'officers', 'memorial']), (1, 'd', 4, -48., 12.5, ['archive', 'wc_women', 'wc_men']), (1, 'd', 10, -27., 45., ['gym', 'crew2', 'stairs_fwd', 'laundry']), (1, 'u', 10, -27., 12.5, ['lab']), (1, 'u', 10, 17.5, 45., ['astronomy']),
            (2, 'u', 4, -48., 48., ['medbay', 'stairs_aft', 'mess', 'galley', 'lounge']), (2, 'd', 4, -42.5, 42.5, ['radar', 'navcomp', 'briefing']), (2, 'u', 10, -42.5, 42.5, ['captain', 'servers', 'comms', 'wc2']), (2, 'd', 10, -48., 48., ['dome', 'greenhouse', 'stairs_fwd', 'sensors']),
            (3, 'u', 4, -48., 48., ['airlock', 'stairs_aft', 'cargo', 'stores', 'workshop']), (3, 'd', 4, -42.5, 42.5, ['pumps', 'coolant', 'switchgear', 'capacitors']), (3, 'u', 10, -42.5, 42.5, ['oxygen', 'waste', 'decon']), (3, 'd', 10, -48., 48., ['hangar', 'pods', 'stairs_fwd', 'brig'])],
    ends=[(2, 'r', (17, 7), 'bridge_sn'), (3, 'l', (2, 7), 'reactor_dd')], stairs=dict(stairs_aft=(-24., 4, 'u'), stairs_fwd=(24., 10, 'd')),
    kor=dict(bridge_sn='관제실', reactor_dd='발전실', briefing='임무 게시소', hangar='수리 부두', airlock='접안 통로', captain='정거장장실', radar='교통 관제실', dome='전망대', lounge='라운지', officers='여객 숙소', memorial='추모관', brig='보안실', cargo='화물 부두'),
    bridge='bridge_sn', reactor='reactor_dd', ship='carrier.ship', shift=0., floor2=1.)
if __name__ == '__main__': P.main()
