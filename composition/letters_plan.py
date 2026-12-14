
known = {
    "hook":"letters_hook",
    "take_route_bag":"letters_take_bag",
    "return_route_bag":"letters_return_bag",
    "before_return":"letters_hesitate",
    "own_redelivery":"letters_deliver",
    "lower_rack":"letters_lower",
    "clear_rack":"letters_clear",
    "clean_control":"letters_clean",
    "edge_smear":"letters_mark",
    "clean_after_fix":"letters_fixed",
}
contract = [
    ("hook","used_mail",()),
    ("take_route_bag","used_mail",("postmaster","tariq")),
    ("clean_control","raised_clear",()),
    ("lower_rack","lowering",("postmaster",)),
    ("edge_smear","lowered_contact",()),
    ("clear_rack","swung_clear",("postmaster",)),
    ("clean_after_fix","swung_clear",()),
    ("before_return","swung_clear",("postmaster","tariq")),
    ("return_route_bag","swung_clear",("postmaster","tariq")),
    ("own_redelivery","swung_clear",("postmaster","tariq")),
]
def audit(recipe, *, partial=False):
    if recipe.get("mystery_animation")!="dry_letters_v1":
        raise ValueError("Unknown recipe")
    scenes=recipe["scenes"]
    actual=[(x["cue"],x["rack"],tuple(x["cast"])) for x in scenes]
    if actual!=contract:
        raise ValueError("Broken action order, prop state, or role continuity")
    if set(recipe["story_cast"])!={"postmaster","tariq"}:
        raise ValueError("Cast must retain postmaster and courier identity")
    blocked=[x["cue"] for x in scenes if x["cue"] not in known]
    if blocked and not partial:
        raise ValueError(f"Missing rendered actions: {', '.join(blocked)}")
    return blocked

