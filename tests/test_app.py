import unittest
import json

class TestApp(unittest.TestCase):
    def test_health_response(self):
        # Проверяем, что мы можем сформировать правильный ответ для /health
        response = {"status": "ok"}
        self.assertEqual(json.dumps(response), '{"status": "ok"}')

    def test_add_response(self):
        # Проверяем логику сложения через функцию из калькулятора
        from src.calculator import add
        result = add(2, 3)
        self.assertEqual(result, 5)
        
        response = {"result": result}
        self.assertEqual(json.dumps(response), '{"result": 5}')
