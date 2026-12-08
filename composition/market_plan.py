"""Strict local scene plan; no provider and no automatic integration."""
from shots import look

CUES=[
 ('parade_wagon_hook','market','market','king_market_hook',('nera','shopper')),
 ('empty_stalls','parade','market','king_market_empty',()),
 ('open_water','away','park','king_market_bank',('grower','second_grower')),
 ('evening_gate','away','market','king_market_gate',('grower',)),
 ('only_square','parade','market','king_market_parade',('nera',)),
 ('remove_crest','undressing','market','king_market_crest',('nera',)),
 ('make_space','bare','market','king_market_offer',('nera','grower','second_grower')),
 ('turn_float','loading','market','king_market_fill',('grower','second_grower')),
 ('farmer_trade','market','market','king_market_sale',('grower','shopper')),
 ('nera_buys','single_sale','market','king_market_last',('nera','grower')),
]
def plan(story):
    if story.get('kingdom_animation')!='market_charter_v1':
        raise ValueError('Unknown Kingdom animation')
    cast={key:look(value,i+71) for i,(key,value) in enumerate(story['story_cast'].items())}
    shots=[]
    for i,(sc,(cue,state,setting,effect,cast_keys)) in enumerate(zip(story['scenes'],CUES,strict=True)):
        if sc['cue']!=cue or sc['wagon']!=state or tuple(sc['cast'])!=cast_keys or not sc['image_prompt'].startswith(setting+' '):
            raise ValueError(f'Unknown Market scene {i+1}')
        shots.append(dict(id=i,setting=setting,effect=effect,time='night' if i==3 else 'day',
                          prop='none',camera='medium',pose='idle',emotion='neutral',chars=[cast[key] for key in cast_keys]))
    return dict(width=540,height=960,samples=32,shots=shots)
