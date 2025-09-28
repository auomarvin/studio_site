# 使用官方 Python 映像檔
FROM python:3.10-slim

# 設定工作目錄
WORKDIR /app

# 複製需求檔案並安裝依賴
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製專案檔案
COPY . .

# 環境變數 (可在 docker run 時覆蓋)
ENV FLASK_APP=app.py
ENV FLASK_ENV=production
ENV EMAIL_ADDRESS=example@gmail.com
ENV EMAIL_PASSWORD=app_password

# Expose 5000 port
EXPOSE 5000

# 使用 gunicorn 啟動 Flask
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
