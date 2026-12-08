"""Draft protected ledger for pre-public receipts, sharing cron's Git slot keys."""
from buffer_git_ledger import GitBufferLedger, LedgerConflict
from public_pilot_ledger import _valid, ID
from sealed_receipts import pack, unpack

class SealedGitLedger(GitBufferLedger):
    """Only the pilot may use this keyed view; legacy cron needs no key."""
    allowed={**GitBufferLedger.allowed,
             "reserved":{"upload_identified","private_verified"},
             "upload_identified":{"private_verified"}}

    def __init__(self,repo,master,**kwargs):
        super().__init__(repo,**kwargs)
        if type(master) is not bytes or len(master)!=32:
            raise ValueError("A dedicated 32-byte receipt key is required")
        self._key=master

    def public_snapshot(self,base):
        return super().snapshot(base)

    def snapshot(self,base):
        visible=self.public_snapshot(base)
        result={}
        for path,row in visible.items():
            if "sealed_receipt" not in row:
                result[path]=row
                continue
            try:
                private=unpack(row,self._key)
                if self.path(private)!=path:
                    raise ValueError("Receipt path differs from its protected slot")
            except ValueError as exc:
                raise LedgerConflict("A protected ledger row cannot be reconciled with the provisioned key") from exc
            result[path]=private
        return result

    def record(self,base,path,row):
        if self.path(row)!=path:
            raise ValueError("Receipt path mismatch")
        if row.get("state")=="published":
            _valid(row)
            video=row.get("video_id")
            if not isinstance(video,str) or not ID.fullmatch(video):
                raise ValueError("Missing verified public ID")
            public={k:row[k] for k in ("slot","day","format","content_key","media_sha256","publish_at","state")}
            public["video_id"]=video
        else:
            public=pack(row,self._key)
        # The inherited Git implementation only ever receives the public projection.
        super().record(base,path,public)
