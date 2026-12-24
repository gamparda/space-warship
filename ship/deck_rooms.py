"""Which room of the plan is which script: deck index and letter of interior_plan.py -> room_NAME.py"""
ROOM = {0: dict(A='turret', B='radar', C='sensors', D='dome', E='shell_lift', F='memorial', G='astronomy', H='lasers', I='wc5'),
        1: dict(A='greenhouse', B='pantry', C='galley', D='mess', E='lounge', F='gym', G='laundry', H='crew1', I='crew2', J='captain', K='archive', L='officers', M='wc_women', N='wc_men'),
        2: dict(A='aux_reactor', B='switchgear', C='reactor_ctl', D='medbay', E='briefing', F='engine_ctl', G='pumps', H='servers', I='ready', J='comms', K='armory', L='radiator', M='capacitors', N='decon', O='surgery', P='wc', Q='navcomp'),
        3: dict(A='cargo', B='stores', C='workshop', D='nano', E='missiles', F='water', G='oxygen', H='magazine', I='brig', J='waste', K='lab', L='torpedoes', M='wc2'),
        4: dict(A='hangar', B='suits', C='airlock', D='warpfield', E='warpcoil', F='blackbox', G='coolant', H='flywheel', I='pods', J='decoys', K='wc1')}
