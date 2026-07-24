# Deploy MemoryMate with ngrok

## 1. Install

```powershell
python -m pip install pyngrok
```

## 2. Authenticate

Create a free ngrok account, copy the authentication token, then either:

```powershell
ngrok config add-authtoken YOUR_TOKEN
```

or put it in `config.env`:

```env
NGROK_AUTHTOKEN=YOUR_TOKEN
```

Never commit a real token to GitHub.

## 3. Start Streamlit

Terminal 1:

```powershell
python -m streamlit run app.py
```

## 4. Create the public URL

Terminal 2:

```powershell
python scripts/run_ngrok.py
```

The script prints an HTTPS URL. Keep both terminals open during the demo.
