from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3
import hashlib
import os
from flask_cors import CORS  # mantém CORS para front-end

app = Flask(__name__)

# Usa SECRET_KEY da variável de ambiente se disponível (mais seguro em produção),
# senão usa a chave definida (mesma ideia de antes).
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'sua_chave_secreta_aqui')

# Caminho absoluto para o banco (evita problemas dependendo de onde o app é executado)
app.config['DATABASE'] = os.path.join(os.getcwd(), 'usuarios.db')

CORS(app)  # permite requisições do frontend

# Criar banco de dados (mantive a mesma estrutura e o usuário de exemplo)
def criar_banco():
    try:
        with sqlite3.connect(app.config['DATABASE']) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    senha_hash TEXT NOT NULL,
                    nome TEXT NOT NULL
                )
            ''')

            # Inserir usuário de exemplo se não existir
            senha_hash = hashlib.sha256("senha123".encode()).hexdigest()
            try:
                cursor.execute(
                    'INSERT INTO usuarios (email, senha_hash, nome) VALUES (?, ?, ?)',
                    ('usuario@exemplo.com', senha_hash, 'João Silva')
                )
                print("✅ Usuário de exemplo criado: usuario@exemplo.com / senha123")
            except sqlite3.IntegrityError:
                print("ℹ️ Usuário de exemplo já existe")

            conn.commit()
    except Exception as e:
        print(f"❌ Erro ao criar/verificar banco: {e}")
    else:
        print("✅ Banco de dados criado/verificado")

# Verificar credenciais (mesma lógica de hash e consulta)
def verificar_login(email, senha):
    try:
        senha_hash = hashlib.sha256(senha.encode()).hexdigest()
        with sqlite3.connect(app.config['DATABASE']) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM usuarios WHERE email = ? AND senha_hash = ?',
                (email, senha_hash)
            )
            usuario = cursor.fetchone()
    except Exception as e:
        print(f"❌ Erro ao verificar login: {e}")
        return False

    if usuario:
        print(f"✅ Login bem-sucedido para: {email}")
        return True

    print(f"❌ Login falhou para: {email}")
    return False

@app.route('/')
def index():
    print("🔗 Página inicial acessada")
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        print(f"📨 Dados recebidos: {data}")

        email = data.get('email')
        senha = data.get('senha')

        if not email or not senha:
            return jsonify({'success': False, 'message': 'E-mail e senha são obrigatórios!'})

        if verificar_login(email, senha):
            session['usuario'] = email
            return jsonify({'success': True, 'message': 'Login bem-sucedido!'})
        else:
            return jsonify({'success': False, 'message': 'E-mail ou senha incorretos!'})

    except Exception as e:
        print(f"❌ Erro no servidor: {str(e)}")
        return jsonify({'success': False, 'message': f'Erro no servidor: {str(e)}'})

@app.route('/dashboard')
def dashboard():
    if 'usuario' in session:
        return f'''
        <html>
            <head>
                <title>Dashboard</title>
                <style>
                    body {{
                        background: linear-gradient(135deg, #8A05BE 0%, #3D0074 100%);
                        color: white;
                        padding: 50px;
                        text-align: center;
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    }}
                    .container {{
                        background: rgba(255, 255, 255, 0.1);
                        padding: 40px;
                        border-radius: 20px;
                        backdrop-filter: blur(10px);
                        max-width: 500px;
                        margin: 0 auto;
                    }}
                    a {{
                        color: white;
                        text-decoration: underline;
                        margin-top: 20px;
                        display: inline-block;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🎉 Bem-vindo ao Dashboard!</h1>
                    <p>Usuário: {session['usuario']}</p>
                    <a href="/logout">Sair</a>
                </div>
            </body>
        </html>
        '''
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('usuario', None)
    return redirect('/')

@app.route('/test')
def test():
    return jsonify({'status': 'OK', 'message': 'Servidor funcionando!'})

if __name__ == '__main__':
    print("🚀 Iniciando servidor Flask...")
    criar_banco()
    # Mantive debug True e host/port iguais para não alterar comportamento
    app.run(debug=True, host='127.0.0.1', port=5000)


