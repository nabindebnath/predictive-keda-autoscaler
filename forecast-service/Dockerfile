FROM continuumio/miniconda3

WORKDIR /app

# Install ML dependencies via Conda (pre-compiled binaries avoid OOM crashes)
RUN conda install -c conda-forge prophet pandas -y

# Install standard web/API dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]