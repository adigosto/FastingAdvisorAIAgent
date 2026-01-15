# Smart Meal & Fasting Advisor 🚀

Autonomni agent za optimizaciju posta i ishrane, baziran na Clean Architecture principima i Sense→Think→Act→Learn ciklusu.

## 📂 Struktura Projekta

- **`app/`**: Web aplikacija
  - **`backend/`**: FastAPI server i API endpoints
  - **`frontend/`**: HTML/JS/CSS korisnički interfejs
- **`src/`**: Jezgro inteligentnog agenta
  - **`application/`**: Servisi, DTO-ovi i agent runners
  - **`domain/`**: Entiteti i poslovna pravila (Rule Engine)
  - **`infrastructure/`**: ML modeli (KNN) i repozitorijumi
  - **`tools/`**: Pomoćne skripte za generisanje i migraciju podataka
- **`data/`**: Podaci korisnika i memorija agenta
  - **`processed/`**: SQLite baza podataka (`memory.db`)
  - **`raw/`**: Originalni JSON unosi i backup-i
- **`models/`**: Sačuvani ML modeli (pickle/onnx)
- **`notebooks/`**: Jupyter notebooks za istraživanje podataka
- **`docs/`**: Dokumentacija arhitekture i dizajna

## 🚀 Kako pokrenuti

### 1. Backend (API Server)
Potreban je Python 3.10+ i instalirane zavisnosti iz `requirements.txt`.

```bash
# Iz korijena projekta
python -m app.backend.main
```

### 2. Frontend (UI)
Otvorite sljedeći fajl u vašem browseru:
`app/frontend/index.html`

## 🧠 Ključne Funkcionalnosti
- **Autonomno Učenje**: Agent prati vaše navike i samostalno retrenira modele.
- **Detekcija Uzoraka**: Analiza povezanosti između treninga, posta i nivoa energije.
- **Personalizovane Preporuke**: Inteligentni savjeti bazirani na vašoj istoriji podataka.

---
*Developed with Advanced Agentic Coding principles.*
