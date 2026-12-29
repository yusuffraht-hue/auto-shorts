"""Translate authenticated GitHub platform evidence into the draft pilot policy.

The caller must fetch the exact run and review-history endpoints with Actions
read permission. Never accept stdin/form claims as a source for these records.
No HTTP, credentials, workflow trigger, provider operation or side effect.
"""
from datetime import datetime,timedelta
from pilot_policy import admit_manual_request,release_scope

def github_review_scope(reviewed,run,reviews,provider,now,*,expected,pinned_sha):
    if not isinstance(run,dict) or not isinstance(reviews,list):
        raise ValueError("Archived GitHub review data must come from official endpoints")
    repo=run.get("repository") or {}
    actor=run.get("actor") or {}
    triggering=run.get("triggering_actor") or {}
    sha=run.get("head_sha")
    if (run.get("head_branch")!="main" or sha!=pinned_sha
        or repo.get("full_name")!=expected.get("repository")
        or (run.get("head_repository") or {}).get("id")!=expected.get("repository_id")
        or actor.get("id")!=triggering.get("id")):
        raise ValueError("Run does not match the protected first default-branch checkout")
    scope=release_scope(reviewed)
    key="Approve one $0 Shorts pilot "+scope
    env_id=expected.get("environment_id")
    if type(env_id) is not int or env_id<=0:
        raise ValueError("Missing provisioned protected-environment ID")
    applicable=[r for r in reviews if any(v.get("id")==env_id and v.get("name")==expected.get("environment")
                                        for v in r.get("environments",[]))]
    # Do not trust response ordering or let an older matching approval hide rejection.
    if len(applicable)!=1:
        raise ValueError("Need exactly one clear protected review for this run")
    review=applicable[0]
    if review.get("state")!="approved" or review.get("comment","").strip()!=key:
        raise ValueError("Protected review did not approve this exact scope digest")
    try:
        created=datetime.fromisoformat(run["created_at"])
        if created.tzinfo is None or now.tzinfo is None or now<created:
            raise ValueError("invalid action time")
    except (ValueError,TypeError,KeyError) as exc:
        raise ValueError("No reliable run start for the one-time approval window") from exc
    # GitHub's response gives a run-bound review entry, not a signed scope field.
    # A fixed short window from run creation is conservative and independent of comment text.
    approval={"run_id":run.get("id"),"reviewer_id":(review.get("user") or {}).get("id"),
              "state":review.get("state"),"environment":expected.get("environment"),"sha":sha,
              "scope_sha256":scope,"expires_at":(created+timedelta(hours=6)).isoformat()}
    event={"name":run.get("event"),"ref":"refs/heads/"+run["head_branch"],
           "run_attempt":run.get("run_attempt"),"repository_id":repo.get("id"),
           "workflow_id":run.get("workflow_id"),"actor_id":actor.get("id"),
           "run_id":run.get("id"),"sha":sha}
    return admit_manual_request(reviewed,event,approval,provider,now,expected=expected)
