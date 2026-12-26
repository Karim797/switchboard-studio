import asyncio, json, os, unittest
import httpx
import ai

def client(content, status=200):
    return httpx.AsyncClient(transport=httpx.MockTransport(
        lambda r: httpx.Response(status, json={"choices": [{"message": {"content": content}}]})))

class AI(unittest.TestCase):
    def setUp(self):
        self.old = dict(os.environ)
        os.environ.update(LLM_API_KEY="k", LLM_BASE_URL="https://llm.test/v1", LLM_MODEL="m")
    def tearDown(self):
        os.environ.clear(); os.environ.update(self.old)
    def go(self, content, phase="listen", action="talk", aside="", status=200):
        return asyncio.run(ai.assist("please get me the signal person", action, aside, phase, "", client(content, status)))
    def test_connects_witness(self): self.assertEqual(self.go('{"label":"ellis"}'), ("tower", ""))
    def test_cannot_choose_a_track(self):
        for bad in ('{"label":"red"}', '{"label":"restart"}', '{"label":"rewind"}', "red", "{}", "[1]"):
            self.assertEqual(self.go(bad, phase="route"), ("talk", ""))
    def test_no_witness_jump_in_route(self): self.assertEqual(self.go('{"label":"may"}', phase="route"), ("talk", ""))
    def test_never_runs_for_sound_guess(self): self.assertEqual(self.go('{"label":"hint"}', phase="echo"), ("talk", ""))
    def test_rules_win(self): self.assertEqual(self.go('{"label":"hint"}', action="carriage"), ("carriage", ""))
    def test_provider_error_falls_back(self): self.assertEqual(self.go('{"label":"hint"}', status=500), ("talk", ""))
    def test_off_without_key(self):
        del os.environ["LLM_API_KEY"]; self.assertEqual(self.go('{"label":"hint"}'), ("talk", ""))
if __name__ == "__main__": unittest.main()
