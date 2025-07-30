import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date
import json
from typing import List, Dict, Any

# Cấu hình trang
st.set_page_config(
    page_title="AMR Analytics Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cấu hình API
API_BASE_URL = "http://localhost:8000"
API_KEY = "your-secret-api-key-here"  # Trong production, sử dụng environment variable

def make_api_request(endpoint: str, method: str = "GET", data: Dict = None) -> Dict:
    """Thực hiện request đến API"""
    headers = {"X-API-Key": API_KEY}
    url = f"{API_BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Lỗi kết nối API: {e}")
        return None

def get_amr_list() -> List[str]:
    """Lấy danh sách AMR"""
    response = make_api_request("/api/amr_list")
    if response and response.get("success"):
        return response.get("data", [])
    return []

def get_amr_dates(amr_id: str) -> List[str]:
    """Lấy danh sách ngày có dữ liệu cho AMR"""
    response = make_api_request(f"/api/amr_dates/{amr_id}")
    if response and response.get("success"):
        return response.get("data", [])
    return []

def get_amr_summary(amr_id: str, target_date: str) -> Dict[str, Any]:
    """Lấy dữ liệu tổng hợp AMR"""
    response = make_api_request(f"/api/amr_summary/{amr_id}/{target_date}")
    if response and response.get("success"):
        return response.get("data")
    return None

def create_pie_chart(summary_data: Dict[str, Any]) -> go.Figure:
    """Tạo biểu đồ tròn"""
    labels = ["Có hàng", "Không hàng"]
    values = [summary_data["time_with_load"], summary_data["time_without_load"]]
    colors = ["#FF6B6B", "#4ECDC4"]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.3,
        marker_colors=colors,
        textinfo='label+percent',
        textfont_size=14,
        hovertemplate="<b>%{label}</b><br>" +
                     "Thời gian: %{value:.1f}s<br>" +
                     "Tỷ lệ: %{percent}<br>" +
                     "<extra></extra>"
    )])
    
    fig.update_layout(
        title={
            'text': f"Tỷ lệ thời gian di chuyển - AMR {summary_data['amr_id']}",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20}
        },
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        height=500
    )
    
    return fig

def create_time_bar_chart(summary_data: Dict[str, Any]) -> go.Figure:
    """Tạo biểu đồ cột thời gian"""
    categories = ["Có hàng", "Không hàng"]
    values = [summary_data["time_with_load"], summary_data["time_without_load"]]
    colors = ["#FF6B6B", "#4ECDC4"]
    
    fig = go.Figure(data=[go.Bar(
        x=categories,
        y=values,
        marker_color=colors,
        text=[f"{v:.1f}s" for v in values],
        textposition='auto',
    )])
    
    fig.update_layout(
        title="Thời gian di chuyển (giây)",
        xaxis_title="Loại di chuyển",
        yaxis_title="Thời gian (giây)",
        height=400
    )
    
    return fig

def format_time(seconds: float) -> str:
    """Format thời gian từ giây sang giờ:phút:giây"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"

def main():
    st.title("🤖 AMR Analytics Dashboard")
    st.markdown("---")
    
    # Sidebar
    st.sidebar.header("Cấu hình")
    
    # Kiểm tra kết nối API
    health_response = make_api_request("/health")
    if health_response and health_response.get("success"):
        st.sidebar.success("✅ Kết nối API thành công")
    else:
        st.sidebar.error("❌ Không thể kết nối API")
        st.error("Vui lòng kiểm tra kết nối đến backend API")
        return
    
    # Lấy danh sách AMR
    amr_list = get_amr_list()
    
    if not amr_list:
        st.warning("Không có dữ liệu AMR nào")
        return
    
    # Chọn AMR
    selected_amr = st.sidebar.selectbox(
        "Chọn AMR:",
        amr_list,
        index=0
    )
    
    # Lấy danh sách ngày có dữ liệu
    available_dates = get_amr_dates(selected_amr)
    
    if not available_dates:
        st.warning(f"Không có dữ liệu cho AMR {selected_amr}")
        return
    
    # Chọn ngày
    selected_date = st.sidebar.selectbox(
        "Chọn ngày:",
        available_dates,
        index=0
    )
    
    # Nút refresh
    if st.sidebar.button("🔄 Làm mới dữ liệu"):
        st.rerun()
    
    # Lấy dữ liệu tổng hợp
    summary_data = get_amr_summary(selected_amr, selected_date)
    
    if not summary_data:
        st.error("Không thể lấy dữ liệu tổng hợp")
        return
    
    # Hiển thị thông tin tổng quan
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Tổng thời gian hoạt động",
            format_time(summary_data["total_operating_time"])
        )
    
    with col2:
        st.metric(
            "Thời gian có hàng",
            format_time(summary_data["time_with_load"])
        )
    
    with col3:
        st.metric(
            "Thời gian không hàng",
            format_time(summary_data["time_without_load"])
        )
    
    with col4:
        st.metric(
            "Hiệu suất có hàng",
            f"{summary_data['load_percentage']:.1f}%"
        )
    
    st.markdown("---")
    
    # Biểu đồ
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📊 Biểu đồ tỷ lệ thời gian di chuyển")
        pie_chart = create_pie_chart(summary_data)
        st.plotly_chart(pie_chart, use_container_width=True)
    
    with col2:
        st.subheader("📈 Thống kê chi tiết")
        
        # Bảng thống kê
        stats_data = {
            "Chỉ số": [
                "Tổng thời gian",
                "Thời gian có hàng",
                "Thời gian không hàng",
                "Tỷ lệ có hàng",
                "Tỷ lệ không hàng"
            ],
            "Giá trị": [
                format_time(summary_data["total_operating_time"]),
                format_time(summary_data["time_with_load"]),
                format_time(summary_data["time_without_load"]),
                f"{summary_data['load_percentage']:.1f}%",
                f"{summary_data['no_load_percentage']:.1f}%"
            ]
        }
        
        stats_df = pd.DataFrame(stats_data)
        st.dataframe(stats_df, use_container_width=True)
        
        # Thông tin bổ sung
        st.markdown("---")
        st.markdown("**Thông tin AMR:**")
        st.write(f"**AMR ID:** {summary_data['amr_id']}")
        st.write(f"**Ngày:** {summary_data['date']}")
        st.write(f"**Cập nhật lần cuối:** {summary_data['updated_at'][:19]}")
    
    # Biểu đồ cột
    st.markdown("---")
    st.subheader("📊 Biểu đồ thời gian di chuyển")
    bar_chart = create_time_bar_chart(summary_data)
    st.plotly_chart(bar_chart, use_container_width=True)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            <p>AMR Analytics Dashboard | Powered by FastAPI & Streamlit</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main() 