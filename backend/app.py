from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

@app.route('/run_code1', methods=['POST'])
def run_code1():
    # Run the first Python script
    try:
        subprocess.run(['python', 'code1.py'])
        return jsonify({"message": "Code 1 executed successfully!"})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/run_code2', methods=['POST'])
def run_code2():
    # Run the second Python script
    try:
        subprocess.run(['python', 'code2.py'])
        return jsonify({"message": "Code 2 executed successfully!"})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)
