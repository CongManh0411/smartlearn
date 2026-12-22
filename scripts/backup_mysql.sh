#!/usr/bin/env bash
# Sao lưu định kỳ MySQL cho SmartLearn (nén gzip, tự động giữ 14 ngày gần nhất)
# Gợi ý cron (chạy 02:00 sáng mỗi ngày):
#   0 2 * * * /srv/smartlearn/scripts/backup_mysql.sh >> /var/log/smartlearn-backup.log 2>&1

set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/srv/smartlearn/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
MYSQL_CONTAINER="${MYSQL_CONTAINER:-smartlearn-mysql-1}"
MYSQL_DATABASE="${MYSQL_DATABASE:-smartlearn}"
MYSQL_USER="${MYSQL_USER:-root}"
MYSQL_PASSWORD="${MYSQL_PASSWORD:-${MYSQL_ROOT_PASSWORD:-}}"

mkdir -p "$BACKUP_DIR"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
OUT_FILE="${BACKUP_DIR}/smartlearn_${TIMESTAMP}.sql.gz"

echo "[$(date -Iseconds)] Bắt đầu sao lưu CSDL ${MYSQL_DATABASE}..."

if command -v docker >/dev/null 2>&1 && docker ps --format '{{.Names}}' | grep -qx "$MYSQL_CONTAINER"; then
    docker exec -e MYSQL_PWD="$MYSQL_PASSWORD" "$MYSQL_CONTAINER" \
        mysqldump --single-transaction --routines --triggers --quick -u "$MYSQL_USER" "$MYSQL_DATABASE" \
        | gzip -9 > "$OUT_FILE"
else
    MYSQL_PWD="$MYSQL_PASSWORD" mysqldump \
        --single-transaction --routines --triggers --quick \
        -h "${MYSQL_HOST:-127.0.0.1}" -P "${MYSQL_PORT:-3306}" -u "$MYSQL_USER" "$MYSQL_DATABASE" \
        | gzip -9 > "$OUT_FILE"
fi

echo "[$(date -Iseconds)] Đã lưu bản sao lưu: ${OUT_FILE} ($(du -h "$OUT_FILE" | cut -f1))"

find "$BACKUP_DIR" -type f -name "smartlearn_*.sql.gz" -mtime +"$RETENTION_DAYS" -delete
echo "[$(date -Iseconds)] Hoàn tất dọn bản sao lưu cũ hơn ${RETENTION_DAYS} ngày."
