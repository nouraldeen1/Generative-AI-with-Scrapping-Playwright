from openai import OpenAI  # Import the OpenAI client class for API access
from prompts import prompts  # Import the prompts dictionary from project root (was config.prompts)
import json  # Used to read and parse the API key from a JSON file
import os


# Initialize the OpenAI client with the API key from a local JSON file
def initialize_client():
    # Open the configuration file that stores your API key securely
    # openai_key.json is at the project root in this repository
    with open("openai_key.json", "r") as f:
        api_key = json.load(f).get("api_key")  # Load the key from JSON
    # Create and return an OpenAI client object using the key
    return OpenAI(api_key=api_key)


# Create a global client instance so it can be reused by other functions
client = initialize_client()


def load_prompt(key, extra_text: str = None, summary_path: str = "tmp/summary.json"):
    """Retrieve a prompt from `prompts` and always append the JSON summary (if present).

    - key: prompt key in `prompts`
    - extra_text: optional string to append to the prompt
    - summary_path: path to the JSON summary file
    """
    base = prompts.get(key, "")

    parts = [base] if base else []

    # Always attempt to append the summary (will add a notice if missing)
    try:
        with open(summary_path, "r", encoding="utf-8") as sf:
            summary_obj = json.load(sf)
        pretty = json.dumps(summary_obj, ensure_ascii=False, indent=2)
        parts.append("\n\n--- Parsed page summary (JSON) ---\n" + pretty)
    except FileNotFoundError:
        parts.append(f"\n\n[Summary file not found at {summary_path}]")
    except Exception as exc:
        parts.append(f"\n\n[Error reading summary file: {exc}]")

    if extra_text:
        parts.append(str(extra_text))

    return "\n\n".join([p for p in parts if p])


# Generate text using OpenAI’s chat completion endpoint
def generate_text(prompt):
    # The chat API expects a list of message dictionaries (role + content)
    messages = [{"role": "user", "content": prompt}]
    
    # Send the request to the OpenAI API
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # Specify the chat model to use
        messages=messages,  # Provide the user message(s)
        max_tokens=700,  # Limit output tokens to control response length and cost
    )
    
    # Extract and return the generated text content from the API response
    return response.choices[0].message.content.strip()
