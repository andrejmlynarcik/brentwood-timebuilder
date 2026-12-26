"""Builder registry shared by the Billericay outlying places modules."""
from btp_groceries import BUILDERS as _GROCERIES
from btp_busy import BUILDERS as _BUSY
from btp_parks import BUILDERS as _PARKS

FUN = {}
for _d in (_GROCERIES, _BUSY, _PARKS):
    for _k, _v in _d.items():
        assert _k not in FUN, "duplicate plot %s" % _k
        FUN[_k] = _v
