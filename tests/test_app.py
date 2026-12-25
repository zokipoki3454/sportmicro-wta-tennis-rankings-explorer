import unittest

import app


class TestAppModule(unittest.TestCase):
    def test_ui_module_exposes_client_without_importing_streamlit(self):
        self.assertIsInstance(app.client, app.SportmicroClient)
        self.assertTrue(callable(app.main))


if __name__ == "__main__":
    unittest.main()
