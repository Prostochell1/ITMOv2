import unittest
from service import subscribe, unsubscribe, subscribers


class SubscribeTest(unittest.TestCase):
    def setUp(self):
        subscribers.clear()

    def test_subscribe(self):
        self.assertEqual(subscribe("Ann"), {"subscribed": True})
        self.assertEqual(subscribers, {"Ann"})

    def test_empty(self):
        with self.assertRaises(ValueError):
            subscribe(" ")

    def test_duplicate(self):
        subscribe("Ann")
        subscribe("Ann")
        self.assertEqual(len(subscribers), 1)

    def test_name_too_long_raises(self):
        long_name = "a" * 65
        with self.assertRaisesRegex(ValueError, "name too long"):
            subscribe(long_name)


class UnsubscribeTest(unittest.TestCase):
    def setUp(self):
        subscribers.clear()

    def test_unsubscribe_empty(self):
        with self.assertRaises(ValueError):
            unsubscribe(" ")

    def test_unsubscribe_success(self):
        subscribe("Bob")
        self.assertEqual(unsubscribe("Bob"), {"unsubscribed": True})
        self.assertNotIn("Bob", subscribers)

    def test_unsubscribe_repeat_false(self):
        subscribe("Eve")
        unsubscribe("Eve")
        self.assertEqual(unsubscribe("Eve"), {"unsubscribed": False})


if __name__ == "__main__":
    unittest.main()
