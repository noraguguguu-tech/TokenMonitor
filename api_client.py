from openai import OpenAI
from config import PROVIDERS


def create_client(provider_name):
    provider = PROVIDERS[provider_name]
    api_key = provider["api_key"]

    if not api_key:
        raise ValueError(f"{provider_name} API key is not configured")

    client_options = {"api_key": api_key}

    if provider["base_url"]:
        client_options["base_url"] = provider["base_url"]

    return OpenAI(**client_options)


def get_usage(provider_name):
    provider = PROVIDERS[provider_name]
    client = create_client(provider_name)

    response = client.chat.completions.create(
        model=provider["model"],
        messages=[
            {
                "role": "user",
                "content": "Hello. Reply with one short sentence."
            }
        ],
        max_tokens=32
    )


    usage = response.usage


    return {
        "provider": provider_name,
        "model": provider["model"],
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens
    }
