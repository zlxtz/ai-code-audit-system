import pickle
import subprocess
import requests

API_KEY = "sk-demo-hardcoded-key-1234567890"

def run_backup(filename):
    subprocess.run("tar -czf backup.tar.gz " + filename, shell=True)

def calculate(expr):
    return eval(expr)

def load_cache(raw):
    return pickle.loads(raw)

def call_internal_api():
    return requests.get("https://internal.example.com/status", verify=False)

def query_user(conn, username):
    sql = "SELECT * FROM users WHERE name = '" + username + "'"
    return conn.execute(sql)
