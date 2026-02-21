# 💰 BudgetFlow – Gestione Budget Personale

Un mini sito Flask per gestire entrate e uscite per anno e mese, con categorie e sottocategorie.

---

## 🚀 Installazione su PythonAnywhere (passo-passo)

### 1. Carica i file
Vai su **Files** su PythonAnywhere e carica l'intera cartella `budget_app` nella tua home (`/home/TUOUSERNAME/budget_app`).

### 2. Installa Flask (se non presente)
Apri una **Bash console** su PythonAnywhere e scrivi:
```bash
pip3 install --user flask
```

### 3. Crea la Web App
- Vai su **Web** → **Add a new web app**
- Scegli **Manual configuration** → Python 3.10 (o superiore)
- Clicca **Next** fino alla fine

### 4. Configura il file WSGI
- Nella sezione **Web**, clicca sul link al file WSGI (es. `/var/www/tuousername_pythonanywhere_com_wsgi.py`)
- Cancella tutto il contenuto e incolla questo:

```python
import sys
import os

project_home = '/home/TUOUSERNAME/budget_app'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from app import app as application
```

⚠️ **Sostituisci TUOUSERNAME con il tuo username reale!**

### 5. Riavvia la Web App
Clicca **Reload** nella sezione Web.

### 6. Apri il sito!
Vai su `https://TUOUSERNAME.pythonanywhere.com` 🎉

---

## ✨ Funzionalità

| Funzione | Dettaglio |
|---|---|
| 📊 Dashboard mensile | Entrate, uscite, saldo del mese |
| 📅 Vista annuale | Riepilogo mese per mese |
| ➕ Aggiungi movimenti | Con data, importo, categoria, sottocategoria |
| 🏷️ Categorie | Personalizzabili con colori |
| 🔖 Sottocategorie | Raggruppa i movimenti in dettaglio |
| 📈 Grafico | Andamento mensile dell'anno |
| 🗑️ Elimina | Rimuovi movimenti e categorie |

---

## 📁 Struttura file
```
budget_app/
├── app.py              ← Logica Flask principale
├── budget.db           ← Database SQLite (creato automaticamente)
├── requirements.txt    ← Dipendenze
├── wsgi.py             ← Configurazione WSGI
└── templates/
    ├── index.html      ← Dashboard mensile
    ├── annual.html     ← Vista annuale
    └── categories.html ← Gestione categorie
```
