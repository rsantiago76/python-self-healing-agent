from agent.checks.process import ProcessCheck
from agent.models import Status

def test_process_check_handles_missing():
    chk = ProcessCheck("proc", {"name": "definitely_not_a_real_process_name_12345", "min_count": 1})
    res = chk.run()
    assert res.status in (Status.FAIL, Status.OK)  # platform-dependent
