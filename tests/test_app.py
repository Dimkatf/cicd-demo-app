import unittest
from app import Handler
from io import BytesIO
from unittest.mock import patch, MagicMock

class TestApp(unittest.TestCase):
    def test_health(self):
        # Создаем фейковый запрос
        handler = Handler(MagicMock(), MagicMock(), MagicMock())
        handler.path = '/health'
        handler.wfile = BytesIO()
        
        # Вызываем метод
        handler.do_GET()
        
        # Проверяем, что вернулся код 200 и правильный JSON
        handler.send_response.assert_called_with(200)
        self.assertIn(b'{"status": "ok"}', handler.wfile.getvalue())
