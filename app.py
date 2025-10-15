from flask import Flask, render_template, request, jsonify, flash
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
import threading

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# ----------------- CONTADOR VISITAS -----------------
visit_count = 0

# ----------------- CONFIG SMTP (Gmail) -----------------
smtp_server = 'smtp.gmail.com'
smtp_port = 587
smtp_user = 'rhommel1974@gmail.com'
smtp_password = 'tobb mdcg cpyo tkji'

def guardar_mensaje_backup(nombre: str, email: str, mensaje: str):
    """Guarda el mensaje en un archivo como backup"""
    try:
        with open('mensajes_contacto.txt', 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Nombre: {nombre}\n")
            f.write(f"Email: {email}\n")
            f.write(f"Mensaje: {mensaje}\n")
            f.write(f"{'='*60}\n")
    except:
        pass

def enviar_correo_async(nombre, email, mensaje):
    """Función que envía el correo en segundo plano"""
    destinatario = 'rhommel2022@gmx.es'
    
    try:
        # Crear el mensaje de correo electrónico
        message = MIMEMultipart()
        message['From'] = smtp_user
        message['To'] = destinatario
        message['Subject'] = f'Nuevo mensaje de contacto de {nombre}'
        message['Reply-To'] = email
        
        cuerpo = f'Nombre: {nombre}\nEmail: {email}\n\nMensaje:\n{mensaje}'
        message.attach(MIMEText(cuerpo, 'plain'))
        
        # Enviar el correo
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.sendmail(smtp_user, destinatario, message.as_string())
        server.quit()
    except:
        pass  # Si falla, al menos tenemos el backup

def enviar_correo(nombre, email, mensaje):
    """Envia el correo de forma asíncrona para no bloquear la respuesta"""
    # Guardamos backup inmediatamente
    guardar_mensaje_backup(nombre, email, mensaje)
    
    # Enviamos el correo en segundo plano
    thread = threading.Thread(target=enviar_correo_async, args=(nombre, email, mensaje))
    thread.daemon = True
    thread.start()
    
    # Devolvemos True inmediatamente sin esperar
    return True

# ----------------- RUTAS -----------------
@app.route('/', methods=['GET', 'POST'])
def index():
    global visit_count
    visit_count += 1

    if request.method == 'POST':
        nombre  = (request.form.get('nombre')  or '').strip()
        email   = (request.form.get('email')   or '').strip()
        mensaje = (request.form.get('mensaje') or '').strip()

        if not (nombre and email and mensaje):
            flash("Todos los campos son obligatorios.", "danger")
            return render_template("index.html", visits=visit_count)

        if enviar_correo(nombre, email, mensaje):
            return render_template("envio_correcto.html")
        else:
            flash("Error al enviar el mensaje. Inténtalo de nuevo.", "danger")
            return render_template("envio_no_correcto.html")

    return render_template("index.html", visits=visit_count)

@app.route("/get_visits")
def get_visits():
    return jsonify({"visits": visit_count})

@app.route('/servicio1')
def servicio1():
    return render_template('servicio1.html')

@app.route('/servicio2')
def servicio2():
    return render_template('servicio2.html')

@app.route('/servicio3')
def servicio3():
    return render_template('servicio3.html')

if __name__ == "__main__":
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
