import os
import pytest
from flask import json
from app import app
from app import extract_python_features, extract_java_features, extract_javaScript_features, is_text_file

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_extract_python_features(client):
    code = "def hello():\n    print('Hello, world!')\n"
    features = extract_python_features(code)
    assert 'complexity' in features
    assert 'lint_warnings' in features
    assert 'lint_errors' in features

def test_extract_java_features(client):
    code = """
    public class HelloWorld {
        public static void main(String[] args) {
            System.out.println("Hello, world!");
        }
    }
    """
    features = extract_java_features(code)
    assert 'complexity' in features
    assert 'output' in features
    assert 'warnings' in features
    assert 'errors' in features

def test_extract_javaScript_features(client):
    code = "function hello() {\n    console.log('Hello, world!');\n}\n"
    features = extract_javaScript_features(code)
    assert 'complexity' in features
    assert 'output' in features
    assert 'warnings' in features
    assert 'errors' in features

def test_home(client):
    rv = client.get('/')
    assert rv.status_code == 200
    assert b"Welcome to my python script made by me abdulazeez ojulari" in rv.data

def test_analyze_python(client):
    payload = {
        "code": "def hello_world():\n    print('Hello, world!')"
    }
    rv = client.post('/analyze_python', json=payload)
    data = json.loads(rv.data)
    assert rv.status_code == 200
    assert 'complexity' in data
    assert 'lint_warnings' in data
    assert 'lint_errors' in data

def test_analyze_java(client):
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
    rv = client.post('/analyze_java', json=payload)
    data = json.loads(rv.data)
    assert rv.status_code == 200
    assert 'complexity' in data
    assert 'warnings' in data
    assert 'errors' in data

def test_analyze_code_python(client):
    payload = {
        "code": "def hello_world():\n    print('Hello, world!')",
        "file_path": "hello.py"
    }
    rv = client.post('/analyze_code', json=payload)
    data = json.loads(rv.data)
    assert rv.status_code == 200
    assert 'complexity' in data
    assert 'lint_warnings' in data
    assert 'lint_errors' in data

def test_analyze_code_java(client):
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
    rv = client.post('/analyze_code', json=payload)
    data = json.loads(rv.data)
    assert rv.status_code == 200
    assert 'complexity' in data
    assert 'warnings' in data
    assert 'errors' in data

def test_analyze_code_javascript(client):
    payload = {
        "code": "console.log('Hello, world!');",
        "file_path": "hello.js"
    }
    rv = client.post('/analyze_code', json=payload)
    data = json.loads(rv.data)
    assert rv.status_code == 200
    assert 'complexity' in data
    assert 'warnings' in data
    assert 'errors' in data

