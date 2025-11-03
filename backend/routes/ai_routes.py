from flask import Blueprint, request, jsonify, render_template
from ml_models.model import predict_price
from flask_login import login_required
import os
import requests

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/predict', methods=['POST','GET'])
@login_required
def predict():
    if request.method == 'POST':
        data = request.get_json() or request.form
        try:
            res = predict_price(
                area=data.get('area'),
                city=data.get('city'),
                rooms=data.get('rooms'),
                bathrooms=data.get('bathrooms'),
                furnishing=data.get('furnishing'),
                location=data.get('location'),
                tenant_type=data.get('tenant_type'),
                area_type=data.get('area_type'),
                floor=data.get('floor'),
                point_of_contact=data.get('point_of_contact'),
                posted_on=data.get('posted_on'),
            )
            return jsonify(res)
        except Exception as e:
            return jsonify({'status':'error','message': str(e)}), 500
    return render_template('predict.html')

@ai_bp.route('/chat', methods=['GET','POST'])
@login_required
def chat():
    if request.method == 'POST':
        data = request.get_json() or request.form
        user_msg = data.get('message','')
        if not user_msg:
            return jsonify({'status':'error','message':'Empty message'}), 400
        api_key = os.environ.get('GEMINI_API_KEY', 'AIzaSyCoF1H5iA6Wjqcnllg799NVdFJcKBe8K38')
        try:
            payload = {
                'contents': [
                    {
                        'role': 'user',
                        'parts': [
                            {
                                'text': (
                                    'You are a helpful rental assistant. Be concise and practical.\n'
                                    f'Question: {user_msg}'
                                )
                            }
                        ]
                    }
                ]
            }
            # Try a couple of model aliases for portability
            model_candidates = [
                # v1beta endpoints
                'https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent',
                'https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent',
                # v1 endpoints (some regions only expose v1)
                'https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent',
                'https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash-latest:generateContent',
            ]
            last_err = None
            for url in model_candidates:
                resp = requests.post(url, params={'key': api_key}, json=payload, timeout=20)
                if resp.status_code == 404:
                    last_err = '404 Not Found'
                    continue
                try:
                    resp.raise_for_status()
                except Exception as e:
                    last_err = str(e)
                    continue
                data = resp.json()
                text = (
                    data.get('candidates',[{}])[0]
                        .get('content',{})
                        .get('parts',[{}])[0]
                        .get('text','')
                )
                return jsonify({'status':'ok','reply': text})
            # Local lightweight fallback to avoid blocking the UI
            fallback = "I'm unable to reach the AI service right now. For bachelors, typical rents vary by city and size; try comparing 1BHK listings in your preferred area and use the Predict page for an estimate."
            return jsonify({'status':'ok','reply': fallback, 'offline': True, 'error': last_err}), 200
        except Exception as e:
            return jsonify({'status':'error','message': str(e)}), 500
    return render_template('chat.html')
