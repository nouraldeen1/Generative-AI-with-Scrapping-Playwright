import os
from dotenv import load_dotenv
import subprocess
import sys


def main():
    # Load environment variables from .env file
    load_dotenv()
    api_key = os.getenv('JSONBIN_API_KEY')
    if not api_key:
        print('Error: JSONBIN_API_KEY not set in .env file.')
        sys.exit(1)
    # Run behave with Allure formatter
    result = subprocess.run([
        'behave',
        '-f', 'allure_behave.formatter:AllureFormatter',
        '-o', 'allure-results'
    ], shell=True)
    if result.returncode != 0:
        print("Test failures detected. Attempting to save failure context as screenshots...")
        # Save API responses as 'screenshots' for failed scenarios
        try:
            from pathlib import Path
            import glob
            import json
            allure_dir = Path('allure-results')
            for json_file in glob.glob(str(allure_dir / '*.json')):
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # If there is a response body in the steps, save it as a .txt 'screenshot'
                for step in data.get('steps', []):
                    if step.get('status') == 'failed' and 'response' in step.get('name', '').lower():
                        # Save the step name and any text as a screenshot
                        screenshot_path = allure_dir / (Path(json_file).stem + '_failure.txt')
                        with open(screenshot_path, 'w', encoding='utf-8') as out:
                            out.write(step.get('name', ''))
                            if 'text' in step:
                                out.write('\n' + step['text'])
        except Exception as e:
            print(f"Could not save failure context: {e}")
    sys.exit(result.returncode)

if __name__ == '__main__':
    main()
