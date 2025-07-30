#!/usr/bin/env python3
"""
Script để xử lý dữ liệu AMR theo batch
Có thể chạy như cron job để xử lý dữ liệu hàng ngày
"""

import asyncio
import sys
import os
from datetime import date, datetime, timedelta
from loguru import logger
import schedule
import time

# Thêm đường dẫn backend vào sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.services.database import db_service
from app.services.data_processor import data_processor

# Cấu hình logging
logger.add(
    "logs/data_processor.log",
    rotation="1 day",
    retention="30 days",
    level="INFO"
)

async def process_yesterday_data():
    """Xử lý dữ liệu của ngày hôm qua"""
    yesterday = date.today() - timedelta(days=1)
    logger.info(f"Bắt đầu xử lý dữ liệu ngày {yesterday}")
    
    try:
        await db_service.connect()
        await data_processor.process_all_amrs_daily(yesterday)
        logger.info(f"Hoàn thành xử lý dữ liệu ngày {yesterday}")
    except Exception as e:
        logger.error(f"Lỗi xử lý dữ liệu ngày {yesterday}: {e}")
    finally:
        await db_service.disconnect()

async def process_specific_date(target_date_str: str):
    """Xử lý dữ liệu cho một ngày cụ thể"""
    try:
        target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date()
        logger.info(f"Bắt đầu xử lý dữ liệu ngày {target_date}")
        
        await db_service.connect()
        await data_processor.process_all_amrs_daily(target_date)
        logger.info(f"Hoàn thành xử lý dữ liệu ngày {target_date}")
    except ValueError:
        logger.error(f"Định dạng ngày không hợp lệ: {target_date_str}. Sử dụng format YYYY-MM-DD")
    except Exception as e:
        logger.error(f"Lỗi xử lý dữ liệu ngày {target_date_str}: {e}")
    finally:
        await db_service.disconnect()

async def process_date_range(start_date_str: str, end_date_str: str):
    """Xử lý dữ liệu cho một khoảng thời gian"""
    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        
        logger.info(f"Bắt đầu xử lý dữ liệu từ {start_date} đến {end_date}")
        
        await db_service.connect()
        
        current_date = start_date
        while current_date <= end_date:
            logger.info(f"Xử lý dữ liệu ngày {current_date}")
            await data_processor.process_all_amrs_daily(current_date)
            current_date += timedelta(days=1)
        
        logger.info(f"Hoàn thành xử lý dữ liệu từ {start_date} đến {end_date}")
    except ValueError as e:
        logger.error(f"Định dạng ngày không hợp lệ: {e}")
    except Exception as e:
        logger.error(f"Lỗi xử lý dữ liệu: {e}")
    finally:
        await db_service.disconnect()

def run_scheduler():
    """Chạy scheduler để xử lý dữ liệu tự động"""
    logger.info("Khởi động scheduler...")
    
    # Lên lịch xử lý dữ liệu hàng ngày lúc 2:00 AM
    schedule.every().day.at("02:00").do(lambda: asyncio.run(process_yesterday_data()))
    
    # Lên lịch xử lý dữ liệu hàng tuần vào Chủ nhật lúc 3:00 AM
    schedule.every().sunday.at("03:00").do(lambda: asyncio.run(process_weekly_data()))
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # Kiểm tra mỗi phút

async def process_weekly_data():
    """Xử lý dữ liệu của tuần trước"""
    end_date = date.today() - timedelta(days=1)
    start_date = end_date - timedelta(days=6)
    
    logger.info(f"Bắt đầu xử lý dữ liệu tuần từ {start_date} đến {end_date}")
    
    try:
        await db_service.connect()
        
        current_date = start_date
        while current_date <= end_date:
            await data_processor.process_all_amrs_daily(current_date)
            current_date += timedelta(days=1)
        
        logger.info(f"Hoàn thành xử lý dữ liệu tuần")
    except Exception as e:
        logger.error(f"Lỗi xử lý dữ liệu tuần: {e}")
    finally:
        await db_service.disconnect()

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AMR Data Processor")
    parser.add_argument(
        "--mode",
        choices=["yesterday", "date", "range", "scheduler"],
        default="yesterday",
        help="Chế độ xử lý dữ liệu"
    )
    parser.add_argument(
        "--date",
        help="Ngày cụ thể (format: YYYY-MM-DD)"
    )
    parser.add_argument(
        "--start-date",
        help="Ngày bắt đầu (format: YYYY-MM-DD)"
    )
    parser.add_argument(
        "--end-date",
        help="Ngày kết thúc (format: YYYY-MM-DD)"
    )
    
    args = parser.parse_args()
    
    if args.mode == "yesterday":
        asyncio.run(process_yesterday_data())
    elif args.mode == "date":
        if not args.date:
            logger.error("Cần cung cấp --date cho chế độ date")
            return
        asyncio.run(process_specific_date(args.date))
    elif args.mode == "range":
        if not args.start_date or not args.end_date:
            logger.error("Cần cung cấp --start-date và --end-date cho chế độ range")
            return
        asyncio.run(process_date_range(args.start_date, args.end_date))
    elif args.mode == "scheduler":
        run_scheduler()

if __name__ == "__main__":
    main() 