import os
import requests
from flask import Flask, request, jsonify, url_for
from flask_cors import CORS

app = Flask(__name__)
CORS(app) 

@app.route('/generate', methods=['POST'])
def generate_broadcast():
    try:
        data = request.json
        user_text = data.get("text")
        
        if not user_text:
            return jsonify({"error": "No text provided"}), 400

        # ==========================================
        # 1. GEMINI AI: Rewrite text into 1920s script
        # ==========================================
        print("1. Rewriting text into 1920s style using Gemini API...")
        gemini_api_key = "AIzaSyCIlk9LqnYQ47Kz9tJr1Ior4qK-sBpoX28"
        
        prompt = f"Rewrite this modern news into a sensational, fast-paced 1920s radio news broadcast script. Keep it under 4 sentences. Use vintage vocabulary. Modern news: {user_text}"
        gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_api_key}"
        gemini_payload = {"contents": [{"parts": [{"text": prompt}]}]}
        
        gemini_response = requests.post(gemini_url, json=gemini_payload).json()
        
        if 'error' in gemini_response:
            return jsonify({"error": f"Gemini Error: {gemini_response['error'].get('message')}"}), 500
            
        vintage_script = gemini_response['candidates'][0]['content']['parts'][0]['text']
        
        # ==========================================
        # 2. MURF AI: Generate the 1920s Voice
        # ==========================================
        print("2. Generating voice with Murf AI...")
        murf_api_key = "ap2_5019c3a4-4cfd-4aad-b83c-8e13452feea8"
        
        murf_url = "https://api.murf.ai/v1/speech/generate" 
        murf_headers = {"Content-Type": "application/json", "api-key": murf_api_key}
        murf_payload = {
            "voiceId": "en-US-marcus", 
            "text": vintage_script,
            "style": "Promo",
            "format": "MP3"
        }
        
        murf_response = requests.post(murf_url, json=murf_payload, headers=murf_headers).json()
        
        if 'error' in murf_response:
             return jsonify({"error": f"Murf Error: {murf_response['error']}"}), 500
             
        raw_audio_url = murf_response.get("audioFile") 
        audio_data = requests.get(raw_audio_url).content
        
        # ==========================================
        # 3. SAVE AUDIO TO STATIC FOLDER
        # ==========================================
        print("3. Saving audio...")
        final_audio_filename = "final_broadcast.mp3"
        final_audio_path = os.path.join("static", final_audio_filename)
        
        os.makedirs("static", exist_ok=True)
        with open(final_audio_path, "wb") as f:
            f.write(audio_data)

        # ==========================================
        # 4. STABILITY AI: Generate Vintage Newspaper
        # ==========================================
        print("4. Generating vintage newspaper image with Stability AI...")
        stability_api_key = "sk-ZCs3JfTC9LoCOBv74K6nmR7ipWMUy2T8VYWeGI1MKG19ybsG"
        
        stability_url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
        stability_headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {stability_api_key}",
        }
        stability_payload = {
            "steps": 30,
            "width": 1024,
            "height": 1024,
            "cfg_scale": 7,
            "samples": 1,
            "text_prompts": [
                {
                   "text": f"A genuine 1920s vintage sepia photograph capturing this exact moment: {user_text}. Authentic historical photography, film grain, rough texture, highly detailed. NO text, NO words, NO letters, NO watermarks.", 
                    "weight": 1
                }
            ],
        }
        
        stability_response = requests.post(stability_url, headers=stability_headers, json=stability_payload).json()
        
        if 'artifacts' not in stability_response:
             return jsonify({"error": f"Stability API Error: {stability_response.get('message', 'Unknown error')}"}), 500
             
        # Extract the Base64 image text
        base64_image = stability_response["artifacts"][0]["base64"]
        
        # Format it so HTML can read it directly
        vintage_image_url = f"data:image/png;base64,{base64_image}"

        # ==========================================
        # 5. SEND TO FRONTEND
        # ==========================================
        print("Done! Sending back to frontend.")
        local_audio_url = request.host_url + url_for('static', filename=final_audio_filename)
        
        return jsonify({
            "audio_url": local_audio_url,
            "image_url": vintage_image_url
        })

    except Exception as e:
        print(f"Server Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
