import importlib.util, pathlib, unittest
spec = importlib.util.spec_from_file_location(
    "check_chat_register",
    pathlib.Path(__file__).parent.parent
    / "skills/context-handover/scripts/check_chat_register.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

def reg(state="deleted", verdict=True, evidence="state.md"):
    return {"run": "EQ", "coordination_chat": "coord", "live_verified_at": "2026-12-28T17:00:00+01:00",
            "chats": [{"seq": 2, "title": "EQ02 review", "role": "review",
                       "origin": "EQ01", "return_to": "EQ01",
                       "state": state, "completion_recorded": verdict, "chat_id": "id-2", "expiry": "2026-12-28T20:00:00+01:00", "open_return": None,
                       "evidence": evidence}]}

class ChatRegisterTests(unittest.TestCase):
    def test_valid_deleted_passes_gate(self):
        self.assertEqual(mod.check(reg(), gate=True), [])
    def test_deletable_blocks_gate(self):
        self.assertTrue(mod.check(reg("deletable"), gate=True))
        self.assertEqual(mod.check(reg("deletable")), [])
    def test_deletable_without_verdict_fails(self):
        self.assertTrue(mod.check(reg("deletable", verdict=False)))
    def test_missing_owner_fails(self):
        data = reg(); del data["coordination_chat"]
        self.assertTrue(mod.check(data))
    def test_open_review_blocks_gate(self):
        self.assertTrue(mod.check(reg("open"), gate=True))
    def test_local_role_vocabulary_accepted(self):
        data = reg(); data["chats"][0]["role"] = "implementa"
        self.assertEqual(mod.check(data, gate=True), [])
    def test_bad_types_do_not_crash(self):
        data = reg(); data["chats"][0]["seq"] = [2]
        self.assertTrue(mod.check(data))
        data = reg(); data["chats"] = ["x"]
        self.assertTrue(mod.check(data))
    def test_unhashable_types_do_not_crash(self):
        data = reg(); data["chats"][0]["role"] = []
        self.assertTrue(mod.check(data))
        data = reg(); data["chats"][0]["state"] = {}
        self.assertTrue(mod.check(data))
    def test_bad_dates_fail_gate(self):
        data = reg(); data["chats"][0]["expiry"] = "banana"
        self.assertTrue(mod.check(data, gate=True))
        data = reg(); data["live_verified_at"] = "2999-01-01T00:00:00+00:00"
        self.assertTrue(mod.check(data, gate=True))
    def test_coordination_deleted_blocks_gate(self):
        data = reg(); data["chats"][0]["role"] = "coord"
        self.assertTrue(mod.check(data, gate=True))
    def test_naive_expiry_open_gate_no_crash(self):
        data = reg("open"); data["chats"][0]["role"] = "implementa"
        data["chats"][0]["expiry"] = "2020-01-01T00:00:00"
        self.assertTrue(mod.check(data, gate=True))
    def test_past_expiry_open_blocks_gate(self):
        data = reg("open"); data["chats"][0]["role"] = "implementa"
        data["chats"][0]["expiry"] = "2020-01-01T00:00:00+00:00"
        self.assertTrue(mod.check(data, gate=True))
    def test_open_return_key_required(self):
        data = reg(); del data["chats"][0]["open_return"]
        self.assertTrue(mod.check(data))
    def test_duplicate_seq_fails(self):
        data = reg(); dup = dict(data["chats"][0]); dup["chat_id"] = "id-3"; data["chats"].append(dup)
        self.assertTrue(mod.check(data))

if __name__ == "__main__":
    unittest.main()
