-- =========================================================================
-- DATABASE INITIALIZATION SCRIPT (POSTGRESQL)
-- Project YOU: RBAC, Video, YouTube, CCTV, Network
-- =========================================================================

-- 1. Create Tables
CREATE TABLE IF NOT EXISTS roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS permissions (
    id SERIAL PRIMARY KEY,
    code VARCHAR(80) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    module VARCHAR(50) NOT NULL,
    description VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    full_name VARCHAR(100),
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    display_name VARCHAR(100),
    kode VARCHAR(50),
    role VARCHAR(50) DEFAULT 'creator',
    position VARCHAR(255),
    avatar_text VARCHAR(50),
    avatar_color VARCHAR(20) DEFAULT '#6366f1',
    aktif BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    role_id INTEGER REFERENCES roles(id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, role_id)
);

CREATE TABLE IF NOT EXISTS role_permissions (
    role_id INTEGER REFERENCES roles(id) ON DELETE CASCADE,
    permission_id INTEGER REFERENCES permissions(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE IF NOT EXISTS videos (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    duration_seconds DOUBLE PRECISION DEFAULT 0.0,
    file_size_mb DOUBLE PRECISION DEFAULT 0.0,
    status VARCHAR(50) DEFAULT 'ready',
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS video_clips (
    id SERIAL PRIMARY KEY,
    video_id INTEGER REFERENCES videos(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    start_time DOUBLE PRECISION NOT NULL,
    end_time DOUBLE PRECISION NOT NULL,
    file_path VARCHAR(500),
    ai_summary TEXT,
    virality_score INTEGER DEFAULT 85,
    status VARCHAR(50) DEFAULT 'completed',
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS youtube_uploads (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    video_id INTEGER REFERENCES videos(id) ON DELETE SET NULL,
    youtube_id VARCHAR(100),
    title VARCHAR(300) NOT NULL,
    description TEXT,
    tags VARCHAR(500),
    category_id VARCHAR(20) DEFAULT '28',
    privacy_status VARCHAR(20) DEFAULT 'unlisted',
    youtube_url VARCHAR(255),
    file_name VARCHAR(255),
    file_size BIGINT DEFAULT 0,
    status VARCHAR(50) DEFAULT 'completed',
    progress_percentage INTEGER DEFAULT 100,
    error_message TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS youtube_settings (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT
);

CREATE TABLE IF NOT EXISTS cctv_cameras (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(100) NOT NULL,
    stream_url VARCHAR(255),
    resolution VARCHAR(50) DEFAULT '1080p FHD',
    fps INTEGER DEFAULT 30,
    status VARCHAR(20) DEFAULT 'online',
    is_recording BOOLEAN DEFAULT TRUE,
    motion_detection BOOLEAN DEFAULT TRUE,
    last_motion_at TIMESTAMP WITHOUT TIME ZONE,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cctv_events (
    id SERIAL PRIMARY KEY,
    camera_id INTEGER REFERENCES cctv_cameras(id) ON DELETE CASCADE,
    event_type VARCHAR(50) DEFAULT 'motion_detected',
    description VARCHAR(255),
    snapshot_path VARCHAR(500),
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS network_devices (
    id SERIAL PRIMARY KEY,
    ip_address VARCHAR(50) UNIQUE NOT NULL,
    mac_address VARCHAR(50),
    hostname VARCHAR(100),
    vendor VARCHAR(100),
    device_type VARCHAR(50) DEFAULT 'other',
    is_online BOOLEAN DEFAULT TRUE,
    latency_ms DOUBLE PRECISION DEFAULT 2.5,
    last_seen TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
