import requests

BASE_URL = 'http://abdulazeezojulari.pythonanywhere.com'

def test_home():
    response = requests.get(BASE_URL + '/')
    assert response.status_code == 200
    assert "Welcome to my python script made by me abdulazeez ojulari" in response.text

def test_analyze_python():
    payload = {
        "code": "def hello_world():\n    print('Hello, world!')"
    }
    response = requests.post(BASE_URL + '/analyze_python', json=payload)
    data = response.json()
    assert response.status_code == 200
    assert 'complexity' in data
    assert 'lint_warnings' in data
    assert 'lint_errors' in data

def test_analyze_java():
    payload = {
        "code": """package org.afripay.afripay.utils;

        public class ConstantStringValues {

            public static final String TERMINAL_CACHE = "terminalCache";
            public static final String RATE_LIMITER_CACHE = "rateLimiterCache";
            public static final String DATA_SAVED = "data saved successfully";
            public static final String OBJECT_NOT_FOUND = "no object with the key serial number";
            public static final String CANNOT_UPDATE_TERMINAL = "sorry you can't update the terminal health at the moment!";
            
        }"""
    }
    response = requests.post(BASE_URL + '/analyze_java', json=payload)
    print(response)
    data = response.json()
    assert response.status_code == 200
    assert 'complexity' in data
    assert 'warnings' in data
    assert 'errors' in data

def test_analyze_code_python():
    payload = {
        "code": "def hello_world():\n    print('Hello, world!')",
        "file_path": "hello.py"
    }
    response = requests.post(BASE_URL + '/analyze_code', json=payload)
    data = response.json()
    assert response.status_code == 200
    assert 'complexity' in data
    assert 'lint_warnings' in data
    assert 'lint_errors' in data

def test_analyze_code_java():
    payload = {
        "code": """package org.afripay.afripay.utils;

        public class ConstantStringValues {

            public static final String TERMINAL_CACHE = "terminalCache";
            public static final String RATE_LIMITER_CACHE = "rateLimiterCache";
            public static final String DATA_SAVED = "data saved successfully";
            public static final String OBJECT_NOT_FOUND = "no object with the key serial number";
            public static final String CANNOT_UPDATE_TERMINAL = "sorry you can't update the terminal health at the moment!";
            
        }""",
        "file_path": "HelloWorld.java"
    }
    response = requests.post(BASE_URL + '/analyze_code', json=payload)
    data = response.json()
    assert response.status_code == 200
    assert 'complexity' in data
    assert 'warnings' in data
    assert 'errors' in data

def test_analyze_code_javascript():
    payload = {
        "code": "console.log('Hello, world!');",
        "file_path": "hello.js"
    }
    response = requests.post(BASE_URL + '/analyze_code', json=payload)
    data = response.json()
    assert response.status_code == 200
    assert 'complexity' in data
    assert 'warnings' in data
    assert 'errors' in data

if __name__ == "__main__":
    test_home()
    test_analyze_python()
    test_analyze_java()
    test_analyze_code_python()
    test_analyze_code_java()
    test_analyze_code_javascript()
    print("All tests passed.")
