# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · **Português** · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Referência interativa do Swagger para o **cliente Telegram API (MTProto)**. Navegue por 783 métodos da camada TL 225, com pesquisa, descrições de parâmetros, esquemas de resposta e erros RPC.

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=pt) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=pt) · [Relatar um problema](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## Como usar

- Abra um método para ver seus tipos de TL, campos obrigatórios, respostas e links para a documentação do Telegram.
- Para executar um método, clique em **Autorizar** e insira seu `api_id`, `api_hash` e um Telethon autorizado `StringSession`. Clique em **Experimentar**, preencha os campos e revise o JSON antes de confirmar.
- A seção **Respostas** mostra o status HTTP, o corpo JSON, os cabeçalhos de resposta e um comando do PowerShell copiável. Os valores TL `long` são retornados como strings decimais para preservar todos os 64 bits.

As credenciais permanecem na memória da aba aberta. Ao confirmar uma chamada, o navegador a envia para o adaptador HTTP, que chama o Telegram através do Telethon. A disponibilidade do método depende da versão do Telethon, tipo de conta e permissões. Este é um projeto independente.

## Execute localmente

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Abra [Swagger em localhost](http://127.0.0.1:8766/?lang=pt). Você pode navegar pela referência sem uma sessão do Telegram. Use `fetch_schema.py` e `fetch_method_docs.py` para atualizar o instantâneo da documentação.

## Fontes

- [Esquema TL do telegrama](https://core.telegram.org/schema)
- [Cliente Telegram API métodos](https://core.telegram.org/methods)
- [Teleton Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
