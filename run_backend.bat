cd D:\Cty_sptech\chart_for_MR_doan\backend
call ..\venv\Scripts\activate
cmd /k "uvicorn app.main:app --host 0.0.0.0 --port 8001"