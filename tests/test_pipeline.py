import json
import os
import tempfile
import unittest
import base64
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from content.generator import get_lesson
from generation.image import build_prompt, generate_story_image
from post.instagram import post_story


ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_curriculum_has_seven_valid_lessons(self) -> None:
        lessons = json.loads(
            (ROOT / "src/content/curriculum_7days.json").read_text(encoding="utf-8")
        )
        self.assertEqual([lesson["day"] for lesson in lessons], list(range(1, 8)))
        self.assertEqual({lesson["track"] for lesson in lessons}, {"robotics", "uav", "vision"})
        self.assertTrue(all(len(lesson["bullets"]) == 3 for lesson in lessons))

    def test_specific_day_selection(self) -> None:
        self.assertEqual(get_lesson(1)["day"], 1)
        self.assertEqual(get_lesson(7)["day"], 7)

    def test_prompt_contains_exact_lesson_text(self) -> None:
        lesson = get_lesson(3)
        prompt = build_prompt(lesson)
        self.assertIn(lesson["title"], prompt)
        self.assertIn(lesson["analogy"], prompt)
        for bullet in lesson["bullets"]:
            self.assertIn(bullet, prompt)

    @patch("generation.image.genai.Client")
    def test_image_generation_writes_returned_bytes(self, client_class: MagicMock) -> None:
        image_bytes = b"generated-jpeg"
        client_class.return_value.interactions.create.return_value.output_image = (
            SimpleNamespace(data=base64.b64encode(image_bytes).decode("ascii"))
        )
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
                output = generate_story_image(get_lesson(1), directory)
            self.assertEqual(output.read_bytes(), image_bytes)
            client_class.return_value.interactions.create.assert_called_once()

    @patch("post.instagram.requests.Session")
    def test_instagram_publish_uses_exactly_two_calls(self, session_class: MagicMock) -> None:
        session = session_class.return_value.__enter__.return_value
        container = MagicMock()
        container.json.return_value = {"id": "container-id"}
        published = MagicMock()
        published.json.return_value = {"id": "media-id"}
        session.post.side_effect = [container, published]

        with patch.dict(
            os.environ,
            {"IG_USER_ID": "ig-id", "ACCESS_TOKEN": "token"},
            clear=False,
        ):
            self.assertEqual(post_story("https://example.com/story.jpg"), {"id": "media-id"})
        self.assertEqual(session.post.call_count, 2)


if __name__ == "__main__":
    unittest.main()
