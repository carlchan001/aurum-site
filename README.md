# AURUM Consulting website

Static bilingual (English / Traditional Chinese) site, built from plain Python templates and hosted on GitHub Pages.

## Edit and preview

- Copy: `content.py` (`EN` and `ZH` dictionaries)
- Brand, domain, phone, email, licence number, form key: `config.py`
- Styles: `assets/site.css`
- Images: `assets/img/` (WebP, ~50–110 KB each)

```sh
python3 build.py
python3 -m http.server -d _site 8000   # http://localhost:8000
```

Pushing to `main` builds and deploys automatically (`.github/workflows/pages.yml`).

## URLs

| English | Chinese |
|---|---|
| `/` | `/zh/` |
| `/founder/` | `/zh/founder/` |
| `/contact/` | `/zh/contact/` |
| `/privacy/` | `/zh/privacy/` |

Each page declares its translation via `hreflang`, and `sitemap.xml` lists both.

## Contact forms

Forms post to [Web3Forms](https://web3forms.com) when `FORM_ACCESS_KEY` is set in `config.py`.
Without a key, submitting opens WhatsApp with the details pre-filled.

## Licence disclosure

Set `IA_LICENCE_NO` (and `IA_BROKER_COMPANY` if applicable) in `config.py` to show it in the footer.
