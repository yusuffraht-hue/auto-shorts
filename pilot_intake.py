"""Offline intake for one reviewed Actions artifact. No credentials, Git writes or publisher."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

from posting_schedule import planned_slot_time
from release_buffer import BASE_FORMATS, MINIMUM_LEAD, iso, local_candidate
from shorts_release import identity

SHA=re.compile(r"[0-9a-f]{64}\Z")
CHANNEL=re.compile(r"UC[A-Za-z0-9_-]{22}\Z")
MAX_BYTES=32*1024*1024
MAX_METADATA=64*1024
ALLOW={"final.mp4","story.txt","quality-report.json","media-report.json","animation-spec.json"}

def intake(zip_path, reviewed, stage, now):
    """Read a specific receipt and write only a verified MP4 to isolated local staging."""
    if not isinstance(reviewed,dict) or set(reviewed)!={"slot","channel_id","title","description","media_sha256","archive_sha256","run_id","artifact_id"}:
        raise ValueError("One reviewed release record is required")
    slot=reviewed["slot"]
    if not isinstance(slot,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}:[a-z]+",slot) or slot.partition(":")[2] not in BASE_FORMATS:
        raise ValueError("Only a core release slot can enter the pilot")
    when=planned_slot_time(slot)
    if now.tzinfo is None or when-now<MINIMUM_LEAD:
        raise ValueError("Slot is too close or has passed")
    if not CHANNEL.fullmatch(str(reviewed["channel_id"])):
        raise ValueError("Missing exact expected channel")
    if any(type(reviewed[k]) is not int or reviewed[k]<=0 for k in ("artifact_id","run_id")):
        raise ValueError("Missing fixed workflow artifact identity")
    if not all(type(reviewed[k]) is str and SHA.fullmatch(reviewed[k]) for k in ("media_sha256","archive_sha256")):
        raise ValueError("Exact archive and file digests are required")
    title,desc=reviewed["title"],reviewed["description"]
    if type(title) is not str or type(desc) is not str or not title.strip() or len(title)>90 or not desc.strip() or len(desc)>4400:
        raise ValueError("Complete approved title and description required")
    if any(ord(ch)<32 for ch in title) or any(ord(ch)<32 and ch not in "\n\t" for ch in desc):
        raise ValueError("Invalid text in approved metadata")
    zip_path=Path(zip_path)
    if not zip_path.is_file() or zip_path.stat().st_size>MAX_BYTES:
        raise ValueError("Archive exceeds the pilot budget or is missing")
    with zip_path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=reviewed["archive_sha256"]:
            raise ValueError("Proof archive does not match review")
    with ZipFile(zip_path) as z:
        blobs={}
        for info in z.infolist():
            name=info.filename
            if name not in ALLOW or name in blobs or str(PurePosixPath(name))!=name or info.is_dir():
                raise ValueError("Unexpected, duplicate or unsafe artifact member")
            mode=(info.external_attr>>16)&0o170000
            if mode not in {0,0o100000} or info.flag_bits&1:
                raise ValueError("Only plain, unencrypted artifact files are permitted")
            if info.file_size>(MAX_BYTES if name=="final.mp4" else MAX_METADATA) or info.file_size<=0:
                raise ValueError("Unexpected artifact member size")
            with z.open(info) as f:
                blobs[name]=f.read(info.file_size+1)
            if len(blobs[name])!=info.file_size:
                raise ValueError("Unexpected archive member length")
    if not {"final.mp4","story.txt","quality-report.json"}.issubset(blobs):
        raise ValueError("Missing proof file")
    if blobs["story.txt"].decode().splitlines()[0]!=title:
        raise ValueError("Approved title differs from the artifact")
    if json.loads(blobs["quality-report.json"]).get("passed") is not True:
        raise ValueError("Artifact failed rendering quality gates")
    if hashlib.sha256(blobs["final.mp4"]).hexdigest()!=reviewed["media_sha256"]:
        raise ValueError("MP4 changed since exact review")
    stage=Path(stage)
    if not stage.is_dir() or stage.is_symlink() or any(stage.iterdir()):
        raise ValueError("Use an empty isolated pilot directory")
    media=stage/"final.mp4"
    metadata={"snippet":{"title":title+" #Shorts","description":desc,
                         "categoryId":"24","tags":["Shorts"]},
              "status":{"privacyStatus":"private","containsSyntheticMedia":True,
                        "selfDeclaredMadeForKids":False}}
    candidate={"format":slot.partition(":")[2],"quality_passed":True,"editorial_approved":True,
               "media_path":str(media),"sha256":reviewed["media_sha256"],"metadata":metadata,
               "content_key":identity({"metadata":metadata})}
    with media.open("xb") as f:
        f.write(blobs["final.mp4"])
    if not local_candidate(candidate):
        media.unlink()
        raise ValueError("Staged MP4 failed the existing release-quality verification")
    return {"mode":"read_only","slot":slot,"publish_at":iso(when),"channel_id":reviewed["channel_id"],
            "artifact_id":reviewed["artifact_id"],"run_id":reviewed["run_id"],"candidate":candidate}
