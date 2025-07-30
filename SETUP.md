# Hướng dẫn cài đặt và sử dụng AMR Analytics System

## Tổng quan

Hệ thống AMR Analytics được thiết kế để nhận dữ liệu từ ICS system, xử lý và hiển thị biểu đồ tỷ lệ thời gian di chuyển có hàng và không hàng của AMR.

## Cấu trúc hệ thống

```
chart_for_MR_doan/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── models/       # Pydantic models
│   │   ├── services/     # Business logic
│   │   ├── api/          # API endpoints
│   │   └── main.py       # Main application
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/             # Streamlit dashboard
│   ├── dashboard.py
│   ├── requirements.txt
│   └── Dockerfile
├── scripts/              # Utility scripts
│   ├── data_processor.py
│   ├── generate_sample_data.py
│   └── init-mongo.js
├── docker-compose.yml
└── README.md
```

## Cài đặt

### 1. Yêu cầu hệ thống

- Docker và Docker Compose
- Python 3.11+ (nếu chạy thủ công)
- MongoDB 6.0+ (nếu chạy thủ công)

### 2. Cài đặt với Docker (Khuyến nghị)

```bash
# Clone repository
git clone <repository-url>
cd chart_for_MR_doan

# Tạo file .env (tùy chọn)
cp backend/env.example backend/.env
# Chỉnh sửa các biến môi trường trong .env

# Chạy hệ thống
docker-compose up -d

# Kiểm tra trạng thái
docker-compose ps
```

### 3. Cài đặt thủ công

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (terminal khác)
cd frontend
pip install -r requirements.txt
streamlit run dashboard.py
```

## Sử dụng

### 1. API Endpoints

#### Nhận dữ liệu từ ICS
```bash
curl -X POST "http://localhost:8000/api/amr_data" \
  -H "X-API-Key: your-secret-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "task_001",
    "amr_id": "amr_001",
    "action_name": "loading",
    "action_status": "start",
    "timestamp": "2024-01-15T10:30:00Z"
  }'
```

#### Lấy dữ liệu tổng hợp
```bash
curl -X GET "http://localhost:8000/api/amr_summary/amr_001/2024-01-15" \
  -H "X-API-Key: your-secret-api-key-here"
```

#### Lấy danh sách AMR
```bash
curl -X GET "http://localhost:8000/api/amr_list" \
  -H "X-API-Key: your-secret-api-key-here"
```

### 2. Dashboard

Truy cập dashboard tại: http://localhost:8501

### 3. API Documentation

Truy cập Swagger UI tại: http://localhost:8000/docs

## Tạo dữ liệu mẫu

```bash
# Tạo dữ liệu mẫu
python scripts/generate_sample_data.py --action generate

# Xóa dữ liệu mẫu
python scripts/generate_sample_data.py --action clear
```

## Xử lý dữ liệu batch

```bash
# Xử lý dữ liệu ngày hôm qua
python scripts/data_processor.py --mode yesterday

# Xử lý dữ liệu ngày cụ thể
python scripts/data_processor.py --mode date --date 2024-01-15

# Xử lý dữ liệu khoảng thời gian
python scripts/data_processor.py --mode range --start-date 2024-01-01 --end-date 2024-01-31

# Chạy scheduler
python scripts/data_processor.py --mode scheduler
```

## Cấu hình

### Biến môi trường

| Biến | Mô tả | Giá trị mặc định |
|------|-------|------------------|
| MONGODB_URL | URL kết nối MongoDB | mongodb://localhost:27017 |
| MONGODB_DATABASE | Tên database | amr_analytics |
| API_KEY | API key cho xác thực | your-secret-api-key-here |
| API_HOST | Host cho API | 0.0.0.0 |
| API_PORT | Port cho API | 8000 |

### Cấu hình MongoDB

Hệ thống tự động tạo các indexes sau:
- `amr_timestamp_idx`: (amr_id, timestamp)
- `task_id_idx`: (task_id)
- `action_name_idx`: (action_name)
- `amr_date_unique_idx`: (amr_id, date) - unique

## Monitoring và Logging

### Logs

- Backend logs: `logs/app.log`
- Data processor logs: `logs/data_processor.log`
- Sample data logs: `logs/sample_data.log`

### Health Checks

- API Health: `GET /health`
- Dashboard Health: `GET /_stcore/health`

## Troubleshooting

### Lỗi kết nối MongoDB

```bash
# Kiểm tra MongoDB container
docker-compose logs mongodb

# Kiểm tra kết nối
docker exec -it amr_mongodb mongosh
```

### Lỗi API

```bash
# Kiểm tra backend logs
docker-compose logs backend

# Restart service
docker-compose restart backend
```

### Lỗi Dashboard

```bash
# Kiểm tra frontend logs
docker-compose logs frontend

# Restart service
docker-compose restart frontend
```

## Bảo mật

### Production Deployment

1. Thay đổi API key mặc định
2. Cấu hình HTTPS
3. Sử dụng reverse proxy (nginx)
4. Cấu hình firewall
5. Backup database định kỳ

### API Security

- Sử dụng API key authentication
- Rate limiting
- Input validation
- CORS configuration

## Performance

### Tối ưu hóa

1. **Database Indexes**: Đã được tạo tự động
2. **Connection Pooling**: Sử dụng motor cho async MongoDB
3. **Caching**: Có thể thêm Redis cache
4. **Batch Processing**: Xử lý dữ liệu theo batch

### Monitoring

- Sử dụng Prometheus + Grafana
- Application metrics
- Database performance metrics

## Backup và Recovery

### Backup MongoDB

```bash
# Backup
docker exec amr_mongodb mongodump --db amr_analytics --out /backup

# Restore
docker exec amr_mongodb mongorestore --db amr_analytics /backup/amr_analytics
```

## Support

Nếu gặp vấn đề, vui lòng:
1. Kiểm tra logs
2. Xem troubleshooting guide
3. Tạo issue trên repository 