import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Configuración (Usa variables de entorno para seguridad)
TOKEN_VERIFICACION = os.environ.get('TOKEN_VERIFICACION', 'MI_TOKEN_SECRETO_123')
WHATSAPP_TOKEN = os.environ.get('WHATSAPP_TOKEN')
ID_TELEFONO = os.environ.get('ID_TELEFONO')

@app.route('/webhook', methods=['GET'])
def verificar_webhook():
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    if token == TOKEN_VERIFICACION:
        return challenge
    return "Error de token", 403

@app.route('/webhook', methods=['POST'])
def recibir_mensajes():
    try:
        body = request.get_json()
        entry = body['entry'][0]
        changes = entry['changes'][0]
        value = changes['value']
        
        if 'messages' in value:
            mensaje = value['messages'][0]
            numero = mensaje['from']
            texto_usuario = mensaje['text']['body']
            
            # Responder automáticamente "Hola" + lo que el usuario escribió
            enviar_mensaje_whatsapp(numero, f"Bot activo. Recibí: {texto_usuario}")
            
        return jsonify({"status": "ok"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def enviar_mensaje_whatsapp(numero, texto):
    url = f"https://graph.facebook.com/v18.0/{ID_TELEFONO}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "text": {"body": texto}
    }
    requests.post(url, json=data, headers=headers)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))