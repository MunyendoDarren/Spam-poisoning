import unittest
from run import average

class PoisoningTests(unittest.TestCase):
    def test_attacks_do_damage(self):
        clean = average(None, 0, False)
        self.assertLess(average("label_flip", 0.20, False)["spam_caught"], clean["spam_caught"] - 0.2)
        self.assertGreater(average("targeted", 0.10, False)["campaign_evades"], 0.5)
        self.assertGreater(average("backdoor", 0.05, False)["backdoor_evades"], 0.9)

    def test_defence_helps_targeted(self):
        self.assertLess(average("targeted", 0.10, True)["campaign_evades"], 0.2)

    def test_backdoor_survives_defence(self):
        self.assertGreater(average("backdoor", 0.05, True)["backdoor_evades"], 0.9)

if __name__ == "__main__":
    unittest.main()
