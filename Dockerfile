FROM python:3.11-slim

WORKDIR /app

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Place flag at root
RUN echo "CIR{5QL_1nj3ct10n_byp455_4utH_2026}" > /flag.txt
RUN chmod 444 /flag.txt

COPY app/app.py .

EXPOSE 4600

CMD ["python", "app.py"]
