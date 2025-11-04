from openai_utils import generate_text, load_prompt
import os
import argparse
import re


def parse_and_save_generated_output(text: str, feature_path: str, sut_path: str | None, steps_path: str, overwrite: bool = True):
    """Parse the model's response and save the feature + implemented step definitions.

    Accept either two markers (---FEATURE--- and ---STEPS-PY---) or three markers
    (including ---SUT-PY---). SUT output, if present, is ignored because we don't
    generate or persist SUT files in this workflow.
    """
    parts: dict = {}

    # Prefer the three-marker split if present, fall back to two-marker split
    if '---FEATURE---' in text and '---SUT-PY---' in text and '---STEPS-PY---' in text:
        try:
            after_feature = text.split('---FEATURE---', 1)[1]
            feature_part, rest = after_feature.split('---SUT-PY---', 1)
            sut_part, steps_part = rest.split('---STEPS-PY---', 1)
            parts['feature'] = feature_part.strip()
            parts['steps'] = steps_part.strip()
        except Exception as exc:
            print(f"Error parsing 3-part sections: {exc}. Falling back to saving full text as feature.")
            parts['feature'] = text
    elif '---FEATURE---' in text and '---STEPS-PY---' in text:
        try:
            after_feature = text.split('---FEATURE---', 1)[1]
            feature_part, steps_part = after_feature.split('---STEPS-PY---', 1)
            parts['feature'] = feature_part.strip()
            parts['steps'] = steps_part.strip()
        except Exception as exc:
            print(f"Error parsing feature+steps sections: {exc}. Falling back to saving full text as feature.")
            parts['feature'] = text
    else:
        print("Expected markers not found in model output — saving full response to feature file.")
        parts['feature'] = text

    # Write feature file
    fdir = os.path.dirname(feature_path)
    if fdir:
        os.makedirs(fdir, exist_ok=True)
    if os.path.exists(feature_path) and not overwrite:
        print(f"{feature_path} exists and overwrite=False — skipping feature write")
    else:
        with open(feature_path, 'w', encoding='utf-8') as f:
            f.write(parts.get('feature', ''))
        print(f"Wrote feature to {feature_path}")

    # Write steps file (we no longer generate SUT files)
    steps_dir = os.path.dirname(steps_path)
    if steps_dir:
        os.makedirs(steps_dir, exist_ok=True)
    if parts.get('steps') is not None:
        if os.path.exists(steps_path) and not overwrite:
            print(f"{steps_path} exists and overwrite=False — skipping steps write")
        else:
            # Validate the generated steps code compiles before writing to avoid runtime IndentationError/SyntaxError
            steps_code = parts['steps']
            try:
                compile(steps_code, steps_path, 'exec')
            except SyntaxError as syn:
                invalid_path = steps_path + '.invalid'
                with open(invalid_path, 'w', encoding='utf-8') as f:
                    f.write(steps_code)
                print(f"SyntaxError in generated steps — not writing to {steps_path}. Saved invalid output to {invalid_path}")
                print(f"SyntaxError: {syn}")
                return

            # Write the validated steps file
            with open(steps_path, 'w', encoding='utf-8') as f:
                f.write(steps_code)
            print(f"Wrote step definitions to {steps_path}")

            # Post-process the generated steps (in-memory) to ensure they navigate to the Login Portal page
            try:
                login_url = "https://webdriveruniversity.com/Login-Portal/index.html"
                steps_text = steps_code

                # Normalize any existing context.page.goto(...) to the intended login URL
                new_text, nsub = re.subn(r"context\.page\.goto\((?:[^)]*)\)", f"context.page.goto(\"{login_url}\")", steps_text)

                if nsub == 0:
                    # If there was no goto, prepend a Given step that navigates to Login Portal.
                    # Avoid duplicating the import if it already exists in the file.
                    if re.search(r"from\s+behave\s+import", steps_text):
                        prepend = (
                            "@given('the user is on the login page')\n"
                            "def step_given_on_login_page(context):\n"
                            f"    context.page.goto('{login_url}')\n\n"
                        )
                    else:
                        prepend = (
                            "from behave import given\n\n"
                            "@given('the user is on the login page')\n"
                            "def step_given_on_login_page(context):\n"
                            f"    context.page.goto('{login_url}')\n\n"
                        )
                    new_text = prepend + steps_text

                # Write the post-processed content back to disk (already validated earlier)
                with open(steps_path, 'w', encoding='utf-8') as sf:
                    sf.write(new_text)
                print(f"Post-processed steps to ensure navigation to Login Portal: {steps_path}")
            except Exception as exc:
                print(f"Warning: failed to post-process steps file: {exc}")


def generate_scenarios(output_path: str, overwrite: bool, extra_text: str | None):
    # Build a prompt that instructs the model to return a FEATURE and fully implemented STEPS-PY.
    # The STEPS-PY section must contain runnable behave step definitions that use Playwright
    # via `context.page` (no placeholders). The model should read the page summary appended
    # by load_prompt and use appropriate selectors. Return exactly the two sections and
    # nothing else.
    instruction = (
        "You will return TWO sections separated by exact markers:\n"
        "---FEATURE---\n"
        "(A concise Gherkin feature describing the login behaviour — keep it short)\n"
        "---STEPS-PY---\n"
        "(A Python module with fully implemented behave step definitions.)\n\n"
        "Important requirements for the STEPS-PY section (these are strict):\n"
        "  1) The file must be valid Python 3.10 code and MUST compile without SyntaxError.\n"
        "  2) Begin the module with imports only, e.g. `from behave import given, when, then`.\n"
        "  3) Each decorator (@given/@when/@then) MUST be immediately followed by a properly indented `def` block.\n"
        "     Do NOT leave any decorator without a function body. Use 4-space indentation.\n"
        "  4) Use unique function names for each step implementation (no duplicate `def` names).\n"
        "  5) Implement each step referenced in the feature. Do NOT emit `pass` placeholders.\n"
        "  6) Use Playwright via `context.page` for navigation, querying, filling, clicking, and dialogs.\n"
        "  7) Do not include any explanatory text, markdown, or code fences — return only raw Python code inside the STEPS-PY section.\n"
        "  8) Keep the module self-contained (helpers are OK) and avoid referencing external files except standard imports.\n"
        "  9) Use selectors informed by the appended page summary (tmp/summary.json) where applicable.\n\n"
        "Return exactly the two markers and their contents and nothing else."
    )

    # Compose the final prompt (base prompt + summary + instruction + any extra_text)
    prompt = load_prompt("login", extra_text=(instruction + "\n\n" + (extra_text or "")))

    # DEBUG: show prompt being sent (for review) — this will include the summary appended by load_prompt
    print("\n=== PROMPT TO OPENAI ===\n")
    print(prompt)
    print("\n=== END PROMPT ===\n")

    # Call OpenAI to generate text containing the two sections (feature + steps)
    response = generate_text(prompt)
    # Parse the response into sections and save; do not print large code blobs to console
    steps_default = os.path.join('features', 'steps', 'login_steps.py')  # Save directly to behave's expected location
    parse_and_save_generated_output(response, output_path, sut_path=None, steps_path=steps_default, overwrite=overwrite)
    print(f"Generated files: feature -> {output_path}, steps -> {steps_default}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate login feature using OpenAI")
    parser.add_argument("--output", "-o", default="features/login.feature", help="Output feature file path")
    # Overwrite by default when no flag is provided; keep flag for explicitness
    parser.add_argument("--overwrite", "-w", action="store_true", default=True, help="Overwrite existing feature file")
    parser.add_argument("--extra", "-e", default=None, help="Extra text to append to the prompt")
    args = parser.parse_args()

    generate_scenarios(args.output, args.overwrite, args.extra)
