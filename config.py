import os
from dotenv import load_dotenv


load_dotenv()

PRICE_PER_MILLION_TOKEN = 2.5

PRICING = {
    "OpenAI": {
        "input_per_million": 0.15,
        "output_per_million": 0.60,
    },
    "DeepSeek": {
        "input_per_million": 0.14,
        "output_per_million": 0.28,
    },
}

PROVIDERS = {
    "OpenAI": {
        "api_key": os.getenv("OPENAI_API_KEY"),
        "base_url": None,
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    },
    "DeepSeek": {
        "api_key": os.getenv("DEEPSEEK_API_KEY"),
        "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        "model": os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    },
}

DEFAULT_PROVIDER = os.getenv("DEFAULT_PROVIDER", "DeepSeek")
DEFAULT_BACKUP_PROVIDER = os.getenv("DEFAULT_BACKUP_PROVIDER", "OpenAI")
DAILY_BUDGET_USD = float(os.getenv("DAILY_BUDGET_USD", "0.10"))
