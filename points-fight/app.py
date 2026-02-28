from flask import Flask, render_template_string, request, jsonify
import json, os
from datetime import datetime

app = Flask(__name__)
DATA_FILE = 'data.json'

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"admins": [], "banned": [], "logs": []}
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_log(action, details):
    data = load_data()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data["logs"].insert(0, {"action": action, "details": details, "time": now})
    data["logs"] = data["logs"][:100]
    save_data(data)

HTML = open('index.html', 'r', encoding='utf-8').read()

@app.route('/')
def index():
    return HTML

@app.route('/api/data')
def get_data():
    return jsonify(load_data())

@app.route('/api/admin/add', methods=['POST'])
def add_admin():
    b = request.json
    if not b.get('name') or not b.get('discord'):
        return jsonify({'ok': False, 'msg': 'Missing fields'}), 400
    d = load_data()
    d['admins'].append({'name': b['name'], 'discord': b['discord'], 'points': int(b.get('points', 0))})
    save_data(d)
    add_log('ADD', f"Admin \"{b['name']}\" ({b['discord']}) added with {b.get('points',0)} pts")
    return jsonify({'ok': True})

@app.route('/api/admin/remove', methods=['POST'])
def remove_admin():
    d = load_data()
    i = request.json.get('index', -1)
    if i < 0 or i >= len(d['admins']): return jsonify({'ok': False}), 400
    name = d['admins'][i]['name']
    d['admins'].pop(i)
    save_data(d)
    add_log('REMOVE', f"Admin \"{name}\" was removed")
    return jsonify({'ok': True})

@app.route('/api/admin/points', methods=['POST'])
def update_points():
    d = load_data()
    i = request.json.get('index', -1)
    pts = int(request.json.get('points', 0))
    if i < 0 or i >= len(d['admins']): return jsonify({'ok': False}), 400
    d['admins'][i]['points'] += pts
    name = d['admins'][i]['name']
    save_data(d)
    add_log('POINTS', f"+{pts} pts added to \"{name}\" → Total: {d['admins'][i]['points']}")
    return jsonify({'ok': True})

@app.route('/api/ban/add', methods=['POST'])
def add_ban():
    b = request.json
    if not b.get('discord') or not b.get('reason') or not b.get('duration'):
        return jsonify({'ok': False}), 400
    d = load_data()
    d['banned'].append({
        'discord': b['discord'],
        'reason': b['reason'],
        'duration': b['duration'],
        'evidence': b.get('evidence', ''),
        'date': datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    save_data(d)
    add_log('BAN', f"\"{b['discord']}\" banned ({b['duration']}) — {b['reason']}")
    return jsonify({'ok': True})

@app.route('/api/ban/remove', methods=['POST'])
def remove_ban():
    d = load_data()
    i = request.json.get('index', -1)
    if i < 0 or i >= len(d['banned']): return jsonify({'ok': False}), 400
    discord = d['banned'][i]['discord']
    d['banned'].pop(i)
    save_data(d)
    add_log('UNBAN', f"\"{discord}\" was unbanned")
    return jsonify({'ok': True})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
