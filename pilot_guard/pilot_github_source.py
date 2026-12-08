"""Read-only GitHub evidence path for the isolated proposal helper.

Caller supplies an authenticated GET for the pinned repository; no API token
or publisher is accepted here, and only fixed resource paths are constructed.
"""
import re
from pilot_provenance import verify_provenance

OWNER_REPO=re.compile(r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}\Z")
SHA=re.compile(r"[a-f0-9]{40}\Z")

def load_source(pin,get_json,get_job_log,now):
    repo=pin.get("repo")
    if not isinstance(repo,str) or not OWNER_REPO.fullmatch(repo) or any(part in {".",".."} for part in repo.split("/")):
        raise ValueError("Unsupported reviewed repository name")
    fixed={}
    for key in ("run_id","attempt","job_id","artifact_id"):
        if type(pin.get(key)) is not int or pin[key]<1:
            raise ValueError("A reviewed positive GitHub ID is required")
        fixed[key]=pin[key]
    sha=pin.get("checkout")
    if not isinstance(sha,str) or not SHA.fullmatch(sha):
        raise ValueError("The exact rendered checkout is required")
    base=f"/repos/{repo}"
    run_id=fixed["run_id"]
    attempt=fixed["attempt"]
    run=get_json(f"{base}/actions/runs/{run_id}")
    if run.get("run_attempt")!=attempt:
        raise ValueError("No rerun can replace the reviewed source")
    jobs=get_json(f"{base}/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100")
    rows=[j for j in jobs.get("jobs",[]) if j.get("id")==fixed["job_id"]]
    if len(rows)!=1:
        raise ValueError("The reviewed job was not uniquely present in the pinned attempt")
    evidence={"pin":pin,"run":run,"job":rows[0],
            "artifact":get_json(f"{base}/actions/artifacts/{fixed['artifact_id']}"),
            "checkout":get_json(f"{base}/git/commits/{sha}"),
            "job_log":get_job_log(f"{base}/actions/jobs/{fixed['job_id']}/logs")}
    verify_provenance(*(evidence[k] for k in ("pin","run","job","artifact","checkout","job_log")),now)
    return evidence
