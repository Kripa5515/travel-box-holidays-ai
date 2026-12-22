import tiktoken

def count_tokens(text: str, model_name: str = "gpt-4o-mini") -> int:
    """Diy gaye text ke tokens count karta hai."""
    try:
        encoding = tiktoken.encoding_for_model(model_name)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    
    tokens = encoding.encode(text)
    return len(tokens)