from turtle import st
from transformers import pipeline

# Carrega pipeline de classificação de sentimentos (simples, adaptado)
@st.cache_resource
def carregar_avaliador_ia():
    return pipeline("sentiment-analysis")

avaliador_ia = carregar_avaliador_ia()

def avaliar_resposta_ia(texto):
    if not texto.strip():
        return "Resposta em branco", "fraca"

    resultado = avaliador_ia(texto[:512])[0]  # Limita o tamanho para evitar erro
    label = resultado["label"]
    score = resultado["score"]

    if label == "POSITIVE" and score > 0.85:
        return "Resposta excelente! Mostrou clareza e confiança.", "boa"
    elif label == "POSITIVE":
        return "Resposta razoável, mas pode melhorar em estrutura ou clareza.", "média"
    else:
        return "Resposta fraca, tente ser mais objetivo e positivo.", "fraca"
