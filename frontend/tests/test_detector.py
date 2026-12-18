import unittest

from backend.app.services.detector import predict_news


class DetectorTests(unittest.TestCase):
    def test_sensational_article_scores_as_fake(self):
        result = predict_news(
            "Breaking shocking cure exposed",
            "BREAKING! A miracle cure has gone viral and they do not want you to know about it. "
            "Anonymous sources claim it works with no evidence. Share this shocking secret now!",
            ["fake scam", "misleading rumor"],
        )

        self.assertEqual(result.fake_news_label, "Fake")
        self.assertGreaterEqual(result.final_risk_score, 0.5)

    def test_sourced_article_scores_as_real(self):
        result = predict_news(
            "Ministry confirms school schedule",
            "According to the official statement, public records show that the school schedule was "
            "approved after recommendations from university researchers and district officers.",
            ["verified reliable", "good evidence"],
        )

        self.assertEqual(result.fake_news_label, "Real")

    def test_ai_like_article_is_detected(self):
        result = predict_news(
            "Digital education landscape",
            "Digital education plays a crucial role in the modern learning landscape. Furthermore, "
            "it is important to note that online platforms provide comprehensive opportunities. "
            "Moreover, this multifaceted approach can enhance accessibility. In conclusion, "
            "digital education underscores the importance of innovation.",
            [],
        )

        self.assertEqual(result.ai_origin_label, "AI-generated")


if __name__ == "__main__":
    unittest.main()
