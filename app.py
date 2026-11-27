from flask import Flask, request, jsonify
import os
import subprocess
from git import Repo
import pandas as pd
import radon.complexity as complexity
from textblob import TextBlob
from pymongo import MongoClient

app = Flask(__name__)

client = MongoClient('mongodb+srv://password:password@cluster0.utezj.mongodb.net/automated_code_review?retryWrites=true&w=majority')
db = client.code_training_data

def is_text_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            f.read()
        return True
    except:
        return False

def load_code_from_commit(repo_path, commit_id):
    repo = Repo(repo_path)
    repo.git.checkout(commit_id)
    code_files = {}
    for root, dirs, files in os.walk(repo_path):
        for file in files:
            if '.git' not in root and (file.endswith('.py') or file.endswith('.java')):
                file_path = os.path.join(root, file)
                if is_text_file(file_path):
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            code_files[file_path] = f.read()
                    except Exception as e:
                        print(f"Error reading {file_path}: {e}")
    return code_files
# testing server deployment
def run_pylint(filepath):
    result = subprocess.run(['pylint', filepath], capture_output=True, text=True)
    output = result.stdout + result.stderr
    lint_warnings = output.count('warning')
    lint_errors = output.count('error')
    return lint_warnings, lint_errors, output

def extract_python_features(code):
    temp_code_path = 'temp_code.py'
    with open(temp_code_path, 'w', encoding='utf-8') as f:
        f.write(code)
    lint_warnings, lint_errors, output = run_pylint(temp_code_path)
    os.remove(temp_code_path)
    try:
        complexity_metrics = complexity.cc_visit(code)
    except SyntaxError as e:
        print(f"Syntax error in code: {e}")
        complexity_metrics = []
    features = {
        'complexity': len(complexity_metrics),
        'lint_warnings': lint_warnings,
        'lint_errors': lint_errors,
        'output': output,
    }
    print(output)
    return features

def find_java():
    where_result = subprocess.run(['where', 'java'], capture_output=True, text=True)
    paths = where_result.stdout.strip().splitlines()
    java_path = next((line for line in paths if line.endswith('.exe')), None)
    if java_path is None:
        raise FileNotFoundError("java.exe not found in PATH.")
    return java_path

def find_javancss():
    where_result = subprocess.run(['where', 'javancss'], capture_output=True, text=True)
    paths = where_result.stdout.strip().splitlines()
    javancss_path = next((line for line in paths if line.endswith('.bat')), None)
    if javancss_path is None:
        raise FileNotFoundError("javancss.bat not found in PATH.")
    return javancss_path

def find_npx():
    where_result = subprocess.run(['where', 'npx'], capture_output=True, text=True)
    paths = where_result.stdout.strip().splitlines()
    npx_path = next((line for line in paths if line.endswith('.cmd')), None)
    if npx_path is None:
        raise FileNotFoundError("npx.cmd not found in PATH.")
    return npx_path

def run_javancss(filepath):
    new_filepath = filepath
    try:
        javancss_path = find_javancss() # for my local
        # javancss_path = '/home/abdulazeezojulari/javancss/javancss-32.53/bin/javancss' # 
        result = subprocess.run([javancss_path, filepath], capture_output=True, text=True, check=True, env=os.environ)
        output = result.stdout + result.stderr
        complexity = 0
        for line in output.splitlines():
            if "Java NCSS:" in line:
                complexity = int(line.split()[-1])
                break
        return complexity
    except FileNotFoundError as e:
        print(f"FileNotFoundError: {e}")
        raise
    except subprocess.CalledProcessError as e:
        print(f"CalledProcessError: {e}")
        print(f"stderr: {e.stderr}")
        raise

def run_checkstyle(filepath):
    java_path = find_java() # for local
    # checkstyle_jar = '/home/abdulazeezojulari/checkstyle-10.16.0-all.jar' 
    # config_file = '/home/abdulazeezojulari/checkstyle/checkstyle-checkstyle-10.17.0/src/main/resources/google_checks.xml' # for deployment
    # result = subprocess.run(['java', '-jar', checkstyle_jar,'-c', config_file, filepath], capture_output=True, text=True) # for deployment
    result = subprocess.run([java_path, '-jar', 'C:/Users/jlrab/Downloads/checkstyle-10.16.0-all.jar', '-c', 'C:/Users/jlrab/checkstyle-checkstyle-10.17.0/src/main/resources/google_checks.xml', filepath], capture_output=True, text=True) # for local
    output = result.stdout + result.stderr
    warnings = output.count('[WARN]')
    errors = output.count('[ERROR]')
    return warnings, errors, output

def extract_java_features(code):
    temp_code_path = 'temp_code.java'
    with open(temp_code_path, 'w', encoding='utf-8') as f:
        f.write(code)
    complexity = run_javancss(os.path.abspath(temp_code_path))
    warnings, errors, output = run_checkstyle(temp_code_path)
    os.remove(temp_code_path)
    features = {
        'complexity': complexity,
        'warnings': warnings,
        'errors': errors,
        'output': output,
    }
    return features

def run_eslint(file_path):
    npx_path = find_npx() # for my local
    # os.environ['PATH'] += os.pathsep + '/home/abdulazeezojulari/nodejs/bin' # for deployment
    # npx_path = "/home/abdulazeezojulari/nodejs/bin/npx" # for deployment
    # result = subprocess.run([
    #     'npx', 'eslint', file_path, '--config', '/home/abdulazeezojulari/eslint.config.js', '--format', 'json'
    # ], capture_output=True, text=True) # for deployment

    result = subprocess.run([
        npx_path, 'eslint', file_path, '--config', 'eslint.config.js', '--format', 'json'
    ], capture_output=True, text=True, env=os.environ) # for my local
    output = result.stdout
    return output

def extract_javaScript_features(code):
    temp_code_path = 'temp_code.js'
    with open(temp_code_path, 'w', encoding='utf-8') as f:
        f.write(code)
    output = run_eslint(temp_code_path)
    os.remove(temp_code_path)
    features = {
        'complexity': 0,
        'warnings': 0,
        'errors': 0,
        'output': output,
    }
    return features

def extract_features_from_code(file_path, code):
    if file_path.endswith('.py'):
        return extract_python_features(code)
    elif file_path.endswith('.java'):
        return extract_java_features(code)
    elif file_path.endswith('.js'):
        return extract_javaScript_features(code)
    else:
        return {}

@app.route('/', methods=['GET'])
def home():
    return "Welcome to my python script made by me abdulazeez ojulari"

@app.route('/analyze_code', methods=['POST'])
def analyze_code():
    content = request.json
    code = content['code']
    file_path = content['file_path']
    if file_path.endswith('.py'):
        features = extract_python_features(code)
        return jsonify(features)
    elif file_path.endswith('.java'):
        features = extract_java_features(code)
        return jsonify(features)
    elif file_path.endswith('.js'):
        print('javascript')
        features = extract_javaScript_features(code)
        return features
    else:
        return {}

@app.route('/analyze_python', methods=['POST'])
def analyze_python():
    content = request.json
    code = content['code']
    features = extract_python_features(code)
    return jsonify(features)


@app.route('/analyze_java', methods=['POST'])
def analyze_java():
    content = request.json
    code = content['code']
    features = extract_java_features(code)
    return jsonify(features)

if __name__ == '__main__':
    app.run(debug=True)
