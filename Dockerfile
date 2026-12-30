FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY apercu.py .
RUN python apercu.py
COPY .streamlit .streamlit
COPY app.py .
COPY copilote copilote
COPY data data
COPY modele modele
CMD streamlit run app.py --server.port=${PORT:-8501} --server.address=0.0.0.0
