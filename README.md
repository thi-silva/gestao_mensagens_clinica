# Gestão de Mensagens da Clínica

Aplicação web em **Streamlit** desenvolvida como um **facilitador de respostas já salvas** para agilizar o atendimento da clínica.

A partir da base de mensagens em `mensagens_thais.json`, o sistema permite:
- Buscar rapidamente mensagens por palavra-chave ou categoria;
- Preencher automaticamente campos comuns (como nome do paciente, dia, data e horário);
- Copiar o texto pronto com um clique;
- Adicionar ou remover modelos e baixar o JSON atualizado.

## Como executar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Publicação no Streamlit Community Cloud

1. Acesse [share.streamlit.io](https://share.streamlit.io) e conecte sua conta do GitHub.
2. Selecione o repositório `thi-silva/gestao_mensagens_clinica`.
3. Defina o arquivo principal como `app.py` e clique em **Deploy**.
