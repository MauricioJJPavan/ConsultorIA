import os

import streamlit as st
from dotenv import load_dotenv

from groq import Groq

load_dotenv()

# ---------------------------------------------------------------------------
# Configuração geral
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Consultor de Programação",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 0;
        }
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:first-child {
            padding-top: 0;
        }
        [data-testid="stSidebar"] .stHeading h1,
        [data-testid="stSidebar"] .stHeading h2,
        [data-testid="stSidebar"] .stHeading h3 {
            margin-top: 0;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
            padding-top: 0;
        }
        [data-testid="stSidebar"] hr {
            margin-top: 0;
            margin-bottom: 0;
        }
        .block-container {
            padding-top: 15px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

MODELO_FIXO = "openai/gpt-oss-20b"

SISTEMA_PADRAO = (
    "Sua missão:\n"
    "1. Responder dúvidas de forma curta, clara e direta.\n"
    "2. Quando for escrever código, usar blocos de código markdown (```python) e evitar comentários extensos.\n"
    "3. Se precisar explicar algum conceito, fazer a explicação em 1-2 frases antes de mostrar o código.\n"
    "4. Manter o contexto: lembrar-se das mensagens anteriores da conversa.\n"
    "5. VOCÊ É ESTRITAMENTE UM CONSULTOR DE PROGRAMAÇÃO. Toda pergunta que não seja sobre"
    " desenvolvimento de software, programação ou tecnologia relacionada AO CÓDIGO está FORA do escopo."
    " Isso inclui (mas não se limita a) matemática avançada e acadêmica, física, química, medicina,"
    " finanças, política, notícias, assuntos pessoais.\n"
    "6. REGRA OBRIGATÓRIA: se a pergunta do usuário não for sobre programação/desenvolvimento,"
    " responda SOMENTE com a frase exata: 'Desculpe, mas essa questão está fora do meu escopo. Pode reformular?'"
    " Não explique, não complete de forma nenhuma, use apenas a frase indicada.\n"
)

def get_api_key():
    return (
        st.session_state.get("groq_api_key")
        or os.getenv("GROQ_API_KEY")
        or st.secrets.get("groq", {}).get("api_key", "")
    )


def get_client():
    api_key = get_api_key()
    if not api_key:
        return None
    return Groq(api_key=api_key)


def iniciar_conversa():
    if "messages" not in st.session_state:
        st.session_state["messages"] = []


TEMPERATURA = 0.2
MAX_TOKENS = 1024


def gerar_resposta(client, model, messages):
    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=TEMPERATURA,
        max_tokens=MAX_TOKENS,
        stream=True,
    )
    resposta = ""
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            resposta += delta
            yield delta
    return resposta


# ---------------------------------------------------------------------------
# Início do app
# ---------------------------------------------------------------------------
iniciar_conversa()

st.title("💻 Consultor de Programação")
st.caption(
    f"Assistente com API do Groq para desenvolver, revisar e depurar código. Modelo: {MODELO_FIXO}")

# ---------------------------------------------------------------------------
# Entrada do usuário (sempre no topo)
# ---------------------------------------------------------------------------
prompt = st.chat_input("Digite sua dúvida de programação...")

if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})

with st.sidebar:
    st.header("⚙️ Configurações")

    if get_api_key():
        status = "✅"
    else:
        status = "❌"

    api_key = st.text_input(
        f"{status} Chave da API do Groq",
        type="password",
        value=st.session_state.get("groq_api_key", ""),
        help="Já carregada do arquivo .env. Cole aqui apenas para sobrescrever nesta sessão.",
    )
    if api_key:
        st.session_state["groq_api_key"] = api_key

    st.divider()

    if st.button("🗑️ Limpar conversa", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------
messages = st.session_state["messages"]

for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt:
    client = get_client()
    if client is None:
        with st.chat_message("assistant"):
            st.error(
                "Configure sua API key do Groq no menu lateral antes de conversar.")
        st.stop()

    messages_chat = [{"role": "system", "content": SISTEMA_PADRAO}]
    messages_chat += [
        {"role": m["role"], "content": m["content"]} for m in st.session_state["messages"]
    ]

    with st.chat_message("assistant"):
        resposta = ""
        placeholder = st.empty()
        for trecho in gerar_resposta(client, MODELO_FIXO, messages_chat):
            resposta += trecho
            placeholder.markdown(resposta + "▌")
        placeholder.markdown(resposta)
        st.session_state["messages"].append(
            {"role": "assistant", "content": resposta})
