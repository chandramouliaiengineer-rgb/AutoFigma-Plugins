FROM python:3.12-slim

RUN apt-get update && apt-get install -y curl wget gnupg && \
	curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
	apt-get install -y nodejs && \
	npm install -g esbuild && \
	pip install playwright && \
	playwright install chromium --with-deps && \
	apt-get clean

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]