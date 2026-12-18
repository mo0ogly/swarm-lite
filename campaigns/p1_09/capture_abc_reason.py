"""Capture the real abc9c34 Stop reason for an R01-shaped failing postcondition set."""
import json, sys, unittest
sys.path.insert(0, sys.argv[1])
import test_postconditions as tp
from reprise import hook
STATES = json.loads(sys.argv[2])
OUT = sys.argv[3]

class Capture(tp.PostconditionTests):
    def runTest(self):
        self.contract_with_observation(STATES)
        self.pin()
        msg = hook(self.path, dict(self.stop, turn_id="p109-capture"))
        with open(OUT, "w") as f:
            json.dump(msg, f, ensure_ascii=False)
        assert msg.get("decision") == "block", msg

r = unittest.TextTestRunner(verbosity=0).run(Capture())
sys.exit(0 if r.wasSuccessful() else 1)
