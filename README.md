# AMR Analytics System

Hệ thống phân tích dữ liệu AMR (Autonomous Mobile Robot) để tính toán và hiển thị tỷ lệ thời gian di chuyển có hàng và không hàng.

## Tính năng chính

- **API Endpoint**: Nhận dữ liệu từ ICS system
- **Data Processing**: Xử lý và tính toán thời gian di chuyển
- **Visualization**: Biểu đồ tròn hiển thị tỷ lệ thời gian
- **Dashboard**: Giao diện web để lọc và xem dữ liệu

## Cấu trúc dự án

```
chart_for_MR_doan/
├── backend/          # FastAPI backend
├── frontend/         # Streamlit dashboard
├── scripts/          # Data processing scripts
└── docker-compose.yml
```

## Cài đặt và chạy

1. **Cài đặt dependencies:**
```bash
cd backend && pip install -r requirements.txt
cd ../frontend && pip install -r requirements.txt
```

2. **Chạy với Docker:**
```bash
docker-compose up -d
```

3. **Chạy thủ công:**
```bash
# Backend
cd backend && uvicorn app.main:app --reload

# Frontend
cd frontend && streamlit run dashboard.py
```

## API Endpoints

- `POST /api/amr_data` - Nhận dữ liệu từ ICS
- `GET /api/amr_summary/{amr_id}/{date}` - Lấy dữ liệu tổng hợp
- `GET /api/amr_list` - Danh sách AMR
- `GET /api/amr_dates/{amr_id}` - Danh sách ngày có dữ liệu
- `POST /api/process_daily/{date}` - Xử lý dữ liệu batch

## Cấu trúc dữ liệu

### Input Data (ICS → API)
```json
{
  "task_id": "task_001",
  "amr_id": "amr_001", 
  "action_name": "loading",
  "action_status": "start",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Database Schema
- **action_logs**: Lưu trữ raw events từ ICS
- **amr_daily_summary**: Kết quả tính toán hàng ngày 