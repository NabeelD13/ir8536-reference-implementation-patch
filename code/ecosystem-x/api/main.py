from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/records', methods=['POST'])
def create_record():
    data = request.json
    # Placeholder logic to accept and return the data
    return jsonify({"status": "record received", "data": data}), 201

@app.route('/records/<record_id>', methods=['GET'])
def get_record(record_id):
    # Placeholder logic to retrieve a record
    return jsonify({"record_id": record_id, "data": "example record"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)