import mysql.connector
import json
import requests
from flask import Flask,render_template,request,redirect,url_for,session,flash

###########---FAZER A LIGAÇÃO Á BASE DE DADOS---###########

def ligar_bd():
    return mysql.connector.connect(
        host="62.28.39.135",
        user="efa0125",
        password="123.Abc",
        database="efa0125_01_vet_clinic"
    )

###########---CRIAÇÂO DA APLICAÇÂO WEB---###########
app=Flask(__name__)
app.secret_key="chave-simples-para-formação"

###########---FAZER A ROTA PARA PÁGINA INICIAL---###########
@app.route("/")
def index():

    return render_template("index.html")

###########---FAZER A ROTA PARA LISTAR CLIENTES---###########
@app.route("/clientes")
def clientes():
    
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)

    cursor.execute("Select id, nome, telefone, email, morada, created_at FROM clientes ORDER BY nome ASC")
    clientes=cursor.fetchall()
    cursor.close()
    cnx.close()
    
    return render_template("clientes.html", clientes=clientes)

###########---FAZER A ROTA PARA ADICIONAR CLIENTES PELO ADMINISTRADOR E STAFF---###########
@app.route("/novoCliente", methods=["GET","POST"])
def novoCliente():
    if request.method == "POST":

        nome= request.form["nome"]
        telefone=request.form["telefone"]
        email=request.form["email"]
        morada=request.form["morada"]
        password=123456
        cnx=ligar_bd()
        cursor = cnx.cursor()
        
            #Verificar se email ja existe
        cursor.execute("SELECT id FROM clientes WHERE email=%s", (email,))
        if cursor.fetchone():
            flash("Esse email já está a ser usado.")
            return redirect("/novoCliente")
            #Inserir cliente
        cursor2=cnx.cursor()
        cursor2.execute(
                "INSERT INTO clientes (nome, telefone, email, morada, created_at) VALUES (%s, %s, %s, %s,NOW())",
                (nome,telefone,email,morada)
            )
            #Atribui o cliente_id crida automaticamente
        cliente_id=cursor2.lastrowid
            #Criar user automaticamente
        cursor2.execute(
                "INSERT INTO users(username,email, password, role, cliente_id) VALUES (%s,%s,%s,%s,%s)",
                (nome,email,password,"cliente",cliente_id)
            )

        cnx.commit()
        flash("Cliente criado com sucesso!")
        flash("Credenciais de acesso criadas com sucesso!")
        try:
            cursor2.close()
        except Exception:
            cursor.close()
            cnx.close()
            
        return redirect("/clientes")
    
    return render_template("criarCliente.html", titulo="Novo Cliente", cliente=None)

###########---FAZER A ROTA PARA EDITAR CLIENTES PELO ADMINISTRADOR E STAFF---###########
@app.route("/editarCliente/<int:id>",methods=["GET","POST"])
def editarCliente(id):

    cnx = ligar_bd()
    cursor=cnx.cursor(dictionary=True)

    if request.method == "POST":
        nome= request.form["nome"]
        telefone=request.form["telefone"]
        email=request.form["email"]
        morada=request.form["morada"]

        
        cursor.execute(
            "UPDATE clientes SET nome=%s, telefone=%s, email=%s, morada=%s WHERE id=%s",
            (nome,telefone,email,morada,id)
        )
        cursor.execute("UPDATE users SET email=%s where cliente_id=%s",(email,id))
        cnx.commit()
        

        cursor.close()
        cnx.close()
        return redirect("/clientes")
    
    cursor.execute(
        "Select id, nome, telefone, email, morada FROM clientes WHERE id=%s",(id,)
    )

    clientes=cursor.fetchone()
    cursor.close()
    cnx.close()

    return render_template("criarCliente.html", titulo="Editar Cliente", clientes=clientes)

###########---FAZER A ROTA PARA APAGAR CLIENTES PELO ADMINISTRADOR ---###########
@app.route("/apagarCliente/<int:id>",methods=["POST"])
def apagarCliente(id):
    
    cnx=ligar_bd()
    cursor=cnx.cursor()

    cursor.execute(
        "DELETE from clientes WHERE id=%s",(id,)
    )

    cnx.commit()
    cursor.close()
    cnx.close()

    return redirect("/clientes")

###########---FAZER A ROTA PARA LISTAR ANIMAIS PELO ADMINISTRADOR E STAFF---###########
@app.route("/animais")
def animais():
    
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)

    cursor.execute("Select animais.id, animais.cliente_id, clientes.nome as nomeCliente, animais.nome, animais.especie, animais.raca, animais.data_nascimento,animais.created_at from clientes inner join animais on clientes.id=animais.cliente_id  ORDER BY nomeCliente ASC")
    animais=cursor.fetchall()
    cursor.close()
    cnx.close()
    
    return render_template("animais.html", animais=animais)

###########---FAZER A ROTA PARA ADICIONAR ANIMAIS PELO ADMINISTRADOR E STAFF---###########
@app.route("/novoAnimal", methods=["GET","POST"])
def novoAnimal():
    if request.method == "POST":

        cliente_id= request.form["cliente_id"]
        nome=request.form["nome"]
        especie=request.form["especie"]
        raca=request.form["raca"]
        data_nascimento=request.form["data_nascimento"]

        cnx=ligar_bd()
        cursor = cnx.cursor()

        cursor.execute(
            "INSERT INTO animais (cliente_id, nome, especie, raca, data_nascimento, created_at) VALUES (%s, %s, %s, %s, %s, NOW())",
            (cliente_id,nome,especie,raca,data_nascimento)
        )

        cnx.commit()

        cursor.close()
        cnx.close()
        
        return redirect("/animais")
    
    # GET: carregar lista de clientes para o <select>
    cnx = ligar_bd()
    cur = cnx.cursor(dictionary=True)
    cur.execute("SELECT id, nome FROM clientes ORDER BY nome ASC")
    clientes = cur.fetchall()
    cur.close()
    cnx.close()
    return render_template("criarAnimal.html", titulo="Novo Animal", animais=None,clientes=clientes)

###########---FAZER A ROTA PARA EDITAR ANIMAIS PELO ADMINISTRADOR E STAFF---###########
@app.route("/editarAnimal/<int:id>",methods=["GET","POST"])
def editarAnimal(id):

    cnx = ligar_bd()
    cursor=cnx.cursor(dictionary=True)

    if request.method == "POST":

        cliente_id= request.form["cliente_id"]
        nome=request.form["nome"]
        especie=request.form["especie"]
        raca=request.form["raca"]
        data_nascimento=request.form["data_nascimento"]

        cursor2=cnx.cursor()
        cursor.execute(
            "UPDATE animais SET  cliente_id=%s, nome=%s, especie=%s, raca=%s, data_nascimento=%s WHERE id=%s",
            (cliente_id,nome,especie,raca,data_nascimento,id)
        )
        cnx.commit()
        cursor2.close()

        cursor.close()
        cnx.close()
        return redirect("/animais")
    
    cursor.execute(
        "Select id, cliente_id, nome, especie, raca, data_nascimento, created_at FROM animais  WHERE id=%s",(id,)
    )

    animais=cursor.fetchone()
   
    cursor.execute("SELECT id, nome FROM clientes")
    clientes = cursor.fetchall()
    cursor.close()
    cnx.close()

    return render_template("criarAnimal.html", titulo="Editar Animal", animais=animais,clientes=clientes)

###########---FAZER A ROTA PARA APAGAR CLIENTES PELO ADMINISTRADOR ---###########
@app.route("/apagarAnimal/<int:id>",methods=["POST"])
def apagarAnimal(id):
    
    cnx=ligar_bd()
    cursor=cnx.cursor()

    cursor.execute(
        "DELETE from animais WHERE id=%s",(id,)
    )

    cnx.commit()
    cursor.close()
    cnx.close()

    return redirect("/animais")

###########---FAZER A ROTA PARA LISTAR CONSULTAS PELO ADMINISTRADOR E STAFF-###########
@app.route("/consultas")
def consultas():
    
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)

    cursor.execute("Select consultas.id,consultas.animal_id,animais.nome as nomeAnimal,consultas.data_hora, consultas.motivo,consultas.notas,consultas.created_at from animais inner join consultas on animais.id=consultas.animal_id ORDER BY consultas.data_hora")
    consultas=cursor.fetchall()
    cursor.close()
    cnx.close()
    
    return render_template("consultas.html", consultas=consultas)

###########---FAZER A ROTA PARA ADICIONAR CONSULTAS PELO ADMINISTRADOR E STAFF---###########
@app.route("/novaConsulta", methods=["GET","POST"])
def novaConsulta():
    if request.method == "POST":

        animal_id= request.form["animal_id"]
        data_hora=request.form["data_hora"]
        motivo=request.form["motivo"]
        notas=request.form["notas"]
        

        cnx=ligar_bd()
        cursor = cnx.cursor()

        cursor.execute(
            "INSERT INTO consultas (animal_id, data_hora, motivo, notas,  created_at) VALUES (%s, %s, %s, %s, NOW())",
            (animal_id,data_hora,motivo,notas)
        )

        cnx.commit()

        cursor.close()
        cnx.close()
        
        return redirect("/consultas")
    
    # GET: carregar lista de animais para o <select>
    cnx = ligar_bd()
    cursor = cnx.cursor(dictionary=True)
    cursor.execute("SELECT id, nome FROM animais ORDER BY nome ASC")
    animais = cursor.fetchall()
    cursor.close()
    cnx.close()
    return render_template("criarConsulta.html", titulo="Nova Consulta", consultas=None,animais=animais)

###########---FAZER A ROTA PARA EDITAR CONSULTAS PELO ADMINISTRADOR E STAFF---###########
@app.route("/editarConsulta/<int:id>",methods=["GET","POST"])
def editarConsulta(id):

    cnx = ligar_bd()
    cursor=cnx.cursor(dictionary=True)

    if request.method == "POST":

        animal_id= request.form["animal_id"]
        data_hora=request.form["data_hora"]
        motivo=request.form["motivo"]
        notas=request.form["notas"]
        

        cursor2=cnx.cursor()
        cursor.execute(
            "UPDATE consultas SET  animal_id=%s, data_hora=%s, motivo=%s, notas=%s WHERE id=%s",
            (animal_id,data_hora,motivo,notas,id)
        )
        cnx.commit()
        cursor2.close()

        cursor.close()
        cnx.close()
        return redirect("/consultas")
    
    cursor.execute(
        "Select id, animal_id, data_hora, motivo, notas, created_at FROM consultas   WHERE id=%s",(id,)
    )

    consultas=cursor.fetchone()
   
    cursor.execute("SELECT id, nome FROM animais")
    animais = cursor.fetchall()
    cursor.close()
    cnx.close()

    return render_template("criarConsulta.html", titulo="Editar Consulta", consultas=consultas,animais=animais)

###########---FAZER A ROTA PARA APAGAR CONSULTAS PELO ADMINISTRADOR ---###########
@app.route("/apagarConsulta/<int:id>",methods=["POST"])
def apagarConsulta(id):
    
    cnx=ligar_bd()
    cursor=cnx.cursor()

    cursor.execute(
        "DELETE from consultas WHERE id=%s",(id,)
    )

    cnx.commit()
    cursor.close()
    cnx.close()

    return redirect("/consultas")

###########---FAZER A ROTA PARA LISTAR USERS PELO ADMINISTRADOR ---###########
@app.route("/users")
def users():
     
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)
    cursor2=cnx.cursor(dictionary=True)
    #Listar os users dos Admin e Staff
    cursor.execute("SELECT id, username,email, password, role,  created_at  FROM users where role='admin' OR role='staff'  ORDER BY role ASC") # Envia a query SQL
    users= cursor.fetchall() # Fetchall traz as linhas todas vindas da query executada
    #Listar os users dos clientes
    cursor2.execute("SELECT id, username,email, password, role, cliente_id, created_at  FROM users where role='cliente'  ORDER BY username ASC")
    clientes=cursor2.fetchall()
    cursor2.close()
    cursor.close()
    cnx.close()

    return render_template("users.html", users=users,clientes=clientes)

###########--- ROTA PARA ADICIONAR USERS ---###########
@app.route("/criarUser", methods=["GET", "POST"])
def novoUser():
    # Se quiser ativar a segurança, descomente estas linhas:
    # if "user_id" not in session or session.get("user_role") != "admin":
    #    return redirect(url_for("login"))

    cnx = ligar_bd()
    
    cursor = cnx.cursor(dictionary=True)

    if request.method == "POST":
        username = request.form["username"]
        email=request.form["email"]
        password = request.form["password"]
        role = request.form["role"]
        cliente_id = request.form["cliente_id"]

        # Se for admin ou staff o cid fica None
        cid = None if cliente_id == "" else cliente_id

        cursor.execute(
            "INSERT INTO users (username,email, password, role, cliente_id) VALUES (%s, %s, %s, %s,%s)",
            (username,email, password, role, cid)
        )
        cnx.commit()
        cursor.close()
        cnx.close()
        return redirect("/users")

    # --- PARTE DO GET (Caminho quando a página carrega) ---
    # Buscamos os clientes para preencher a Combobox
    cursor.execute("SELECT id, nome FROM clientes")
    clientes = cursor.fetchall()
    
    cursor.close()
    cnx.close()
    
    
    return render_template("criarUser.html",titulo="Novo User", clientes=clientes)

###########---FAZER A ROTA PARA EDITAR USERS PELO ADMINISTRADOR ---###########
@app.route("/editarUser/<int:id>", methods=["GET","POST"])
def editarUser(id):

    '''
    if "user_id" not in session:
        return redirect(url_for("login"))
    '''
    cnx = ligar_bd()
    cursor=cnx.cursor(dictionary=True)

    if request.method == "POST":
        username= request.form["username"]
        email=request.form["email"]
        password = request.form["password"]
        role = request.form["role"]
        cliente_id = request.form["cliente_id"]

        cursor2 = cnx.cursor()
        # Se for admin ou staff o cid fica None
        cid = None if cliente_id == "" else cliente_id
        cursor2.execute(
            "UPDATE users SET username=%s,email=%s, password=%s, role=%s,cliente_id=%s WHERE id=%s",
            (username,email,password,role,cid,id)
        )
        cnx.commit()
        cursor2.close()
        cnx.close()
        return redirect("/users")

    cursor.execute(
       "SELECT id, username,email, password, role, cliente_id, created_at  FROM users WHERE id=%s",(id,)
    )
    users = cursor.fetchone()

    # GET: carregar lista de clientes para o <select>
    cursor = cnx.cursor(dictionary=True)
    cursor.execute("SELECT id, nome FROM clientes")
    clientes = cursor.fetchall()

    cursor.close()
    cnx.close()

    return render_template("criarUser.html", titulo="Editar User", users=users,clientes=clientes)

###########---FAZER A ROTA PARA APAGAR USERS PELO ADMINISTRADOR ---###########
@app.route("/apagarUser/<int:id>", methods=["POST"])
def apagarUser(id):
   
   
    
    cnx = ligar_bd()
    
    cursor = cnx.cursor()

    cursor.execute(
         "DELETE from users WHERE id=%s",
            (id,)
    )
    
    cnx.commit()

    cursor.close()
    cnx.close()

    return redirect("/users")

###########---FAZER A ROTA PARA ACEDER A UM LOGIN ---###########
@app.route("/login",methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cnx=ligar_bd()
        cur= cnx.cursor(dictionary=True)

        # Procurar o utilizador na tablea Login
        cur.execute(
            "SELECT id, username,email, password,role FROM users WHERE email = %s",
            (email,)
        )
        user = cur.fetchone()

        cur.close()
        cnx.close()

        # Validar password (texto simples)
        if user and user["password"] == password:
            session["user_id"] = user["id"]
            session["user_role"]= user["role"]
            session["username"]=user["username"]
            session["email"] = user["email"]
            if session["user_role"] == "admin" or session["user_role"] == "staff" :
                return redirect(url_for("listarConsultasDiarias"))
            else:
                return redirect(url_for("index"))
        else:
            flash("Email ou password incorretos!")
            return redirect(url_for("login"))
        
    return render_template("login.html")

###########---FAZER A ROTA PARA FAZER  UM LOGOUT ---###########
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

###########---FAZER A ROTA PARA SEUS DADOS PESSOAIS DO CLIENTE---###########
@app.route("/dadosPessoais")
def dadosPessoais():

    id=session.get("user_id")
    cliente_id=session.get("cliente_id")
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)

    #Encontrar o cliente_id 
    cursor.execute("SELECT cliente_id FROM users WHERE id = %s", (id,))
    resultado=cursor.fetchone()
    cliente_id= resultado['cliente_id'] if resultado else None

    cursor.execute("SELECT nome, telefone, email, morada from clientes WHERE id=%s",(cliente_id,)
                   ) # Envia a query SQL
    clientes= cursor.fetchall() # Fetchall traz as linhas todas vindas da query executada

    cursor.close()
    cnx.close()

    return render_template("dadosPessoais.html", clientes=clientes)
 
###########---FAZER A ROTA PARA LISTAR AS CONSULTAS DO DIA DE HOJE STAFF E ADMIN---###########
@app.route("/listarConsultasDiarias")
def listarConsultasDiarias():
 
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)
    cursor2=cnx.cursor(dictionary=True)
    cursor3=cnx.cursor(dictionary=True)
 
    if session["user_role"]== "admin":
        cursor.execute("Select consultas.data_hora AS data_hora, " \
                    "animais.nome, "\
                    "animais.especie, " \
                    "animais.raca, " \
                    "consultas.motivo AS motivo, " \
                    "consultas.notas AS notas from animais inner join consultas on animais.id=consultas.animal_id where date(consultas.data_hora)= current_date() ORDER BY data_hora ASC")
        consultasHoje=cursor.fetchall()
        
        # Contar quantos clientes estão registados na Clinica
        cursor2.execute("Select count(id) as Total from clientes")
        resultado=cursor2.fetchone()
        quantidadeClientes=resultado['Total'] if resultado else 0
        # Contar quantos animais estao registado na Clinica
        cursor3.execute("Select count(*) as Total from animais")
        resultadoAnimais=cursor3.fetchone()
        quantidadeAnimais=resultadoAnimais['Total'
                                           ]
        cursor.close()
        cursor2.close()
        cursor3.close()
        cnx.close()
        return render_template("listarConsultasDiarias.html", animais=consultasHoje, quantidadeClientes=quantidadeClientes,quantidadeAnimais=quantidadeAnimais)
    else:
        cursor.execute("Select consultas.data_hora AS data_hora, " \
                    "animais.nome, "\
                    "animais.especie, " \
                    "animais.raca, " \
                    "consultas.motivo AS motivo, " \
                    "consultas.notas AS notas from animais inner join consultas on animais.id=consultas.animal_id where date(consultas.data_hora)= current_date() ORDER BY data_hora ASC")
        consultasHoje=cursor.fetchall()
        cursor.close()
        cnx.close()
    
        return render_template("listarConsultasDiarias.html", animais=consultasHoje)
 
###########---FAZER A ROTA PARA DADOS DOS SEUS ANIMAIS DO CLIENTE---###########
@app.route("/dadosAnimais")
def dadosAnimais():

    id=session.get("user_id")
    cliente_id=session.get("cliente_id")
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)

    #Encontrar o cliente_id 
    cursor.execute("SELECT cliente_id FROM users WHERE id = %s", (id,))
    resultado=cursor.fetchone()
    cliente_id= resultado['cliente_id'] if resultado else None

    cursor.execute("SELECT nome, especie, raca, data_nascimento from animais WHERE cliente_id=%s",(cliente_id,)
                   ) # Envia a query SQL
    animais= cursor.fetchall() # Fetchall traz as linhas todas vindas da query executada

    cursor.close()
    cnx.close()

    return render_template("dadosAnimais.html", animais=animais)

###########---FAZER A ROTA PARA CONSULTA DE CLIENTES---###########
@app.route("/consultasDosSeusAnimais")
def consultasDosSeusAnimais():

    id=session.get("user_id")
    cnx=ligar_bd()
    cursor = cnx.cursor(dictionary=True)

    #Encontrar o cliente_id 
    cursor.execute("SELECT cliente_id FROM users WHERE id = %s", (id,))
    resultado=cursor.fetchone()
    cliente_id= resultado['cliente_id'] if resultado else None

    if cliente_id:
        cursor.execute("SELECT animais.nome as nome, consultas.data_hora, consultas.motivo, consultas.notas FROM animais INNER JOIN consultas ON animais.id = consultas.animal_id  WHERE animais.cliente_id = %s ORDER BY consultas.data_hora ASC",(cliente_id,))
        consultas = cursor.fetchall()
        cursor.close()
        cnx.close()
    
    return render_template("consultasDosSeusAnimais.html", consultas=consultas)

###########---FAZER A ROTA PARA O CLIENTE AlTERAR A PASSWORD---###########
@app.route("/mudarPassword",methods=["GET","POST"])
def mudarPassword():
    #Encontrar o id do user do momento
    userID=session.get("user_id")
    if request.method == "POST":

        password=request.form["passwordAntiga"]
        passwordNova=request.form["passwordNova"]
        passwordNovaRepeticao=request.form["passwordNovaRepeticao"]

        
        cnx=ligar_bd()
        cursor=cnx.cursor(dictionary=True)

        #Encontrar qual é a password atual do cliente
        cursor.execute("Select password from users where id=%s ",(userID,))
        resultado=cursor.fetchone()

        #Guardar a password Atual do cliente
        passwordAntiga=resultado['password'] if resultado else None

        #Comparar se a password que o cliente quer alterar é a mesma que esta na Base de Dados
        if password == passwordAntiga:

            if password==passwordNova:
                flash("Password Não Pode Ser Repetida!")
            else:

                # Comparar se a a nova pass é igual a pass inserida novamente
                if passwordNova == passwordNovaRepeticao:
                    cursor.execute("UPDATE users SET password=%s where id=%s ",(passwordNova,userID))
                    cnx.commit()
                    cursor.close()
                    cnx.close()
                    flash("Passord Mudada com Sucesso!")
                    return redirect("/dadosPessoais")
                else:
                    flash("Passwords Incompativeis! ")
                    return redirect("/mudarPassword")
            
        else:
            flash("Password Atual Incorreta!")
            return redirect ("/mudarPassword")
    
    return render_template("mudarPassword.html", titulo="Editar Password")

app.run(debug=True)
        