
-- =============================================================
-- USER SERVICE — PostgreSQL Schema
-- Database: user_db
-- =============================================================

SET SEARCH_PATH="users"

CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS "citext";     -- case-insensitive text for emails

-- -------------------------------------------------------------
-- ENUM types
-- -------------------------------------------------------------
CREATE TYPE user_status   AS ENUM ('active', 'locked', 'suspended', 'deleted');
CREATE TYPE auth_provider AS ENUM ('local', 'google', 'apple', 'facebook');
CREATE TYPE address_type  AS ENUM ('shipping', 'billing', 'both');

-- -------------------------------------------------------------
-- users
-- -------------------------------------------------------------
CREATE TABLE users (
    id                  UUID          PRIMARY KEY DEFAULT gen_random_uuid(),
    email               CITEXT        NOT NULL UNIQUE,
    phone               VARCHAR(20),                          -- E.164 format e.g. +14155552671
    password_hash       TEXT,                                 -- bcrypt hash; NULL for OAuth-only accounts
    first_name          VARCHAR(100)  NOT NULL,
    last_name           VARCHAR(100)  NOT NULL,
    status              user_status   NOT NULL DEFAULT 'active',
    email_verified      BOOLEAN       NOT NULL DEFAULT FALSE,
    phone_verified      BOOLEAN       NOT NULL DEFAULT FALSE,
    auth_provider       auth_provider NOT NULL DEFAULT 'local',
    provider_user_id    TEXT,                                 -- external OAuth subject ID
    avatar_url          TEXT,
    locale              VARCHAR(10)   NOT NULL DEFAULT 'en-US',
    timezone            VARCHAR(50)   NOT NULL DEFAULT 'UTC',
    failed_login_count  SMALLINT      NOT NULL DEFAULT 0,
    locked_until        TIMESTAMPTZ,
    last_login_at       TIMESTAMPTZ,
    created_at          TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ                           -- soft-delete; NULL = active
);

CREATE INDEX idx_users_email        ON users (email);
CREATE INDEX idx_users_phone        ON users (phone) WHERE phone IS NOT NULL;
CREATE INDEX idx_users_status       ON users (status);
CREATE INDEX idx_users_deleted_at   ON users (deleted_at) WHERE deleted_at IS NOT NULL;

-- -------------------------------------------------------------
-- user_addresses
-- -------------------------------------------------------------
CREATE TABLE user_addresses (
    id              UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID         NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    type            address_type NOT NULL DEFAULT 'shipping',
    is_default      BOOLEAN      NOT NULL DEFAULT FALSE,
    label           VARCHAR(50),                  -- e.g. "Home", "Office"
    recipient_name  VARCHAR(200) NOT NULL,
    line1           VARCHAR(255) NOT NULL,
    line2           VARCHAR(255),
    city            VARCHAR(100) NOT NULL,
    state           VARCHAR(100),
    postal_code     VARCHAR(20)  NOT NULL,
    country_code    CHAR(2)      NOT NULL,         -- ISO 3166-1 alpha-2
    phone           VARCHAR(20),
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_user_addresses_user_id    ON user_addresses (user_id);
CREATE INDEX idx_user_addresses_is_default ON user_addresses (user_id, is_default) WHERE is_default = TRUE;

-- Only one default address per (user, type)
CREATE UNIQUE INDEX uq_user_address_default
    ON user_addresses (user_id, type)
    WHERE is_default = TRUE;

-- Max 10 addresses per user enforced at application layer; DB constraint as safety:
-- (enforced via trigger or application logic)

-- -------------------------------------------------------------
-- email_verifications
-- -------------------------------------------------------------
CREATE TABLE email_verifications (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    token       TEXT        NOT NULL UNIQUE,    -- secure random token
    new_email   CITEXT      NOT NULL,           -- the email being verified (may differ from current)
    expires_at  TIMESTAMPTZ NOT NULL,
    used_at     TIMESTAMPTZ,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_email_verif_token   ON email_verifications (token);
CREATE INDEX idx_email_verif_user_id ON email_verifications (user_id);

-- -------------------------------------------------------------
-- password_reset_tokens
-- -------------------------------------------------------------
CREATE TABLE password_reset_tokens (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    token_hash  TEXT        NOT NULL UNIQUE,    -- SHA-256 hash of the raw token
    expires_at  TIMESTAMPTZ NOT NULL,
    used_at     TIMESTAMPTZ,
    ip_address  INET,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_pwd_reset_user_id ON password_reset_tokens (user_id);

-- -------------------------------------------------------------
-- user_sessions  (complementary to Redis; used for audit / forced logout)
-- -------------------------------------------------------------
CREATE TABLE user_sessions (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    refresh_token   TEXT        NOT NULL UNIQUE,   -- stored as hash in Redis; full token here for revocation
    device_info     JSONB,                          -- {user_agent, device_type, os, app_version}
    ip_address      INET,
    last_active_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at      TIMESTAMPTZ NOT NULL,
    revoked_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_user_sessions_user_id    ON user_sessions (user_id);
CREATE INDEX idx_user_sessions_expires_at ON user_sessions (expires_at);

-- -------------------------------------------------------------
-- notification_preferences  (owned by User Service; read by Notification Service)
-- -------------------------------------------------------------
CREATE TABLE notification_preferences (
    user_id             UUID    PRIMARY KEY REFERENCES users (id) ON DELETE CASCADE,
    email_order         BOOLEAN NOT NULL DEFAULT TRUE,
    email_marketing     BOOLEAN NOT NULL DEFAULT FALSE,
    sms_order           BOOLEAN NOT NULL DEFAULT TRUE,
    sms_marketing       BOOLEAN NOT NULL DEFAULT FALSE,
    push_order          BOOLEAN NOT NULL DEFAULT TRUE,
    push_marketing      BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- -------------------------------------------------------------
-- Trigger: keep updated_at current
-- -------------------------------------------------------------
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_user_addresses_updated_at
    BEFORE UPDATE ON user_addresses
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
