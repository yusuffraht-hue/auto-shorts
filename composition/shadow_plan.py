"""Exact World shot order. The authored floor-shadow effect is not a generic fallback."""
from shots import look
ORDER=(
 ('gate_hook',()),('one_replay',('mina',)),('father_shadow',('mina',)),
 ('brother_falls',('brother',)),('hold_back',('mina','brother')),
 ('choose_touch',('mina','brother')),('replay_run',('mina','brother')),
 ('replay_lift',()),('shadow_gone',('mina','brother')),('real_kite',('brother',)),
)
def plan(recipe):
    if recipe.get("world_animation")!="park_shadow_replay_v1":
        raise ValueError("Unknown World recipe")
    actors={k:look(recipe["story_cast"][k],seed) for k,seed in (("mina",17),("brother",35))}
    shots=[]
    for i,(sc,(cue,cast)) in enumerate(zip(recipe["scenes"],ORDER,strict=True)):
        if sc["cue"]!=cue or tuple(sc["cast"])!=cast or not sc["image_prompt"].startswith("park "):
            raise ValueError(f"Unknown or mismatched shadow action {i+1}")
        shots.append(dict(id=i,setting="park",time="day",camera="wide",prop="none",pose="idle",
                 effect="world_shadow_"+cue,emotion="neutral",chars=[actors[k] for k in cast]))
    return dict(width=540,height=960,samples=32,shots=shots)
