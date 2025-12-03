# ai_engine.py
import httpx
import json
from config import DEEPSEEK_API_KEY, DEEPSEEK_API_URL, DEEPSEEK_MODEL, DUCK_PERSONALITY
import asyncio

class DeepSeekEngine:
    def __init__(self):
        self.api_key = DEEPSEEK_API_KEY
        self.api_url = DEEPSEEK_API_URL
        self.model = DEEPSEEK_MODEL
    
    async def generate_response(self, messages: list, system_prompt: str = None) -> str:
        """
        Генерирует ответ от DeepSeek API
        
        Args:
            messages: История сообщений
            system_prompt: Системный промпт (persona для утки)
        
        Returns:
            Ответ от моделей
        """
        if system_prompt is None:
            system_prompt = DUCK_PERSONALITY
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                *messages
            ],
            "temperature": 0.8,
            "max_tokens": 500,
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    json=payload,
                    headers=headers,
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                if "choices" in data and len(data["choices"]) > 0:
                    return data["choices"][0]["message"]["content"]
                else:
                    return "Кря? Что-то сломалось в моём мозге... 🦆"
        
        except Exception as e:
            print(f"❌ DeepSeek API Error: {e}")
            return f"Ошибка при обращении к API: {str(e)}"
    
    async def analyze_answer(self, user_answer: str, question_type: str) -> dict:
        """
        Анализирует ответ пользователя на предмет правильности
        
        Args:
            user_answer: Ответ пользователя
            question_type: Тип вопроса (lecture, fine_tuning, lora, etc)
        
        Returns:
            {'is_correct': bool, 'confidence': float, 'reason': str}
        """
        
        analysis_prompts = {
            "lecture": "Описывает ли этот ответ содержание лекции по дообучению моделей, RAG, Fine-Tuning, LoRA? Ответь только 'yes' или 'no' и объясни.",
            "fine_tuning": "Описывает ли этот ответ правильно что такое Fine-Tuning и как он работает? Ответь только 'yes' или 'no'.",
            "lora": "Описывает ли этот ответ правильно что такое LoRA и его преимущества? Ответь только 'yes' или 'no'.",
            "quantization": "Описывает ли этот ответ правильно что такое квантование/QLoRA? Ответь только 'yes' или 'no'.",
        }
        
        prompt = analysis_prompts.get(question_type, "Правильный ли этот ответ?")
        
        messages = [
            {"role": "user", "content": f"{prompt}\n\nОтвет пользователя: {user_answer}"}
        ]
        
        try:
            response = await self.generate_response(
                messages,
                system_prompt="Ты эксперт по машинному обучению. Оценивай ответы студентов объективно."
            )
            
            is_correct = "yes" in response.lower()
            return {
                "is_correct": is_correct,
                "confidence": 0.8,
                "reason": response
            }
        except Exception as e:
            return {
                "is_correct": False,
                "confidence": 0.0,
                "reason": f"Ошибка анализа: {str(e)}"
            }

# Инстанс для использования
ai_engine = DeepSeekEngine()

async def test_deepseek():
    """Тест подключения к DeepSeek"""
    engine = DeepSeekEngine()
    try:
        response = await engine.generate_response(
            [{"role": "user", "content": "Привет! Ты кто?"}]
        )
        print(f"✅ DeepSeek работает: {response[:100]}")
    except Exception as e:
        print(f"❌ DeepSeek ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(test_deepseek())