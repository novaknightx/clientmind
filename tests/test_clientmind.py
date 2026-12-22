import sys
import types
import unittest
from unittest.mock import MagicMock, patch


def _install_fake_groq():
    if "groq" not in sys.modules:
        fake_groq = types.ModuleType("groq")
        fake_groq.Groq = MagicMock()
        sys.modules["groq"] = fake_groq


_install_fake_groq()
import agent  # noqa: E402
import memory  # noqa: E402


class ClientMindTests(unittest.TestCase):
    def test_get_opening_brief_passes_system_prompt_with_memories(self):
        fake_choice = MagicMock()
        fake_choice.message.content = "Welcome back. Priya prefers warm earthy tones."
        fake_response = MagicMock()
        fake_response.choices = [fake_choice]

        fake_client = MagicMock()
        fake_client.chat.completions.create.return_value = fake_response

        with patch("agent.recall", return_value={"results": [{"content": "Wants warm earthy tones"}]}), \
             patch("agent._get_client", return_value=fake_client):
            brief = agent.get_opening_brief("priya_sharma", "Priya Sharma", "Brand Redesign")

        self.assertIn("Welcome back", brief)
        call_kwargs = fake_client.chat.completions.create.call_args.kwargs
        messages = call_kwargs["messages"]
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("Wants warm earthy tones", messages[0]["content"])

    def test_missing_hindsight_key_raises_clear_error(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(RuntimeError):
                memory._get_headers()


if __name__ == "__main__":
    unittest.main()
