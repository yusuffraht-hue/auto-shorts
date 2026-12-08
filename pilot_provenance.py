"""Verify an exact reviewed draft render against read-only GitHub evidence."""
from datetime import datetime
import re

SHA1=re.compile(r"[a-f0-9]{40}\Z")
SHA256=re.compile(r"[a-f0-9]{64}\Z")
NAME=re.compile(r"[a-z][a-z0-9-]{2,79}\Z")
STAMP=re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT[0-9:.]+Z\s+")
ANSI=re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
WORKFLOW_PATH=".github/workflows/six-format-render-check.yml"
POSITIVE=("repo_id","workflow_id","run_id","attempt","pr_number","job_id","artifact_id")
HEX=("pr_head","pr_base","checkout")
FIELDS=set(POSITIVE+HEX+("repo","job_name","artifact_name","archive_sha256","render_step"))

def need(condition,message):
    if not condition:
        raise ValueError(message)

def verify_provenance(pin,run,job,artifact,checkout,job_log,now):
    """Use GitHub-returned evidence, not caller assertions in an archive.

    This offline validator makes no network calls and grants no authorization.
    A protected caller must get the exact records for the pinned repository and
    run attempt from GitHub. Logs corroborate the reviewed code/bytes; they are
    not a cryptographic software attestation or a replacement for media hashes.
    """
    need(isinstance(pin,dict) and set(pin)==FIELDS,"A complete reviewed artifact pin is required")
    need(all(type(pin[k]) is int and pin[k]>0 for k in POSITIVE),"Invalid pinned IDs")
    need(all(type(pin[k]) is str and SHA1.fullmatch(pin[k]) for k in HEX),"Invalid pinned commits")
    need(SHA256.fullmatch(str(pin["archive_sha256"])) and NAME.fullmatch(str(pin["artifact_name"])),
         "Invalid pinned archive name or digest")
    need(now.tzinfo is not None,"A timezone-aware check time is required")
    need(run.get("id")==pin["run_id"] and run.get("run_attempt")==pin["attempt"]
         and run.get("workflow_id")==pin["workflow_id"] and run.get("event")=="pull_request"
         and run.get("path")==WORKFLOW_PATH and run.get("status")=="completed"
         and run.get("conclusion")=="success" and run.get("head_sha")==pin["pr_head"],
         "Wrong, repeated or unfinished render workflow")
    repo=run.get("repository") or {}
    head=run.get("head_repository") or {}
    need(repo.get("id")==head.get("id")==pin["repo_id"] and repo.get("full_name")==pin["repo"],
         "Run did not originate in the reviewed repository")
    prs=run.get("pull_requests") or []
    need(sum(p.get("number")==pin["pr_number"] and p.get("head",{}).get("sha")==pin["pr_head"]
        and p.get("base",{}).get("sha")==pin["pr_base"] for p in prs)==1,
         "Wrong reviewed PR head or base")
    need(checkout.get("sha")==pin["checkout"]
         and [p.get("sha") for p in checkout.get("parents",[])]==[pin["pr_base"],pin["pr_head"]],
         "Rendered merge checkout does not join the reviewed base and PR head")
    if "run_attempt" in job:
        need(job["run_attempt"]==pin["attempt"],"Wrong job attempt")
    need(job.get("id")==pin["job_id"] and job.get("run_id")==pin["run_id"]
         and job.get("name")==pin["job_name"] and job.get("status")=="completed"
         and job.get("conclusion")=="success","Wrong or unsuccessful render job")
    need(sum(step.get("name")==pin["render_step"] and step.get("conclusion")=="success"
             for step in job.get("steps",[]))==1,"Named review render did not pass")
    owner=artifact.get("workflow_run") or {}
    need(artifact.get("id")==pin["artifact_id"] and artifact.get("name")==pin["artifact_name"]
         and artifact.get("digest")=="sha256:"+pin["archive_sha256"]
         and owner.get("id")==pin["run_id"] and owner.get("head_sha")==pin["pr_head"]
         and owner.get("repository_id")==owner.get("head_repository_id")==pin["repo_id"],
         "Artifact is not the reviewed file from the exact pinned run")
    try:
        expiry=datetime.fromisoformat(artifact["expires_at"])
    except (ValueError,KeyError,TypeError) as exc:
        raise ValueError("Artifact has no usable expiry") from exc
    need(artifact.get("expired") is False and expiry.tzinfo is not None and now<expiry,
         "The approved artifact expired; never substitute the latest render")
    lines=[ANSI.sub("",STAMP.sub("",s)).strip() for s in job_log.splitlines()]
    shas=[lines[i+1] for i,s in enumerate(lines[:-1]) if s.endswith("git log -1 --format=%H")]
    need(shas==[pin["checkout"]],"The exact job log did not prove the rendered checkout")
    beginning=f"Uploading artifact: {pin['artifact_name']}.zip"
    ending=f"Artifact {pin['artifact_name']} successfully finalized. Artifact ID {pin['artifact_id']}"
    starts=[i for i,x in enumerate(lines) if x==beginning]
    ends=[i for i,x in enumerate(lines) if x==ending]
    need(len(starts)==len(ends)==1 and starts[0]<ends[0],"The exact job did not upload the reviewed asset")
    in_block=lines[starts[0]+1:ends[0]]
    need(not any(x.startswith("Uploading artifact:") for x in in_block)
         and [x for x in in_block if x.startswith("SHA256 digest of uploaded artifact is ")]
          ==["SHA256 digest of uploaded artifact is "+pin["archive_sha256"]],
         "The named upload's archive digest did not match")
    return {**pin,"expires_at":artifact["expires_at"],"mode":"read_only"}

def intake_pinned(proof, reviewed, zip_path, stage, now):
    """Bind the validated provenance fields to the exact-byte intake."""
    from pilot_intake import intake
    need(proof.get("mode")=="read_only" and all(proof.get(k)==reviewed.get(k)
         for k in ("run_id","artifact_id","archive_sha256")),
         "Artifact intake and provenance pin differ")
    return intake(zip_path,reviewed,stage,now)
