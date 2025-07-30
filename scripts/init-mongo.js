// Script khởi tạo MongoDB cho AMR Analytics
db = db.getSiblingDB('amr_analytics');

// Tạo collections
db.createCollection('action_logs');
db.createCollection('amr_daily_summary');

// Tạo indexes cho action_logs
db.action_logs.createIndex(
    { "amr_id": 1, "timestamp": -1 },
    { name: "amr_timestamp_idx" }
);

db.action_logs.createIndex(
    { "task_id": 1 },
    { name: "task_id_idx" }
);

db.action_logs.createIndex(
    { "action_name": 1 },
    { name: "action_name_idx" }
);

// Tạo unique index cho amr_daily_summary
db.amr_daily_summary.createIndex(
    { "amr_id": 1, "date": -1 },
    { unique: true, name: "amr_date_unique_idx" }
);

// Tạo user cho database (optional)
db.createUser({
    user: "amr_user",
    pwd: "amr_password",
    roles: [
        {
            role: "readWrite",
            db: "amr_analytics"
        }
    ]
});

print("MongoDB initialization completed successfully!"); 