"""Authenticated private receipt envelopes for a draft public ledger.

Only pre-publication metadata is sealed with a dedicated, owner-provisioned
master key. A production runner would need private key storage and must never
upload or log raw transient receipts. This module performs no provider/Git I/O.
"""
import base64
import hashlib
import hmac
import json
import secrets

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from public_pilot_ledger import PRIVATE_STATES, public_hold

SCHEMA="shorts-pilot-receipt-v1"
PRIVATE_FIELDS={"video_id","channel_id","never_published","made_for_kids","disclosure_verified","privacy_status","processed"}
PUBLIC_FIELDS={"slot","day","format","content_key","media_sha256","publish_at","state","private_receipt_commitment"}
MAX_PACKET=4096

def _dump(doc):
    return json.dumps(doc,sort_keys=True,separators=(",",":")).encode()

def _keys(master):
    if type(master) is not bytes or len(master)!=32:
        raise ValueError("A dedicated 32-byte pilot receipt key must be provisioned")
    return [hmac.new(master,(SCHEMA+name).encode(),hashlib.sha256).digest() for name in ("/aes-gcm","/public-commitment")]

def pack(record,master):
    """Public-safe hold plus one sealed private payload, bound to every hold field."""
    secret,commit=_keys(master)
    hold=public_hold(record,commit)
    # A protected reservation may already know the channel, but an ID must
    # not exist until the provider really returns one. Seal even this field.
    if hold["state"]=="reserved" and "channel_id" not in record:
        return hold
    if hold["state"]=="reserved" and "video_id" in record:
        raise ValueError("A new reservation cannot already name a video")
    data={field:record[field] for field in PRIVATE_FIELDS if field in record}
    if hold["state"]!="reserved" and not isinstance(data.get("video_id"),str):
        raise ValueError("Missing private receipt identity")
    nonce=secrets.token_bytes(12)
    aad=SCHEMA.encode()+b"\0"+_dump(hold)
    packet=AESGCM(secret).encrypt(nonce,_dump(data),aad)
    return {**hold,"sealed_receipt":base64.urlsafe_b64encode(nonce+packet).decode("ascii")}

def unpack(row,master):
    """Recover only the same scoped record with the owner-only key."""
    secret,commit=_keys(master)
    if not isinstance(row,dict) or set(row)-PUBLIC_FIELDS-{"sealed_receipt"} or row.get("state") not in PRIVATE_STATES:
        raise ValueError("Invalid receipt row schema")
    hold={k:v for k,v in row.items() if k!="sealed_receipt"}
    if hold["state"]=="reserved" and "sealed_receipt" not in row:
        if public_hold(hold,commit)!=row:
            raise ValueError("Unexpected fields in initial reservation")
        return hold
    blob=row.get("sealed_receipt")
    if not isinstance(blob,str) or len(blob)>MAX_PACKET:
        raise ValueError("Missing or oversized sealed receipt")
    try:
        raw=base64.b64decode(blob,altchars=b"-_",validate=True)
        if len(raw)<29:
            raise ValueError("Truncated private receipt")
        data=json.loads(AESGCM(secret).decrypt(raw[:12],raw[12:],SCHEMA.encode()+b"\0"+_dump(hold)))
    except (InvalidTag,ValueError,TypeError,UnicodeError) as exc:
        raise ValueError("Sealed receipt failed authentication; reconcile manually") from exc
    if not isinstance(data,dict) or set(data)-PRIVATE_FIELDS:
        raise ValueError("Malformed sealed receipt payload")
    recovered={k:v for k,v in hold.items() if k!="private_receipt_commitment"}|data
    if public_hold(recovered,commit)!=hold:
        raise ValueError("Recovered receipt does not match the exact release hold")
    return recovered
