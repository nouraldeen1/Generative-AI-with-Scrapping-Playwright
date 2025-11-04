from openai_utils import generate_text, load_prompt  # Import helper functions for text generation and prompt loading
import os


def generate_scenarios():
    """Generate Gherkin scenarios for a Contact Us form using OpenAI.

    This function will ensure the `features/` directory exists before attempting to
    write a new feature file. If no prompt is configured in `prompts.py` for the
    key `contact_us_form`, it will skip calling the OpenAI API.
    """

    # Load the predefined prompt for the "Contact Us" form
    prompt = load_prompt("contact_us_form")

    if not prompt:
        print("No prompt found for 'contact_us_form' in prompts.py — skipping generation.")
        return

    # Send the prompt to OpenAI and generate Gherkin-formatted test scenarios
    scenarios = generate_text(prompt)
    print("Generated Gherkin Scenarios:\n", scenarios)

    # Define the path where the generated scenarios will be saved
    feature_file_path = "features/contact_form.feature"

    # Ensure the directory exists
    feature_dir = os.path.dirname(feature_file_path)
    if feature_dir:
        os.makedirs(feature_dir, exist_ok=True)

    # Attempt to create and write to the feature file
    # Using "x" mode ensures the file is created only if it does not already exist
    try:
        with open(feature_file_path, "x") as f:
            f.write(scenarios)
            print(f"Scenarios saved to {feature_file_path}")
    except FileExistsError:
        # If the file already exists, skip overwriting and inform the user
        print(f"{feature_file_path} already exists. Skipping overwrite...")


# Run the scenario generation only when this script is executed directly
if __name__ == "__main__":
    generate_scenarios()
