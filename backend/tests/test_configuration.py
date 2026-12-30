import unittest

from pharma_expert.infrastructure.config import ConfigurationError, Settings


class SettingsTests(unittest.TestCase):
    def test_defaults_bind_loopback_and_have_no_database(self):
        self.assertEqual(Settings.from_env({}), Settings())

    def test_parses_explicit_values(self):
        self.assertEqual(
            Settings.from_env(
                {
                    "PHARMA_PORT": "0",
                    "PHARMA_LOG_LEVEL": "debug",
                    "PHARMA_DATABASE": "records.sqlite3",
                }
            ),
            Settings(port=0, log_level="DEBUG", database_path="records.sqlite3"),
        )

    def test_rejects_invalid_configuration(self):
        for env in (
            {"PHARMA_HOST": "0.0.0.0"},
            {"PHARMA_PORT": "abc"},
            {"PHARMA_PORT": "+1"},
            {"PHARMA_PORT": "１２"},
            {"PHARMA_PORT": "65536"},
            {"PHARMA_LOG_LEVEL": "TRACE"},
            {"PHARMA_DATABASE": "   "},
            {"PHARMA_DATABASE": "records\x00.sqlite3"},
            {"PHARMA_DATABASE": "records\n.sqlite3"},
            {"PHARMA_POSTGRES_DSN": "   "},
        ):
            with self.subTest(env=env), self.assertRaises(ConfigurationError):
                Settings.from_env(env)

    def test_strips_database_paths_and_dsn_surrounding_whitespace(self):
        self.assertEqual(
            Settings.from_env(
                {
                    "PHARMA_DATABASE": " records.sqlite3 ",
                    "PHARMA_POSTGRES_DSN": " postgresql://localhost/test ",
                }
            ),
            Settings(
                database_path="records.sqlite3",
                postgres_dsn="postgresql://localhost/test",
            ),
        )


if __name__ == "__main__":
    unittest.main()
