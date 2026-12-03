# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · **Français** · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Référence Interactive Swagger pour le **Client Telegram API (MTProto)**. Parcourez 783 méthodes de la couche TL 225, avec recherche, descriptions de paramètres, schémas de réponse et RPC erreurs.

[Ouvrir Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=fr) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=fr) · [Signaler un problème](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## Comment utiliser

- Ouvrez une méthode pour voir ses types TL, ses champs obligatoires, ses réponses et ses liens vers la documentation de Telegram.
- Pour exécuter une méthode, cliquez sur **Autoriser** et entrez votre `api_id`, `api_hash` et un Téléthon autorisé `StringSession`. Cliquez sur **Essayer**, remplissez les champs et consultez le JSON avant de confirmer.
- La section **Réponses** affiche le statut HTTP, le corps JSON, les en-têtes de réponse et une commande PowerShell copiable. Les valeurs TL `long` sont renvoyées sous forme de chaînes décimales pour préserver les 64 bits.

Les informations d'identification restent dans la mémoire de l'onglet ouvert. Lorsque vous confirmez un appel, le navigateur l'envoie à l'adaptateur HTTP, qui appelle Telegram via Telethon. La disponibilité de la méthode dépend de la version du Téléthon, du type de compte et des autorisations. Il s'agit d'un projet indépendant.

## Exécuter localement

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Ouvrez [Swagger sur localhost](http://127.0.0.1:8766/?lang=fr). Vous pouvez parcourir la référence sans session Telegram. Utilisez `fetch_schema.py` et `fetch_method_docs.py` pour mettre à jour l'instantané de la documentation.

##Sources

- [Schéma Telegram TL](https://core.telegram.org/schema)
- [Client Telegram API méthodes](https://core.telegram.org/methods)
- [Téléthon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
