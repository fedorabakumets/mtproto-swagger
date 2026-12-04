# Contributing

Use [Discussions](https://github.com/fedorabakumets/mtproto-swagger/discussions) for questions and proposals, and [Issues](https://github.com/fedorabakumets/mtproto-swagger/issues/new) for reproducible bugs. For security reports, see [SECURITY.md](SECURITY.md).

## Check changes locally

1. Install Node.js, npm and Python, then run `npm ci`.
2. Run `python -B -m unittest -q` and `npm run build:pages`.
3. For changes to static pages, localization or sitemap generation, also run `npm run build:pages:full`.
4. In the pull request, include the affected method or UI flow and what you verified.

For API discrepancies, include the method name, TL layer and a minimal example with test data. Remove API hashes, StringSessions, bot tokens and personal data from examples and screenshots.
