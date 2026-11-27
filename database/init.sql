-- ============================================================
-- 实验室预约系统 - 完整数据库脚本
-- PostgreSQL 15+ / 17 兼容
-- 包含：建库、建表、约束、索引、种子数据
-- 执行方式：psql -U postgres -f database/init.sql
-- ============================================================

-- 1. 创建数据库（如已存在可先 DROP DATABASE lab_reservation;）
SELECT 'CREATE DATABASE lab_reservation'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'lab_reservation')\gexec

\connect lab_reservation

-- 2. 清理旧对象（重复执行时保证幂等）
DROP TABLE IF EXISTS reservations CASCADE;
DROP TABLE IF EXISTS equipment CASCADE;
DROP TABLE IF EXISTS labs CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TYPE IF EXISTS user_role CASCADE;
DROP TYPE IF EXISTS reservation_status CASCADE;
DROP TYPE IF EXISTS lab_status CASCADE;
DROP TYPE IF EXISTS equipment_status CASCADE;

-- 3. 枚举类型
CREATE TYPE user_role AS ENUM ('student', 'admin');
CREATE TYPE reservation_status AS ENUM ('pending', 'approved', 'rejected', 'cancelled', 'completed');
CREATE TYPE lab_status AS ENUM ('available', 'maintenance', 'closed');
CREATE TYPE equipment_status AS ENUM ('normal', 'damaged', 'maintenance');

-- 4. 用户表
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    real_name     VARCHAR(50)  NOT NULL,
    student_id    VARCHAR(30)  UNIQUE,
    role          user_role    NOT NULL DEFAULT 'student',
    phone         VARCHAR(20),
    email         VARCHAR(100),
    is_active     BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_username_len CHECK (length(username) >= 3),
    CONSTRAINT chk_phone_format CHECK (phone IS NULL OR phone ~ '^[0-9+\-\s]{7,20}$')
);
COMMENT ON TABLE users IS '系统用户：学生与管理员';

-- 5. 实验室表
CREATE TABLE labs (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    code        VARCHAR(30)  NOT NULL UNIQUE,
    location    VARCHAR(100) NOT NULL,
    capacity    INTEGER      NOT NULL,
    description TEXT,
    status      lab_status   NOT NULL DEFAULT 'available',
    open_time   TIME         NOT NULL DEFAULT '08:00:00',
    close_time  TIME         NOT NULL DEFAULT '22:00:00',
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_lab_capacity CHECK (capacity > 0),
    CONSTRAINT chk_lab_hours CHECK (close_time > open_time)
);
COMMENT ON TABLE labs IS '实验室信息，capacity 为最大同时容纳人数';

-- 6. 设备表
CREATE TABLE equipment (
    id             BIGSERIAL PRIMARY KEY,
    lab_id         BIGINT      NOT NULL REFERENCES labs(id) ON DELETE CASCADE,
    name           VARCHAR(100) NOT NULL,
    code           VARCHAR(50)  NOT NULL UNIQUE,
    model          VARCHAR(100),
    quantity       INTEGER      NOT NULL DEFAULT 1,
    available_qty  INTEGER      NOT NULL DEFAULT 1,
    status         equipment_status NOT NULL DEFAULT 'normal',
    description    TEXT,
    created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_equipment_qty CHECK (quantity > 0),
    CONSTRAINT chk_available_qty CHECK (available_qty >= 0 AND available_qty <= quantity)
);
COMMENT ON TABLE equipment IS '实验室设备，available_qty 为当前可预约数量';

-- 7. 预约表
CREATE TABLE reservations (
    id             BIGSERIAL PRIMARY KEY,
    user_id        BIGINT      NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    lab_id         BIGINT      NOT NULL REFERENCES labs(id) ON DELETE RESTRICT,
    reserve_date   DATE        NOT NULL,
    start_time     TIME        NOT NULL,
    end_time       TIME        NOT NULL,
    attendee_count INTEGER     NOT NULL DEFAULT 1,
    purpose        VARCHAR(255) NOT NULL,
    status         reservation_status NOT NULL DEFAULT 'pending',
    review_comment TEXT,
    reviewed_by    BIGINT      REFERENCES users(id) ON DELETE SET NULL,
    reviewed_at    TIMESTAMP,
    created_at     TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_time_order CHECK (end_time > start_time),
    CONSTRAINT chk_attendee CHECK (attendee_count > 0),
    CONSTRAINT chk_review_consistency CHECK (
        (status IN ('approved', 'rejected') AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)
        OR status NOT IN ('approved', 'rejected')
    )
);
COMMENT ON TABLE reservations IS '预约记录，状态流转：pending → approved/rejected → completed/cancelled';

-- 8. 索引（加速列表查询与冲突校验）
CREATE INDEX idx_res_lab_date ON reservations (lab_id, reserve_date);
CREATE INDEX idx_res_user_status ON reservations (user_id, status);
CREATE INDEX idx_res_status ON reservations (status);
CREATE INDEX idx_res_date_range ON reservations (reserve_date, start_time, end_time);
CREATE INDEX idx_equip_lab ON equipment (lab_id);
CREATE INDEX idx_lab_status ON labs (status);
CREATE INDEX idx_user_role ON users (role);

-- 部分唯一索引：同一实验室同一天同一时段仅允许一条有效预约（精确冲突）
CREATE UNIQUE INDEX uq_res_slot_active
ON reservations (lab_id, reserve_date, start_time, end_time)
WHERE status IN ('pending', 'approved');

-- ============================================================
-- 9. 种子数据
-- 密码均为 bcrypt 哈希：
--   admin123   -> $2b$12$q6SghtInO5H81xXhdioqqOlQqOaZ3mGlidAMlnkz3LEgbw7esKzWW
--   student123 -> $2b$12$7aZB430rN9TR19RYI5rtAukbMhb8dNYMkhedOLnTMZBqqcIVXBEA2
-- ============================================================

INSERT INTO users (username, password_hash, real_name, student_id, role, phone, email) VALUES
('admin',    '$2b$12$q6SghtInO5H81xXhdioqqOlQqOaZ3mGlidAMlnkz3LEgbw7esKzWW', '系统管理员', NULL,     'admin',   '13800000000', 'admin@lab.edu.cn'),
('student1', '$2b$12$7aZB430rN9TR19RYI5rtAukbMhb8dNYMkhedOLnTMZBqqcIVXBEA2', '张小明',   '20230001', 'student', '13900000001', 'student1@lab.edu.cn'),
('student2', '$2b$12$7aZB430rN9TR19RYI5rtAukbMhb8dNYMkhedOLnTMZBqqcIVXBEA2', '李小红',   '20230002', 'student', '13900000002', 'student2@lab.edu.cn'),
('student3', '$2b$12$7aZB430rN9TR19RYI5rtAukbMhb8dNYMkhedOLnTMZBqqcIVXBEA2', '王小华',   '20230003', 'student', '13900000003', 'student3@lab.edu.cn');

INSERT INTO labs (name, code, location, capacity, description, status, open_time, close_time) VALUES
('软件工程实验室', 'LAB-SE-101', '实验楼 A101', 30, '软件开发、项目实践专用实验室，配备高性能工作站', 'available', '08:00', '22:00'),
('网络技术实验室', 'LAB-NET-202', '实验楼 B202', 25, '网络拓扑、路由交换实验环境', 'available', '08:00', '21:00'),
('数据库实验室', 'LAB-DB-303', '实验楼 C303', 20, '数据库原理与大数据处理实验环境', 'available', '09:00', '21:00'),
('人工智能实验室', 'LAB-AI-401', '科技楼 401', 15, 'GPU 算力节点，支持深度学习模型训练', 'available', '08:30', '22:00'),
('嵌入式实验室', 'LAB-EMB-105', '实验楼 A105', 20, '单片机、嵌入式系统开发实验平台', 'maintenance', '09:00', '18:00');

INSERT INTO equipment (lab_id, name, code, model, quantity, available_qty, status, description) VALUES
(1, '高性能工作站', 'EQ-WS-001', 'Dell OptiPlex 7010', 30, 28, 'normal', 'i7 / 32GB / 512GB SSD'),
(1, '投影仪',       'EQ-PJ-001', 'Epson CB-X06',        2,  2, 'normal', '教学演示用'),
(2, '核心交换机',   'EQ-SW-001', 'H3C S6520',           4,  4, 'normal', '支持 VLAN 与三层路由'),
(2, '路由器',       'EQ-RT-001', 'Cisco ISR 2911',      8,  6, 'normal', '路由协议实验'),
(3, '数据库服务器', 'EQ-DB-001', '浪潮 NF5280M6',       2,  2, 'normal', '64GB 内存 / RAID1'),
(4, 'GPU 算力节点', 'EQ-GPU-001','NVIDIA RTX 4090',     4,  3, 'normal', '深度学习训练节点'),
(4, '显示器',       'EQ-MON-001','Dell U2723QE',        4,  4, 'normal', '4K 显示器'),
(5, '嵌入式开发板', 'EQ-EMB-001','STM32F103',          20,  0, 'maintenance', '实验室维护中暂不可用');

-- 预约种子数据（日期使用相对当前日期的近几日，便于演示）
INSERT INTO reservations (user_id, lab_id, reserve_date, start_time, end_time, attendee_count, purpose, status, review_comment, reviewed_by, reviewed_at) VALUES
(2, 1, CURRENT_DATE + 1, '09:00', '11:00', 10, '软件工程项目迭代', 'approved', '同意使用，请注意设备登记', 1, CURRENT_TIMESTAMP - INTERVAL '1 day'),
(3, 4, CURRENT_DATE + 2, '14:00', '17:00',  5, '模型训练实验',     'pending',  NULL, NULL, NULL),
(2, 3, CURRENT_DATE - 3, '10:00', '12:00',  8, '数据库课程实验',   'completed', '实验完成', 1, CURRENT_TIMESTAMP - INTERVAL '4 day'),
(4, 2, CURRENT_DATE + 3, '13:30', '15:30', 12, '网络拓扑搭建',     'rejected', '与课程安排冲突，请另选时段', 1, CURRENT_TIMESTAMP - INTERVAL '1 day'),
(3, 1, CURRENT_DATE + 4, '19:00', '21:00',  6, '开源项目开发',     'cancelled', '用户主动取消', 1, CURRENT_TIMESTAMP - INTERVAL '2 day');

-- 10. 更新序列（避免显式 id 后主键冲突，本脚本未显式指定 id，此步仅保险）
SELECT setval(pg_get_serial_sequence('users','id'),       COALESCE((SELECT MAX(id) FROM users), 1));
SELECT setval(pg_get_serial_sequence('labs','id'),        COALESCE((SELECT MAX(id) FROM labs), 1));
SELECT setval(pg_get_serial_sequence('equipment','id'),   COALESCE((SELECT MAX(id) FROM equipment), 1));
SELECT setval(pg_get_serial_sequence('reservations','id'),COALESCE((SELECT MAX(id) FROM reservations), 1));

-- 11. 验证输出
SELECT 'users' AS table_name, COUNT(*) AS rows FROM users
UNION ALL SELECT 'labs', COUNT(*) FROM labs
UNION ALL SELECT 'equipment', COUNT(*) FROM equipment
UNION ALL SELECT 'reservations', COUNT(*) FROM reservations;
