# Studio Site

這是一個使用 **Flask + SQLite + Gmail SMTP** 的個人工作室網站，並且提供 Docker 部署支援。

## 功能
- 首頁 / 作品集 / 聯絡我
- 使用者註冊 / 登入 / 登出
- 後台管理作品集
- 忘記密碼（透過 Gmail 寄送重設連結）
- Docker 與 docker-compose 部署

---

## 安裝與使用

### 1. 本機運行
```bash
pip install -r requirements.txt
python app.py
```
瀏覽： http://127.0.0.1:5000

### 2. Docker 部署

#### 建立映像檔
```bash
docker build -t studio_site .
```

#### 執行容器
```bash
docker run -d -p 5000:5000   -e EMAIL_ADDRESS=your_gmail@gmail.com   -e EMAIL_PASSWORD=your_app_password   --name studio_site studio_site
```

#### 使用 docker-compose
```bash
docker-compose up -d
```

---

## 環境變數
- `EMAIL_ADDRESS` : Gmail 帳號
- `EMAIL_PASSWORD`: Gmail 應用程式專用密碼
- `FLASK_ENV` : `production`

---

## 部署到雲端
- **PythonAnywhere** : 適合快速小型網站
- **Render** : 適合成長型專案，可改用 PostgreSQL

---

## 注意事項
1. Gmail 必須開啟 **兩步驟驗證**，並使用 **應用程式專用密碼**。
2. 免費服務（PythonAnywhere / Render）都有流量或存活限制，若正式上線建議升級。
