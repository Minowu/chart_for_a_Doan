#!/usr/bin/env python3
"""
Script để tạo dữ liệu mẫu cho testing
"""

import asyncio
import sys
import os
from datetime import datetime, date, timedelta
import random
from loguru import logger

# Thêm đường dẫn backend vào sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.services.database import db_service
from app.models.amr_data import AMRData, ActionName, ActionStatus

# Cấu hình logging
logger.add(
    "logs/sample_data.log",
    rotation="1 day",
    retention="7 days",
    level="INFO"
)

async def generate_sample_data():
    """Tạo dữ liệu mẫu cho testing"""
    
    # Danh sách AMR
    amr_ids = ["amr_001", "amr_002", "amr_003"]
    
    # Danh sách task
    task_ids = [f"task_{i:03d}" for i in range(1, 21)]
    
    # Các hành động có hàng
    load_actions = [
        ActionName.LOADING,
        ActionName.MOVING_WITH_LOAD,
        ActionName.UNLOADING
    ]
    
    # Các hành động không hàng
    no_load_actions = [
        ActionName.MOVING_EMPTY,
        ActionName.IDLE,
        ActionName.CHARGING
    ]
    
    try:
        await db_service.connect()
        collection = db_service.get_collection("action_logs")
        
        # Tạo dữ liệu cho 3 ngày gần đây
        for day_offset in range(3):
            target_date = date.today() - timedelta(days=day_offset)
            logger.info(f"Tạo dữ liệu cho ngày {target_date}")
            
            # Bắt đầu từ 8:00 AM
            current_time = datetime.combine(target_date, datetime.min.time().replace(hour=8))
            
            for amr_id in amr_ids:
                # Tạo 5-8 task mỗi ngày cho mỗi AMR
                num_tasks = random.randint(5, 8)
                
                for task_num in range(num_tasks):
                    task_id = f"{target_date.strftime('%Y%m%d')}_{amr_id}_{task_num:02d}"
                    
                    # Thời gian bắt đầu task
                    task_start = current_time + timedelta(
                        minutes=random.randint(0, 60),
                        seconds=random.randint(0, 59)
                    )
                    
                    # Tạo chuỗi hành động cho task
                    actions = []
                    
                    # 1. Loading (có hàng)
                    loading_start = task_start
                    loading_duration = random.randint(30, 120)  # 30s - 2min
                    loading_end = loading_start + timedelta(seconds=loading_duration)
                    
                    actions.extend([
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.LOADING,
                            "action_status": ActionStatus.START,
                            "timestamp": loading_start,
                            "created_at": datetime.now()
                        },
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.LOADING,
                            "action_status": ActionStatus.COMPLETE,
                            "timestamp": loading_end,
                            "created_at": datetime.now()
                        }
                    ])
                    
                    # 2. Moving with load (có hàng)
                    moving_start = loading_end
                    moving_duration = random.randint(60, 300)  # 1-5 min
                    moving_end = moving_start + timedelta(seconds=moving_duration)
                    
                    actions.extend([
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.MOVING_WITH_LOAD,
                            "action_status": ActionStatus.START,
                            "timestamp": moving_start,
                            "created_at": datetime.now()
                        },
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.MOVING_WITH_LOAD,
                            "action_status": ActionStatus.COMPLETE,
                            "timestamp": moving_end,
                            "created_at": datetime.now()
                        }
                    ])
                    
                    # 3. Unloading (có hàng)
                    unloading_start = moving_end
                    unloading_duration = random.randint(30, 90)  # 30s - 1.5min
                    unloading_end = unloading_start + timedelta(seconds=unloading_duration)
                    
                    actions.extend([
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.UNLOADING,
                            "action_status": ActionStatus.START,
                            "timestamp": unloading_start,
                            "created_at": datetime.now()
                        },
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.UNLOADING,
                            "action_status": ActionStatus.COMPLETE,
                            "timestamp": unloading_end,
                            "created_at": datetime.now()
                        }
                    ])
                    
                    # 4. Moving empty (không hàng) - về điểm xuất phát
                    empty_start = unloading_end
                    empty_duration = random.randint(45, 180)  # 45s - 3min
                    empty_end = empty_start + timedelta(seconds=empty_duration)
                    
                    actions.extend([
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.MOVING_EMPTY,
                            "action_status": ActionStatus.START,
                            "timestamp": empty_start,
                            "created_at": datetime.now()
                        },
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.MOVING_EMPTY,
                            "action_status": ActionStatus.COMPLETE,
                            "timestamp": empty_end,
                            "created_at": datetime.now()
                        }
                    ])
                    
                    # 5. Idle time (không hàng) - chờ task tiếp theo
                    idle_duration = random.randint(30, 120)  # 30s - 2min
                    idle_end = empty_end + timedelta(seconds=idle_duration)
                    
                    actions.extend([
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.IDLE,
                            "action_status": ActionStatus.START,
                            "timestamp": empty_end,
                            "created_at": datetime.now()
                        },
                        {
                            "task_id": task_id,
                            "amr_id": amr_id,
                            "action_name": ActionName.IDLE,
                            "action_status": ActionStatus.COMPLETE,
                            "timestamp": idle_end,
                            "created_at": datetime.now()
                        }
                    ])
                    
                    # Cập nhật thời gian cho task tiếp theo
                    current_time = idle_end
                    
                    # Thêm một số hành động ngẫu nhiên (charging, error)
                    if random.random() < 0.1:  # 10% chance
                        charging_duration = random.randint(60, 300)
                        charging_end = current_time + timedelta(seconds=charging_duration)
                        
                        actions.extend([
                            {
                                "task_id": task_id,
                                "amr_id": amr_id,
                                "action_name": ActionName.CHARGING,
                                "action_status": ActionStatus.START,
                                "timestamp": current_time,
                                "created_at": datetime.now()
                            },
                            {
                                "task_id": task_id,
                                "amr_id": amr_id,
                                "action_name": ActionName.CHARGING,
                                "action_status": ActionStatus.COMPLETE,
                                "timestamp": charging_end,
                                "created_at": datetime.now()
                            }
                        ])
                        current_time = charging_end
                    
                    # Lưu tất cả actions vào database
                    if actions:
                        result = await collection.insert_many(actions)
                        logger.info(f"Đã tạo {len(actions)} events cho task {task_id}")
                
                # Thêm thời gian nghỉ giữa các AMR
                current_time += timedelta(minutes=random.randint(10, 30))
        
        logger.info("Hoàn thành tạo dữ liệu mẫu")
        
    except Exception as e:
        logger.error(f"Lỗi tạo dữ liệu mẫu: {e}")
    finally:
        await db_service.disconnect()

async def clear_sample_data():
    """Xóa dữ liệu mẫu"""
    try:
        await db_service.connect()
        collection = db_service.get_collection("action_logs")
        
        # Xóa dữ liệu của 3 ngày gần đây
        three_days_ago = date.today() - timedelta(days=3)
        start_date = datetime.combine(three_days_ago, datetime.min.time())
        
        result = await collection.delete_many({
            "timestamp": {"$gte": start_date}
        })
        
        logger.info(f"Đã xóa {result.deleted_count} documents")
        
    except Exception as e:
        logger.error(f"Lỗi xóa dữ liệu: {e}")
    finally:
        await db_service.disconnect()

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Sample Data Generator")
    parser.add_argument(
        "--action",
        choices=["generate", "clear"],
        default="generate",
        help="Hành động thực hiện"
    )
    
    args = parser.parse_args()
    
    if args.action == "generate":
        asyncio.run(generate_sample_data())
    elif args.action == "clear":
        asyncio.run(clear_sample_data())

if __name__ == "__main__":
    main() 