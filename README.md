# ScamShield AI

SMS scam detector. FastAPI + scikit-learn backend, HTML/CSS/JS frontend.

## Run it (VS Code or Cursor terminal)

Windows (PowerShell)

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python run.py

Mac / Linux

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python run.py

Open http://127.0.0.1:8000. The first run trains the model (a few seconds). Ctrl+C stops it.

## Folders

    frontend/   index.html, style.css, app.js   (the UI)
    backend/    main.py                         (API: /api/scan, /api/metrics)
                normalizer.py                   (undoes C0ngr@ts-style disguises)
                train.py                        (TF-IDF + logistic regression)
                india_data.py                   (synthetic Indian SMS templates)
                data/sms.tsv                    (UCI SMS Spam Collection, CC BY 4.0)
    run.py      starts everything

To retrain: python -m backend.train
https://scamshield-ai-3of2.onrender.com/
