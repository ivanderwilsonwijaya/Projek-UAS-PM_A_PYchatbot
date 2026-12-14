import streamlit as st
import tiktoken
import torch
from huggingface_hub import hf_hub_download
from transformers import GPT2Config, GPT2LMHeadModel

# GANTI dengan repo model kalian di Hugging Face
REPO_ID = "dfdsfeeedff/chatbot"
MODEL_FILE = "MODEL_LLM_CHAT_PYchatbot.h5"

EOT = 50256          # <|endoftext|>
CONTEXT = 1024       # context length GPT-2
MAX_NEW = 200

st.set_page_config(page_title="Chatbot Python", page_icon="🐍")


@st.cache_resource(show_spinner="Memuat model...")
def load_model():
    path = hf_hub_download(REPO_ID, MODEL_FILE)
    model = GPT2LMHeadModel(GPT2Config())  # arsitektur GPT-2 small (124M)
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    model.eval()
    return model, tiktoken.get_encoding("gpt2")


def build_prompt(history, tokenizer):
    """Format HARUS sama persis dengan format_input di notebook."""
    messages = list(history)[-1:]  # model dilatih 1 tanya-1 jawab, pakai pertanyaan terakhir saja
    while True:
        text = ""
        for m in messages:
            if m["role"] == "user":
                text += f"### Instruction:\n{m['content']}\n\n### Response:\n"
            else:
                text += f"{m['content']}\n\n"
        ids = tokenizer.encode(text, allowed_special={"<|endoftext|>"})
        # buang giliran terlama kalau terlalu panjang
        if len(ids) <= CONTEXT - MAX_NEW or len(messages) <= 1:
            return ids[-(CONTEXT - MAX_NEW):]
        messages = messages[2:]


def generate(model, tokenizer, history):
    ids = torch.tensor([build_prompt(history, tokenizer)])
    with torch.no_grad():
        out = model.generate(
            ids,
            attention_mask=torch.ones_like(ids),
            max_new_tokens=MAX_NEW,
            do_sample=False,
            no_repeat_ngram_size=3,
            eos_token_id=EOT,
            pad_token_id=EOT,
        )
    answer = tokenizer.decode(out[0, ids.shape[1]:].tolist())
    answer = answer.split("<|endoftext|>")[0].split("### Instruction:")[0]
    return answer.strip() or "Maaf, saya belum bisa menjawab itu."


st.title("🐍 Chatbot Tanya Jawab Python")
st.caption("GPT-2 yang di-finetune. Jawaban bisa salah, cek ulang kodenya.")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("Hapus percakapan"):
    st.session_state.messages = []

model, tokenizer = load_model()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if question := st.chat_input("Tulis pertanyaan tentang Python..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Menjawab..."):
            answer = generate(model, tokenizer, st.session_state.messages)
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
