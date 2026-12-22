# Hướng dẫn Deploy Production – SmartLearn (Nền tảng Học Miễn Phí)

Tài liệu này tóm tắt quy trình triển khai SmartLearn lên máy chủ công khai (VPS/Cloud) an toàn cho người dùng thật.

## 1. Chuẩn bị file `.env` trên máy chủ Production

Sao chép từ `.env.example` sang `.env` và điền đầy đủ giá trị thật:

```env
MYSQL_ROOT_PASSWORD=<mat_khau_root_rat_manh>
MYSQL_HOST=mysql
MYSQL_PORT=3306
MYSQL_USER=smartlearn
MYSQL_PASSWORD=<mat_khau_db_rat_manh>
MYSQL_DATABASE=smartlearn

DEBUG=false
SHOW_DEMO_ACCOUNTS=false
# Sinh khóa 64 ký tự bằng: python -c "import secrets; print(secrets.token_urlsafe(48))"
SECRET_KEY=<chuoi_ngau_nhien_toi_thieu_32_ky_tu>

PUBLIC_BASE_URL=https://smartlearn.yourdomain.vn
TRUSTED_ORIGINS=https://smartlearn.yourdomain.vn

# Email SMTP để gửi link Quên mật khẩu (Resend / Brevo / Gmail App Password)
SMTP_HOST=smtp.resend.com
SMTP_PORT=587
SMTP_USER=resend
SMTP_PASSWORD=<api_key_smtp>
SMTP_FROM=no-reply@yourdomain.vn
SMTP_USE_TLS=true
```

Khi `DEBUG=false`, ứng dụng sẽ **tự động**:
- Chặn khởi động nếu `SECRET_KEY` yếu hoặc giữ mặc định dev.
- Bật cờ `Secure` cho session cookie (`COOKIE_SECURE=true`).
- Tắt Swagger/OpenAPI (`/docs`, `/redoc`, `/openapi.json`).
- Tắt các route Jinja2 quản trị/đăng nhập cũ (`ENABLE_LEGACY_ROUTES=false`), chỉ giữ trang chủ `/` và SPA `/app/*` + API `/api/*`.
- Không tự tạo các tài khoản demo (`admin123`, `student123`, `instructor123`).
- Bật Rate Limit chống brute-force và kiểm tra nguồn gốc CSRF Origin/Referer.

## 2. Chạy bằng Docker Compose (MySQL 8 + Gunicorn/Uvicorn + Nginx)

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

## 3. Chạy Migration (Alembic) & Tạo tài khoản Admin Production

```bash
# Chạy migration tạo/cập nhật 14 bảng MySQL
docker compose -f docker-compose.prod.yml exec app alembic upgrade head

# Tạo tài khoản Admin với mật khẩu mạnh và nạp sẵn 6 khóa học PY-G1..PY-G6
docker compose -f docker-compose.prod.yml exec app \
    python scripts/create_admin.py \
    --username admin_sl \
    --email admin@yourdomain.vn \
    --full-name "Quản trị viên SmartLearn" \
    --seed-roadmap
```

## 4. Bật HTTPS (SSL/TLS)

Khuyến nghị một trong hai cách:
- **Cloudflare Proxy (nhanh nhất):** Trỏ DNS tên miền qua Cloudflare (Full Strict) và gắn Cloudflare Origin Certificate vào `deploy/nginx.conf`, hoặc
- **Certbot / Let's Encrypt** trên VPS Linux trước Nginx để tự gia hạn chứng chỉ SSL miễn phí.

Lưu ý: Khi chạy sau HTTPS, `COOKIE_SECURE=true` sẽ đảm bảo cookie phiên chỉ truyền qua kết nối mã hóa.

## 5. Kiểm tra sau khi Deploy & Lịch sao lưu định kỳ

1. Kiểm tra healthcheck kết nối DB thật:
   ```bash
   curl -fsS https://smartlearn.yourdomain.vn/health
   ```
   Phải trả về `"status": "ok"` và `"database": "ok"`.
2. Kiểm tra `/docs` trả về `404`, `/robots.txt` và `/sitemap.xml` trả về `200`.
3. Kiểm tra `/app/login`, `/app/forgot-password`, `/app/terms`, `/app/privacy`.
4. Cài cron sao lưu MySQL mỗi ngày bằng `scripts/backup_mysql.sh`:
   ```bash
   chmod +x scripts/backup_mysql.sh
   crontab -e
   # Thêm dòng:
   0 2 * * * MYSQL_PASSWORD='...' /srv/smartlearn/scripts/backup_mysql.sh >> /var/log/smartlearn-backup.log 2>&1
   ```
