import os
from dotenv import load_dotenv
import subprocess
import sys
from pathlib import Path
import glob
import json
import base64
import argparse

# Helper to create a placeholder image (PNG)
def create_placeholder_image(path):
    # 1x1 transparent PNG
    png_base64 = (
        b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII='
    )
    with open(path, 'wb') as f:
        f.write(base64.b64decode(png_base64))


def run_behave_tests(tag_to_run):
    """Runs behave tests with Allure formatter and handles failures."""
    load_dotenv()
    api_key = os.getenv("JSONBIN_API_KEY")
    if not api_key:
        print("Error: JSONBIN_API_KEY not found in .env file.")
        sys.exit(1)

    allure_results_dir = "allure-results"
    if not os.path.exists(allure_results_dir):
        os.makedirs(allure_results_dir)

    # Base behave command
    behave_command = [
        "behave",
        "-f", "allure_behave.formatter:AllureFormatter",
        "-o", allure_results_dir,
        "--no-capture"
    ]

    # If a specific tag is provided (and it's not 'all'), add it to the command
    if tag_to_run and tag_to_run.lower() != 'all':
        print(f"--- Running tests with tag: {tag_to_run} ---")
        behave_command.extend(["--tags", tag_to_run])
    else:
        print("--- Running all tests (no specific tag) ---")

    # Run behave as a subprocess
    result = subprocess.run(behave_command, capture_output=True, text=True)
    if result.returncode != 0:
        print("Test failures detected. Attaching placeholder screenshots...")
        try:
            allure_dir = Path('allure-results')
            for json_file in glob.glob(str(allure_dir / '*.json')):
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # Attach a placeholder image for each failed step
                updated = False
                for step in data.get('steps', []):
                    if step.get('status') == 'failed':
                        # Create a placeholder image
                        img_path = allure_dir / (Path(json_file).stem + '_failure.png')
                        create_placeholder_image(img_path)
                        # Attach to step
                        if 'attachments' not in step:
                            step['attachments'] = []
                        step['attachments'].append({
                            'name': 'screenshot',
                            'source': str(img_path.name),
                            'type': 'image/png'
                        })
                        updated = True
                if updated:
                    with open(json_file, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Could not attach placeholder screenshots: {e}")
    # Always exit with 0 to allow Jenkins to proceed to the reporting stage.
    # The Allure plugin will determine the build status (e.g., "Unstable")
    # based on the test results.
    sys.exit(0)

if __name__ == "__main__":
    # --- Argument Parsing ---
    parser = argparse.ArgumentParser(description="Run Behave tests with Allure reporting and optional tags.")
    parser.add_argument(
        '--tag',
        type=str,
        default='all',
        help='The Behave tag to run (e.g., @tag1, @tag2). Default is "all".'
    )
    args = parser.parse_args()

    run_behave_tests(args.tag)
