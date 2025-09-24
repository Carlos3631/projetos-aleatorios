import sqlite3
import random
import streamlit as st
from transformers import pipeline

# Carrega pipeline de classificação de sentimentos
@st.cache_resource
def carregar_avaliador_ia():
    return pipeline("sentiment-analysis")

avaliador_ia = carregar_avaliador_ia()

def avaliar_resposta_ia(texto):
    if not texto.strip():
        return "Resposta em branco", "fraca"

    resultado = avaliador_ia(texto[:512])[0]
    label = resultado["label"]
    score = resultado["score"]

    if label == "POSITIVE" and score > 0.85:
        return "Resposta excelente! Mostrou clareza e confiança.", "boa"
    elif label == "POSITIVE":
        return "Resposta razoável, mas pode melhorar em estrutura ou clareza.", "média"
    else:
        return "Resposta fraca, tente ser mais objetivo e positivo.", "fraca"

# Banco de dados
def iniciar_banco():
    conn = sqlite3.connect("entrevista_ai.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            idade INTEGER NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS respostas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            pergunta TEXT,
            resposta TEXT,
            feedback TEXT,
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id)
        )
    ''')
    conn.commit()
    conn.close()

def cadastrar_usuario(nome, idade):
    conn = sqlite3.connect("entrevista_ai.db")
    c = conn.cursor()
    c.execute("INSERT INTO usuarios (nome, idade) VALUES (?, ?)", (nome, idade))
    usuario_id = c.lastrowid
    conn.commit()
    conn.close()
    return usuario_id

def salvar_resposta(usuario_id, pergunta, resposta, feedback):
    conn = sqlite3.connect("entrevista_ai.db")
    c = conn.cursor()
    c.execute("INSERT INTO respostas (usuario_id, pergunta, resposta, feedback) VALUES (?, ?, ?, ?)",
              (usuario_id, pergunta, resposta, feedback))
    conn.commit()
    conn.close()

# Perguntas e dicas
perguntas = [
    "Fale sobre você.",
    "Por que você quer trabalhar aqui?",
    "Quais são seus pontos fortes?",
    "Quais são seus pontos fracos?",
    "Onde você se vê em 5 anos?",
    "Conte sobre um desafio que você superou."
]

dicas = [
    "Pesquise sobre a empresa antes da entrevista.",
    "Pratique suas respostas em voz alta.",
    "Vista-se de forma apropriada para o cargo.",
    "Demonstre confiança, mas sem arrogância.",
    "Seja honesto sobre suas experiências."
]

# App Streamlit
def main():
    st.title("🤖 Simulador de Entrevistas com IA")
    iniciar_banco()

    with st.form("cadastro"):
        nome = st.text_input("Digite seu nome")
        idade = st.number_input("Digite sua idade", min_value=14, max_value=100)
        iniciar = st.form_submit_button("Iniciar entrevista")

    if iniciar and nome and idade:
        usuario_id = cadastrar_usuario(nome, idade)
        st.success(f"Bem-vindo(a), {nome}! Vamos começar sua entrevista.")

        perguntas_selecionadas = random.sample(perguntas, 3)
        respostas = []

        for i, pergunta in enumerate(perguntas_selecionadas):
            st.subheader(f"Pergunta {i+1}")
            st.write(pergunta)
            resposta = st.text_area(f"Sua resposta para: '{pergunta}'", key=f"resposta_{i}")
            respostas.append((pergunta, resposta))

        if st.button("Enviar respostas"):
            for pergunta, resposta in respostas:
                feedback, qualidade = avaliar_resposta_ia(resposta)
                salvar_resposta(usuario_id, pergunta, resposta, feedback)

                st.markdown(f"**Feedback para:** _{pergunta}_")
                st.info(feedback)
                st.write(f"🧠 Avaliação da IA: **{qualidade.upper()}**")

            st.success("Entrevista finalizada!")
            st.markdown(f"**💡 Dica final:** {random.choice(dicas)}")

if __name__ == "__main__":
    main()
