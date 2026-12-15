"""Bộ dữ liệu demo dùng chung: example trong OpenAPI (Prompt 1.4) và MSW mock (Phase 2).

Một nguồn duy nhất để mọi example nhất quán với nhau (cùng UUID, cùng tên, cùng số liệu).
Xuất ra contracts/examples/demo-dataset.json bởi gen_openapi.py.
"""
from __future__ import annotations

KIND = {k: idx + 1 for idx, k in enumerate("""
user server package package_version account website domain certificate database database_user
sftp ssh_key cron snapshot job restore wordpress notification dns_zone dns_record migration purge
backup_destination backup_policy firewall_rule security_event malware_scan quarantine container compose
audit alert_rule alert api_token session registry upload lifecycle enrollment cron_run software
uptime_check impersonation scope channel git_repository git_deployment dns_provider terminal malware_finding waf_event fim_change
backup_repository backup_verification wp_update notification_channel notification_delivery
import import_item""".split())}


def u(kind: str, n: int) -> str:
    """UUID v7 cố định, đọc được: 01938a<kind>-<n>-7000-8000-<kind><n>."""
    k = KIND[kind]
    return f"01938a{k:02x}-{n:04x}-7000-8000-{k:06x}{n:06x}"


T0 = "2026-11-18T09:30:00+07:00"
T1 = "2026-11-19T14:05:00+07:00"
T2 = "2026-11-20T08:15:00+07:00"
EXP = "2027-02-16T07:00:00+07:00"


def ts(created=T0, updated=T1):
    return {"created_at": created, "updated_at": updated}


def do(status="ready", spec=3, obs=3, drift=None, at=T2):
    return {"status": status, "spec_version": spec, "observed_version": obs, "drift": drift, "observed_at": at}


# ---------------------------------------------------------------- người dùng
USERS = [
    {"uuid": u("user", 1), "realm": "admin", "name": "Quản trị hệ thống", "email": "superadmin@itso.local",
     "role": "SUPER_ADMIN", "status": "active", "mfa_enabled": True, "locale": "vi",
     "timezone": "Asia/Ho_Chi_Minh", "last_login_at": T2, **ts()},
    {"uuid": u("user", 2), "realm": "admin", "name": "Trần Minh", "email": "minh.tran@itso.local",
     "role": "ADMIN", "status": "active", "mfa_enabled": True, "locale": "vi",
     "timezone": "Asia/Ho_Chi_Minh", "last_login_at": T1, **ts()},
    {"uuid": u("user", 3), "realm": "portal", "name": "Công ty An Phát", "email": "it@anphat.vn",
     "role": "USER", "status": "active", "mfa_enabled": True, "locale": "vi",
     "timezone": "Asia/Ho_Chi_Minh", "last_login_at": T2, **ts()},
    {"uuid": u("user", 4), "realm": "portal", "name": "Phòng Marketing", "email": "marketing@itso.vn",
     "role": "USER", "status": "active", "mfa_enabled": False, "locale": "vi",
     "timezone": "Asia/Ho_Chi_Minh", "last_login_at": T1, **ts()},
    {"uuid": u("user", 5), "realm": "portal", "name": "Lê Hoa", "email": "hoa.le@example.vn",
     "role": "USER", "status": "locked", "mfa_enabled": False, "locale": "en",
     "timezone": "Asia/Ho_Chi_Minh", "last_login_at": None, **ts()},
]


def user_ref(idx):
    x = USERS[idx]
    return {"uuid": x["uuid"], "name": x["name"], "email": x["email"]}


# ---------------------------------------------------------------- server
SERVERS = [
    {"uuid": u("server", 1), "name": "srv-hn-01", "hostname": "srv-hn-01.itso.local",
     "ip_addresses": ["10.10.1.11", "203.0.113.11"], "role_tags": ["web", "db"],
     "os": "Ubuntu 24.04.1 LTS", "kernel": "6.8.0-48-generic", "agent_version": "0.1.0",
     "agent_connected": True, "accepting_new_accounts": True,
     "node_role": "all_in_one", "transport": "local", "connection": "online", "last_seen_at": T2, "cert": None,
     "resources": {"cpu_cores": 16, "ram_mb": 65536, "disk_mb": 1907729, "cpu_pct": 37.5,
                   "ram_used_mb": 28100, "disk_used_mb": 812400, "load_1m": 2.31, "uptime_sec": 3888000},
     "account_count": 2, "platform": {"quota_mode": "kernel", "cgroup_v2": True, "systemd": True, "arch": "amd64", "agent_mode": "real", "facts_at": T2}, **do(), **ts()},
    {"uuid": u("server", 2), "name": "srv-hn-02", "hostname": "srv-hn-02.itso.local",
     "ip_addresses": ["10.10.1.12"], "role_tags": ["web"],
     "os": "Ubuntu 24.04.1 LTS", "kernel": "6.8.0-48-generic", "agent_version": "0.1.0",
     "agent_connected": True, "accepting_new_accounts": True,
     "node_role": "node", "transport": "mtls", "connection": "online", "last_seen_at": T2,
     "cert": {"fingerprint_sha256": "4be1c09f2d7a5e3816c0b9a4f27d8e15c6a3b0f94d21e78a5c36b9d0e1f2a473",
              "not_before": "2026-11-10T08:00:00+07:00", "not_after": "2026-12-10T08:00:00+07:00",
              "rotated_at": "2026-11-10T08:00:00+07:00"},
     "resources": {"cpu_cores": 8, "ram_mb": 32768, "disk_mb": 953674, "cpu_pct": 12.0,
                   "ram_used_mb": 6200, "disk_used_mb": 120300, "load_1m": 0.42, "uptime_sec": 864000},
     "account_count": 0, "platform": {"quota_mode": "soft", "cgroup_v2": True, "systemd": True, "arch": "amd64", "agent_mode": "real", "facts_at": T2}, **do(spec=1, obs=1), **ts()},
    {"uuid": u("server", 3), "name": "srv-hcm-01", "hostname": "srv-hcm-01.itso.local",
     "ip_addresses": ["10.20.1.21"], "role_tags": ["web", "backup"],
     "os": "Ubuntu 24.04.1 LTS", "kernel": "6.8.0-45-generic", "agent_version": "0.1.0",
     "agent_connected": False, "accepting_new_accounts": False,
     "node_role": "node", "transport": "mtls", "connection": "unreachable", "last_seen_at": "2026-11-20T06:41:00+07:00",
     "cert": {"fingerprint_sha256": "9d3f7a21c84b0e65f1a2d9c7b36e40f8a5d12c9e7b04f6a3d81e2c5b9f07a614",
              "not_before": "2026-10-28T09:00:00+07:00", "not_after": "2026-11-27T09:00:00+07:00",
              "rotated_at": "2026-10-28T09:00:00+07:00"},
     "resources": {"cpu_cores": 8, "ram_mb": 16384, "disk_mb": 476837, "cpu_pct": 81.2,
                   "ram_used_mb": 14900, "disk_used_mb": 431000, "load_1m": 6.8, "uptime_sec": 1728000},
     "account_count": 2, "platform": None,
     **do(status="degraded", spec=5, obs=4, drift={"nginx.global": "observed khác desired (worker_connections)"}),
     **ts()},
]


def server_ref(idx):
    x = SERVERS[idx]
    return {"uuid": x["uuid"], "name": x["name"]}


# ---------------------------------------------------------------- gói
def limits(disk, inode, cpu, ram, tasks, php, sites, alias, sub, dbs, dbu, ftp, cron, backup, ssh, phpv):
    return {"disk_mb": disk, "inode_limit": inode, "cpu_percent": cpu, "ram_mb": ram, "tasks_max": tasks,
            "php_workers_max": php, "io_weight": 100, "io_read_bps": None, "io_write_bps": None,
            "website_limit": sites, "alias_domain_limit": alias, "subdomain_limit": sub, "database_limit": dbs,
            "db_user_limit": dbu, "ftp_limit": ftp, "cron_limit": cron, "cron_min_interval_min": 5,
            "backup_quota_mb": backup, "backup_retention": {"daily": 7, "weekly": 4, "monthly": 3},
            "ssh_allowed": ssh, "php_versions": phpv, "retention_days_after_terminate": 30}


PACKAGES = [
    {"uuid": u("package", 1), "code": "basic", "name": "Basic", "description": "Website giới thiệu, blog nội bộ",
     "current_version": 2, "is_active": True, "account_count": 1,
     "limits": limits(5120, 150000, 100, 1024, 128, 4, 2, 5, 5, 2, 2, 2, 3, 10240, False, ["8.2", "8.3"]),
     **ts()},
    {"uuid": u("package", 2), "code": "business", "name": "Business", "description": "Website doanh nghiệp, shop nhỏ",
     "current_version": 1, "is_active": True, "account_count": 2,
     "limits": limits(20480, 400000, 200, 4096, 256, 10, 10, 20, 20, 10, 10, 5, 10, 40960, True,
                      ["8.1", "8.2", "8.3"]), **ts()},
    {"uuid": u("package", 3), "code": "pro", "name": "Pro", "description": "Ứng dụng lớn, nhiều website",
     "current_version": 1, "is_active": True, "account_count": 0,
     "limits": limits(102400, 2000000, 400, 8192, 512, 24, 50, 100, 100, 50, 50, 20, 30, 204800, True,
                      ["8.1", "8.2", "8.3", "8.4"]), **ts()},
]

PACKAGE_VERSIONS = [
    {"uuid": u("package_version", 1), "package_uuid": PACKAGES[0]["uuid"], "version": 1,
     "limits": limits(3072, 100000, 100, 1024, 128, 4, 1, 3, 3, 1, 1, 1, 2, 5120, False, ["8.2", "8.3"]),
     "account_count": 0, "created_by": user_ref(0), "created_at": "2026-10-01T10:00:00+07:00"},
    {"uuid": u("package_version", 2), "package_uuid": PACKAGES[0]["uuid"], "version": 2,
     "limits": PACKAGES[0]["limits"], "account_count": 1, "created_by": user_ref(0), "created_at": T0},
    {"uuid": u("package_version", 3), "package_uuid": PACKAGES[1]["uuid"], "version": 1,
     "limits": PACKAGES[1]["limits"], "account_count": 2, "created_by": user_ref(0), "created_at": T0},
]


def pkg_ref(idx, ver):
    x = PACKAGES[idx]
    return {"uuid": x["uuid"], "code": x["code"], "name": x["name"], "version": ver}


# ---------------------------------------------------------------- hosting account
def usage(disk, inode, cpu, ram, sites, dbs, ftp, cron, backup, pkg_idx):
    lim = PACKAGES[pkg_idx]["limits"]
    return {"disk_mb": {"used": disk, "limit": lim["disk_mb"]},
            "inodes": {"used": inode, "limit": lim["inode_limit"]},
            "cpu_percent": {"used": cpu, "limit": lim["cpu_percent"]},
            "ram_mb": {"used": ram, "limit": lim["ram_mb"]},
            "websites": {"used": sites, "limit": lim["website_limit"]},
            "databases": {"used": dbs, "limit": lim["database_limit"]},
            "ftp_accounts": {"used": ftp, "limit": lim["ftp_limit"]},
            "cron_jobs": {"used": cron, "limit": lim["cron_limit"]},
            "backup_mb": {"used": backup, "limit": lim["backup_quota_mb"]},
            "bandwidth_mb_30d": 48213, "measured_at": T2}


ACCOUNTS = [
    {"uuid": u("account", 1), "username": "anphat", "server": server_ref(0), "package": pkg_ref(1, 1),
     "owner": user_ref(2), "uid": 20001, "home_path": "/home/anphat", "lifecycle_state": "active",
     "suspended_reason": None, "terminated_at": None, "purge_after": None, "legal_hold": False,
     "usage": usage(8420, 120400, 35, 1830, 2, 2, 1, 2, 12800, 1), **do(), **ts()},
    {"uuid": u("account", 2), "username": "mktitso", "server": server_ref(0), "package": pkg_ref(0, 2),
     "owner": user_ref(3), "uid": 20002, "home_path": "/home/mktitso", "lifecycle_state": "active",
     "suspended_reason": None, "terminated_at": None, "purge_after": None, "legal_hold": False,
     "usage": usage(4710, 140100, 22, 610, 1, 1, 1, 1, 6100, 0), **do(), **ts()},
    {"uuid": u("account", 3), "username": "lehoa", "server": server_ref(2), "package": pkg_ref(1, 1),
     "owner": user_ref(4), "uid": 20001, "home_path": "/home/lehoa", "lifecycle_state": "suspended",
     "suspended_reason": "Website bị nhiễm mã độc, chờ làm sạch", "terminated_at": None, "purge_after": None,
     "legal_hold": False, "usage": usage(2100, 50300, 0, 0, 1, 1, 0, 0, 3000, 1), **do(status="suspended"),
     **ts()},
    {"uuid": u("account", 4), "username": "oldshop", "server": server_ref(2), "package": pkg_ref(1, 1),
     "owner": user_ref(2), "uid": 20003, "home_path": "/home/oldshop", "lifecycle_state": "terminated",
     "suspended_reason": None, "terminated_at": "2026-10-15T10:00:00+07:00",
     "purge_after": "2026-11-14T10:00:00+07:00", "legal_hold": False,
     "usage": usage(950, 21000, 0, 0, 0, 0, 0, 0, 1200, 1), **do(status="suspended"), **ts()},
]


def acc_ref(idx):
    x = ACCOUNTS[idx]
    return {"uuid": x["uuid"], "username": x["username"]}


LIFECYCLE = [
    {"uuid": u("lifecycle", 1), "from_state": None, "to_state": "pending", "reason": "Tạo account",
     "actor": user_ref(0), "job_uuid": None, "at": "2026-10-05T09:00:00+07:00"},
    {"uuid": u("lifecycle", 2), "from_state": "pending", "to_state": "provisioning", "reason": None,
     "actor": user_ref(0), "job_uuid": u("job", 1), "at": "2026-10-05T09:00:02+07:00"},
    {"uuid": u("lifecycle", 3), "from_state": "provisioning", "to_state": "active", "reason": None,
     "actor": None, "job_uuid": u("job", 1), "at": "2026-10-05T09:01:10+07:00"},
]

# ---------------------------------------------------------------- website & domain
WEBSITES = [
    {"uuid": u("website", 1), "hosting_account": acc_ref(0), "server": server_ref(0), "primary_domain": "anphat.vn",
     "type": "php", "document_root": "public", "php_version": "8.3", "ssl_mode": "acme", "waf_enabled": True,
     "domains_count": 2, "certificate_expires_at": EXP, **do(), **ts()},
    {"uuid": u("website", 2), "hosting_account": acc_ref(0), "server": server_ref(0),
     "primary_domain": "shop.anphat.vn", "type": "php", "document_root": "public", "php_version": "8.2",
     "ssl_mode": "acme", "waf_enabled": True, "domains_count": 1, "certificate_expires_at": EXP, **do(), **ts()},
    {"uuid": u("website", 3), "hosting_account": acc_ref(1), "server": server_ref(0),
     "primary_domain": "marketing.itso.vn", "type": "static", "document_root": "public/dist", "php_version": None,
     "ssl_mode": "acme", "waf_enabled": False, "domains_count": 1, "certificate_expires_at": EXP, **do(),
     **ts()},
    {"uuid": u("website", 4), "hosting_account": acc_ref(2), "server": server_ref(2), "primary_domain": "lehoa.blog",
     "type": "php", "document_root": "public", "php_version": "8.1", "ssl_mode": "acme", "waf_enabled": True,
     "domains_count": 1, "certificate_expires_at": "2026-12-02T07:00:00+07:00", **do(status="suspended"),
     **ts()},
]


def site_ref(idx):
    x = WEBSITES[idx]
    return {"uuid": x["uuid"], "primary_domain": x["primary_domain"]}


DOMAINS = [
    {"uuid": u("domain", 1), "website": site_ref(0), "name": "anphat.vn", "type": "primary",
     "verified_at": T0, **ts()},
    {"uuid": u("domain", 2), "website": site_ref(0), "name": "www.anphat.vn", "type": "alias",
     "verified_at": T0, **ts()},
]

CERTS = [
    {"uuid": u("certificate", 1), "website": site_ref(0), "source": "acme", "domains": ["anphat.vn", "www.anphat.vn"],
     "issuer": "Let's Encrypt R11", "not_before": "2026-11-18T07:00:00+07:00", "not_after": EXP,
     "auto_renew": True, "status": "valid", **ts()},
    {"uuid": u("certificate", 2), "website": site_ref(3), "source": "acme", "domains": ["lehoa.blog"],
     "issuer": "Let's Encrypt R10", "not_before": "2026-09-03T07:00:00+07:00",
     "not_after": "2026-12-02T07:00:00+07:00", "auto_renew": True, "status": "expiring", **ts()},
]

DATABASES = [
    {"uuid": u("database", 1), "hosting_account": acc_ref(0), "server": server_ref(0), "engine": "mariadb",
     "name": "anphat_web", "size_mb": 412.5, "charset": "utf8mb4", "users": ["anphat_web"], **do(), **ts()},
    {"uuid": u("database", 2), "hosting_account": acc_ref(0), "server": server_ref(0), "engine": "mariadb",
     "name": "anphat_shop", "size_mb": 1280.0, "charset": "utf8mb4", "users": ["anphat_shop"], **do(), **ts()},
    {"uuid": u("database", 3), "hosting_account": acc_ref(1), "server": server_ref(0), "engine": "postgresql",
     "name": "mktitso_cms", "size_mb": 96.2, "charset": "UTF8", "users": ["mktitso_cms"], **do(), **ts()},
]

DB_USERS = [
    {"uuid": u("database_user", 1), "hosting_account": acc_ref(0), "engine": "mariadb", "username": "anphat_web",
     "host": "localhost", "max_connections": 10, "grants": [{"database": "anphat_web", "privileges": ["ALL"]}], **do(), **ts()},
    {"uuid": u("database_user", 2), "hosting_account": acc_ref(0), "engine": "mariadb", "username": "anphat_shop",
     "host": "localhost", "max_connections": 10, "grants": [{"database": "anphat_shop", "privileges": ["SELECT", "INSERT", "UPDATE",
                                                                                 "DELETE"]}], **do(), **ts()},
]

FILES = [
    {"name": "public", "path": "sites/anphat.vn/public", "type": "dir", "size": 4096, "mode": "0750",
     "owner": "anphat", "modified_at": T1},
    {"name": "index.php", "path": "sites/anphat.vn/public/index.php", "type": "file", "size": 1734,
     "mode": "0640", "owner": "anphat", "modified_at": T1},
    {"name": ".env", "path": "sites/anphat.vn/.env", "type": "file", "size": 912, "mode": "0600",
     "owner": "anphat", "modified_at": T0},
]

SFTP = [
    {"uuid": u("sftp", 1), "hosting_account": acc_ref(0), "username": "anphat", "protocol": "sftp",
     "root_path": ".", "read_only": False, "last_login_at": T1, **do(), **ts()},
    {"uuid": u("sftp", 2), "hosting_account": acc_ref(0), "username": "anphat_deploy", "protocol": "ftps",
     "root_path": "sites/anphat.vn", "read_only": False, "last_login_at": None, **do(), **ts()},
]

SSH_KEYS = [
    {"uuid": u("ssh_key", 1), "hosting_account": acc_ref(0), "name": "Laptop IT An Phát",
     "fingerprint": "SHA256:Qm9sZGx5IGdvIHdoZXJlIG5vIG9uZSBoYXMgZ29uZQ", "type": "ssh-ed25519",
     "last_used_at": T1, **ts()},
]

CRON = [
    {"uuid": u("cron", 1), "hosting_account": acc_ref(0), "website": site_ref(0), "schedule": "*/15 * * * *",
     "command": "php artisan schedule:run", "working_dir": "sites/anphat.vn", "php_version": "8.3",
     "enabled": True, "timeout_sec": 3600, "last_run_at": T2, "last_status": "succeeded", **do(), **ts()},
    {"uuid": u("cron", 2), "hosting_account": acc_ref(0), "website": site_ref(1), "schedule": "0 2 * * *",
     "command": "php bin/cleanup.php", "working_dir": "sites/shop.anphat.vn", "php_version": "8.2",
     "enabled": True, "timeout_sec": 3600, "last_run_at": "2026-11-20T02:00:00+07:00", "last_status": "failed", **do(), **ts()},
]

CRON_RUNS = [
    {"uuid": u("cron_run", 1), "started_at": T2, "finished_at": "2026-11-20T08:15:03+07:00", "exit_code": 0,
     "status": "succeeded", "output_tail": "Running scheduled command: emails:send"},
]

DNS_PROVIDERS = [
    {"uuid": u("dns_provider", 1), "type": "cloudflare", "name": "Cloudflare IT", "zones_count": 1,
     "account_label": "IT An Phát", **ts()},
]

DNS_ZONES = [
    {"uuid": u("dns_zone", 1), "name": "anphat.vn", "provider": "cloudflare", "hosting_account": acc_ref(0),
     "records_count": 6, **ts()},
]

DNS_RECORDS = [
    {"uuid": u("dns_record", 1), "type": "A", "name": "@", "content": "203.0.113.11", "ttl": 300, "proxied": False},
    {"uuid": u("dns_record", 2), "type": "CNAME", "name": "www", "content": "anphat.vn", "ttl": 300,
     "proxied": False},
    {"uuid": u("dns_record", 3), "type": "MX", "name": "@", "content": "mx.anphat.vn", "ttl": 3600,
     "priority": 10, "proxied": False},
]

# ---------------------------------------------------------------- backup
BACKUP_DESTS = [
    {"uuid": u("backup_destination", 1), "name": "Local srv-hn-01", "type": "local", "hosting_account": None,
     "append_only": False, "immutable_days": None, "config": {"path": "/var/backups/itso"},
     "used_mb": 412000, "last_check_at": T2, "last_check_ok": True, **ts()},
    {"uuid": u("backup_destination", 2), "name": "S3 Object Lock (offsite)", "type": "s3", "hosting_account": None,
     "append_only": True, "immutable_days": 30,
     "config": {"endpoint": "https://s3.ap-southeast-1.example.com", "bucket": "itso-backup", "region": "ap-southeast-1"},
     "used_mb": 1830000, "last_check_at": T2, "last_check_ok": True, **ts()},
]

BACKUP_POLICIES = [
    {"uuid": u("backup_policy", 1), "name": "Hằng ngày, tất cả account", "scope_type": "all_accounts",
     "scope_uuid": None, "schedule": "0 1 * * *", "destination_uuids": [BACKUP_DESTS[0]["uuid"], BACKUP_DESTS[1]["uuid"]],
     "retention": {"daily": 7, "weekly": 4, "monthly": 6}, "enabled": True, "last_run_at": "2026-11-20T01:00:00+07:00",
     "last_status": "succeeded", **ts()},
]

SNAPSHOTS = [
    {"uuid": u("snapshot", 1), "hosting_account": acc_ref(0), "destination": {"uuid": BACKUP_DESTS[1]["uuid"],
                                                                           "name": BACKUP_DESTS[1]["name"]},
     "scope_type": "hosting_account", "restic_snapshot_id": "4f2a9c1e", "size_mb": 12800.4,
     "taken_at": "2026-11-20T01:12:00+07:00", "verified_at": "2026-11-20T03:00:00+07:00",
     "contents": ["files", "databases", "config"], "tags": ["daily"]},
    {"uuid": u("snapshot", 2), "hosting_account": acc_ref(3), "destination": {"uuid": BACKUP_DESTS[1]["uuid"],
                                                                           "name": BACKUP_DESTS[1]["name"]},
     "scope_type": "hosting_account", "restic_snapshot_id": "a91b03dd", "size_mb": 1200.0,
     "taken_at": "2026-10-15T10:05:00+07:00", "verified_at": "2026-10-15T11:00:00+07:00",
     "contents": ["files", "databases", "config"], "tags": ["final", "pre-purge"]},
]

RESTORES = [
    {"uuid": u("restore", 1), "snapshot_uuid": SNAPSHOTS[0]["uuid"], "hosting_account": acc_ref(0),
     "target_server": server_ref(0), "mode": "new", "items": ["files:sites/anphat.vn"], "state": "succeeded",
     "job_uuid": u("job", 4), "requested_by": user_ref(2), "created_at": T1, "finished_at": T1},
]

BACKUP_REPOS: list = []
BACKUP_VERIFICATIONS: list = []
BACKUP_OVERVIEW: dict = {}
# Bộ khôi phục (demo): giá trị giả, chỉ để minh họa định dạng.
RECOVERY_KIT = {
    "destination": {"uuid": BACKUP_DESTS[1]["uuid"], "name": BACKUP_DESTS[1]["name"], "type": "s3",
                    "config": BACKUP_DESTS[1]["config"]},
    "repositories": [
        {"label": "server srv-hn-01", "path": "itso/01938a02-0001-7000-8000-000002000001/server",
         "password": "demo-Rk7-panel-9fQ2-xV4m-T8sL-3bNw"},
        {"label": "account anphat", "path": "itso/01938a02-0001-7000-8000-000002000001/acct-" + ACCOUNTS[0]["uuid"],
         "password": "demo-Hp3-acct-2mZ8-qW6r-K1vD-7cYe"},
    ],
    "panel_public_key": "age1demo0itso0panel0public0key0xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "panel_private_key": "AGE-SECRET-KEY-1DEMO0ITSO0PANEL0PRIVATE0KEY0XXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    "first_view": True, "generated_at": T2,
}
SETUP_RESTORE_CANDIDATES = [
    {"snapshot_id": "6b3e91f0", "taken_at": "2026-11-15T02:31:00+07:00", "panel_version": "0.1.0-alpha",
     "hostname": "srv-hn-01", "accounts": None, "size_mb": 92.6},
    {"snapshot_id": "61f0a2c4", "taken_at": "2026-11-08T02:31:00+07:00", "panel_version": "0.1.0-alpha",
     "hostname": "srv-hn-01", "accounts": 10, "size_mb": 88.1},
    {"snapshot_id": "5e77d013", "taken_at": "2026-11-01T02:30:00+07:00", "panel_version": "0.0.9",
     "hostname": "srv-hn-01", "accounts": 10, "size_mb": 85.9},
]

# ---------------------------------------------------------------- migration & purge
MIGRATIONS = [
    {"uuid": u("migration", 1), "hosting_account": acc_ref(2), "source_server": server_ref(2),
     "target_server": server_ref(1), "state": "verifying", "bytes_synced": 2201000000, "downtime_sec": None,
     "downtime_estimate_sec": 95,
     "verification": [
         {"kind": "files", "name": "sites/", "ok": True, "detail": "50.300 file, sha256 khớp"},
         {"kind": "database", "name": "lehoa_wp", "ok": True, "detail": "12 bảng, 48.211 dòng, checksum khớp"},
         {"kind": "ownership", "name": "lehoa.vn", "ok": True, "detail": "Chủ sở hữu file đúng UID account"},
         {"kind": "cron", "name": "cron", "ok": True, "detail": "2 job"},
         {"kind": "ownership", "name": "UID", "ok": True, "detail": "Giữ UID 20004"}],
     "dns": {"mode": "auto", "zone": "lehoa.vn",
             "records": [{"type": "A", "name": "lehoa.vn", "value": "10.10.1.12"},
                         {"type": "A", "name": "www.lehoa.vn", "value": "10.10.1.12"}]},
     "job_uuid": u("job", 3), "requested_by": user_ref(0), "cutover_at": None, "cleanup_after": None, "error": None,
     **ts()},
]

PURGES = [
    {"uuid": u("purge", 1), "hosting_account": acc_ref(3), "requested_by": user_ref(0), "confirmed_by": None,
     "final_backup_snapshot_uuid": SNAPSHOTS[1]["uuid"], "backup_verified_at": "2026-10-15T11:00:00+07:00",
     "scheduled_for": "2026-11-14T10:00:00+07:00", "completed_at": None, "objects": [], **ts()},
]

# ---------------------------------------------------------------- jobs
JOBS = [
    {"uuid": u("job", 1), "type": "hosting_account.create", "state": "succeeded", "progress": 100,
     "resource": {"type": "hosting_account", "uuid": ACCOUNTS[0]["uuid"]},
     "steps": [{"seq": 1, "op": "account.ensure", "state": "succeeded", "started_at": T0, "finished_at": T0},
               {"seq": 2, "op": "quota.apply", "state": "succeeded", "started_at": T0, "finished_at": T0},
               {"seq": 3, "op": "php.pool.apply", "state": "succeeded", "started_at": T0, "finished_at": T0}],
     "attempts": 1, "max_attempts": 3, "timeout_sec": 600, "error": None, "server": server_ref(0),
     "requested_by": user_ref(0), "created_at": T0, "started_at": T0, "finished_at": T0,
     "links": {"self": f"/api/v1/admin/jobs/{u('job', 1)}", "events": f"/api/v1/admin/jobs/{u('job', 1)}/events"}},
    {"uuid": u("job", 2), "type": "website.create", "state": "running", "progress": 60,
     "resource": {"type": "website", "uuid": WEBSITES[1]["uuid"]},
     "steps": [{"seq": 1, "op": "fs.site_layout.ensure", "state": "succeeded", "started_at": T2, "finished_at": T2},
               {"seq": 2, "op": "php.pool.apply", "state": "succeeded", "started_at": T2, "finished_at": T2},
               {"seq": 3, "op": "nginx.vhost.apply", "state": "running", "started_at": T2, "finished_at": None},
               {"seq": 4, "op": "cert.issue", "state": "pending", "started_at": None, "finished_at": None}],
     "attempts": 1, "max_attempts": 3, "timeout_sec": 600, "error": None, "server": server_ref(0),
     "requested_by": user_ref(2), "created_at": T2, "started_at": T2, "finished_at": None,
     "links": {"self": f"/api/v1/admin/jobs/{u('job', 2)}", "events": f"/api/v1/admin/jobs/{u('job', 2)}/events"}},
]

JOB_LOGS = [
    {"seq": 3, "at": T2, "level": "info", "message": "Áp dụng vhost shop.anphat.vn, nginx -t OK"},
    {"seq": 3, "at": T2, "level": "info", "message": "Reload nginx"},
]

# ---------------------------------------------------------------- bảo mật
SECURITY_OVERVIEW = {
    "score": 82, "grade": "B",
    "checks": [
        {"key": "ssh_password_auth", "title": "Tắt đăng nhập SSH bằng mật khẩu", "status": "pass", "severity": "high"},
        {"key": "admin_mfa", "title": "MFA cho mọi quản trị viên", "status": "pass", "severity": "critical"},
        {"key": "backup_offsite", "title": "Backup offsite bất biến", "status": "pass", "severity": "high"},
        {"key": "waf_all_sites", "title": "WAF bật cho mọi website PHP", "status": "warn", "severity": "medium"},
        {"key": "kernel_updates", "title": "Kernel có bản cập nhật bảo mật", "status": "fail", "severity": "high"},
    ],
    "events_24h": {"critical": 0, "high": 2, "medium": 5, "low": 31},
    "blocked_ips_24h": 148, "malware_findings_open": 1, "updated_at": T2,
}

FIREWALL_RULES = [
    {"uuid": u("firewall_rule", 1), "priority": 10, "action": "accept", "direction": "in", "protocol": "tcp",
     "ports": "22", "source": "10.10.0.0/16", "comment": "SSH chỉ từ mạng nội bộ", "enabled": True, **ts()},
    {"uuid": u("firewall_rule", 2), "priority": 20, "action": "accept", "direction": "in", "protocol": "tcp",
     "ports": "80,443", "source": "0.0.0.0/0", "comment": "Web", "enabled": True, **ts()},
    {"uuid": u("firewall_rule", 3), "priority": 30, "action": "accept", "direction": "in", "protocol": "tcp",
     "ports": "8443", "source": "10.10.0.0/16", "comment": "Admin Panel", "enabled": True, **ts()},
    {"uuid": u("firewall_rule", 4), "priority": 40, "action": "accept", "direction": "in", "protocol": "tcp",
     "ports": "20001", "source": "10.10.0.0/16", "comment": "Uptime Kuma (container)", "enabled": True, "scope": "docker", **ts()},
]
for _r in FIREWALL_RULES:
    _r.setdefault("scope", "host")

SECURITY_EVENTS = [
    {"uuid": u("security_event", 1), "type": "waf.block", "severity": "high", "server": server_ref(0),
     "website": site_ref(1), "source_ip": "198.51.100.23",
     "message": "Chặn SQL injection tại /search?q=", "acknowledged_at": None, "at": T2},
    {"uuid": u("security_event", 2), "type": "malware.found", "severity": "high", "server": server_ref(2),
     "website": site_ref(3), "source_ip": None,
     "message": "Phát hiện webshell wp-content/uploads/2026/11/x.php", "acknowledged_at": T1, "at": T1},
]

MALWARE_SCANS = [
    {"uuid": u("malware_scan", 1), "website": site_ref(3), "hosting_account": acc_ref(2), "engine": "clamav+yara",
     "state": "succeeded", "files_scanned": 18230, "findings": 1, "started_at": T1, "finished_at": T1},
]

QUARANTINE = [
    {"uuid": u("quarantine", 1), "hosting_account": acc_ref(2), "original_path": "sites/lehoa.blog/public/wp-content/uploads/2026/11/x.php",
     "sha256": "9f2c4a61b7e0d35a8c1f6e2b4d7a9c0e3f5b8d1a2c4e6f8091a3b5c7d9e1f203", "signature": "PHP.Webshell.Generic",
     "size": 5121, "quarantined_at": T1, "restored_at": None},
]

WAF = {"website": site_ref(0), "enabled": True, "mode": "block", "paranoia_level": 1,
       "rule_exclusions": ["942100"], "blocked_24h": 37, "updated_at": T1}

SSH_SETTINGS = {"port": 22, "password_authentication": False, "permit_root_login": "no",
                "allow_groups": ["itso-ssh"], "max_auth_tries": 3, "admin_keys": 2, "updated_at": T0}

FAIL2BAN = {"enabled": True, "jails": [
    {"name": "sshd", "enabled": True, "bantime_sec": 3600, "findtime_sec": 600, "maxretry": 5, "banned_count": 12},
    {"name": "itso-panel", "enabled": True, "bantime_sec": 1800, "findtime_sec": 300, "maxretry": 10,
     "banned_count": 3},
    {"name": "pure-ftpd", "enabled": True, "bantime_sec": 3600, "findtime_sec": 600, "maxretry": 5,
     "banned_count": 0}], "updated_at": T0}

# Phase 7.1 (D-76…D-80): xem trước/trạng thái tường lửa, IP bị cấm, sự kiện WAF, thay đổi FIM, điểm chi tiết.
FIREWALL_STATUS = {"server": server_ref(0), "state": "confirmed", "applied_at": T1, "rollback_at": None,
                   "applied_by": user_ref(0), "rules_active": 3}

FIREWALL_PREVIEW = {
    "server": server_ref(0), "rules_active": 3, "lockout_risk": False, "warnings": [],
    "ruleset": "table inet itso {\n  chain input {\n    type filter hook input priority 0; policy drop;\n"
               "    iif lo accept\n    ct state established,related accept\n"
               "    icmp type echo-request limit rate 10/second accept\n"
               "    tcp dport 22 ip saddr 10.10.0.0/16 accept comment \"SSH chỉ từ mạng nội bộ\"\n"
               "    tcp dport { 80, 443 } accept comment \"Web\"\n"
               "    tcp dport 8443 ip saddr 10.10.0.0/16 accept comment \"Admin Panel\"\n  }\n}\n",
}

FAIL2BAN_BANS = [
    {"server": server_ref(0), "jail": "sshd", "ip": "203.0.113.45", "banned_at": T2, "expires_at": "2026-11-20T09:15:00+07:00"},
    {"server": server_ref(0), "jail": "itso-panel", "ip": "198.51.100.77", "banned_at": T2, "expires_at": "2026-11-20T08:45:00+07:00"},
    {"server": server_ref(0), "jail": "sshd", "ip": "192.0.2.10", "banned_at": T1, "expires_at": None},
]

WAF_EVENTS = [
    {"uuid": u("waf_event", 1), "website": site_ref(0), "rule_id": 942100, "message": "SQL Injection Attack Detected via libinjection",
     "severity": "critical", "client_ip": "198.51.100.23", "method": "GET", "uri": "/search?q=1%27%20OR%201=1--",
     "action": "blocked", "at": T2},
    {"uuid": u("waf_event", 2), "website": site_ref(0), "rule_id": 941100, "message": "XSS Attack Detected via libinjection",
     "severity": "high", "client_ip": "203.0.113.9", "method": "POST", "uri": "/contact",
     "action": "blocked", "at": T2},
    {"uuid": u("waf_event", 3), "website": site_ref(0), "rule_id": 930120, "message": "OS File Access Attempt",
     "severity": "medium", "client_ip": "192.0.2.50", "method": "GET", "uri": "/index.php?f=/etc/passwd",
     "action": "detected", "at": T1},
]

FIM_CHANGES = [
    {"uuid": u("fim_change", 1), "server": server_ref(0), "path": "/etc/ssh/sshd_config.d/10-itso-hardening.conf",
     "change": "modified", "old_sha256": "1b4f0e9870cecd0e3d1b2f7b6a7a2a1e7d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0a",
     "new_sha256": "2c5a1f0981dfde1f4e2c3a8c7b8b3b2f8e5d4c3b2a1f0e9d8c7b6a5f4e3d2c1b", "detected_at": T2,
     "acknowledged_at": None},
    {"uuid": u("fim_change", 2), "server": server_ref(0), "path": "/usr/local/bin/backup-helper",
     "change": "added", "old_sha256": None,
     "new_sha256": "3d6b2a1092e0ef2a5f3d4b9d8c9c4c3a9f6e5d4c3b2a1f0e9d8c7b6a5f4e3d2c", "detected_at": T1,
     "acknowledged_at": T2},
]

SECURITY_SCORE = {
    "server": server_ref(0), "score": 82, "grade": "B", "computed_at": T2,
    "items": [
        {"key": "ssh_password_auth", "title": "Tắt đăng nhập SSH bằng mật khẩu", "weight": 15, "earned": 15, "status": "pass",
         "detail": "PasswordAuthentication no"},
        {"key": "ssh_root_login", "title": "Không cho root đăng nhập bằng mật khẩu", "weight": 10, "earned": 10, "status": "pass",
         "detail": "PermitRootLogin no"},
        {"key": "firewall_policy", "title": "Tường lửa mặc định chặn (policy drop)", "weight": 15, "earned": 15, "status": "pass",
         "detail": "table inet itso, 3 rule"},
        {"key": "fail2ban", "title": "Fail2ban chạy với jail sshd và panel", "weight": 10, "earned": 10, "status": "pass",
         "detail": "3 jail"},
        {"key": "admin_mfa", "title": "MFA cho mọi quản trị viên", "weight": 15, "earned": 15, "status": "pass",
         "detail": "4/4 quản trị viên"},
        {"key": "waf_all_sites", "title": "WAF bật cho mọi website PHP", "weight": 10, "earned": 5, "status": "warn",
         "detail": "3/6 website ở chế độ chặn"},
        {"key": "security_updates", "title": "Không còn bản cập nhật bảo mật chờ cài", "weight": 10, "earned": 0, "status": "fail",
         "detail": "4 gói, cần khởi động lại"},
        {"key": "fim_clean", "title": "Không có thay đổi FIM chưa xử lý", "weight": 5, "earned": 2, "status": "warn",
         "detail": "1 thay đổi"},
        {"key": "admin_allowlist", "title": "Admin Panel giới hạn theo IP allowlist", "weight": 10, "earned": 10, "status": "pass",
         "detail": "2 dải"},
    ],
}

IP_ALLOWLIST = {"entries": [{"cidr": "10.10.0.0/16", "note": "Mạng văn phòng HN"},
                            {"cidr": "10.20.0.0/16", "note": "Mạng văn phòng HCM"}], "updated_at": T0}

# ---------------------------------------------------------------- docker (Phase 10, D-94…D-98)
_DAEMON = {"default_bind_ip": "127.0.0.1", "userland_proxy": False, "live_restore": True, "log_max_size": "10m",
           "log_max_file": 3}
DOCKER_HOSTS = [
    {"server": server_ref(0), "state": "enabled", "engine_version": "27.5.1", "compose_version": "2.29.7",
     "api_version": "1.47", "daemon": _DAEMON,
     "checks": [{"key": "daemon_json", "ok": True, "detail": "ip=127.0.0.1, userland-proxy=false, live-restore=true"},
                {"key": "docker_group_empty", "ok": True, "detail": "Nhóm docker không có thành viên"},
                {"key": "docker_user_chain", "ok": True, "detail": "DOCKER-USER: 1 cổng mở, còn lại DROP từ eth0"},
                {"key": "socket_root_only", "ok": True, "detail": "/var/run/docker.sock root:root 0660"},
                {"key": "compose_plugin", "ok": True, "detail": "docker compose v2.29.7"}],
     "docker_group_members": [],
     "firewall": {"synced_at": T2, "open_ports": [{"port": 20031, "protocol": "tcp", "source": "10.10.0.0/16",
                                                   "note": "Uptime Kuma cho mạng văn phòng HN"}]},
     "port_range": {"from": 20000, "to": 29999}, "ports_allocated": 3,
     "counts": {"containers": 4, "running": 3, "images": 5, "volumes": 4, "projects": 3}, "observed_at": T2},
    {"server": server_ref(1), "state": "not_installed", "engine_version": None, "compose_version": None,
     "api_version": None, "daemon": _DAEMON, "checks": [], "docker_group_members": [],
     "firewall": {"synced_at": None, "open_ports": []}, "port_range": {"from": 20000, "to": 29999},
     "ports_allocated": 0, "counts": {"containers": 0, "running": 0, "images": 0, "volumes": 0, "projects": 0},
     "observed_at": T2},
]

CONTAINERS = [
    {"id": "3f9a1c2b7d4e", "name": "itso-redis-cache", "image": "redis:7.4-alpine", "state": "running",
     "status": "Up 3 days", "ports": ["127.0.0.1:20011->6379/tcp"], "compose_project": "cache",
     "cpu_pct": 0.8, "mem_mb": 42.0, "mem_limit_mb": 256.0, "health": "healthy", "created_at": T0},
    {"id": "8b2e4d6f1a3c", "name": "metabase", "image": "metabase/metabase:v0.50.0", "state": "exited",
     "status": "Exited (137) 2 hours ago", "ports": [], "compose_project": "bi", "cpu_pct": 0.0, "mem_mb": 0.0,
     "mem_limit_mb": 1024.0, "health": None, "created_at": T0},
    {"id": "c4d5e6f7a8b9", "name": "bi-postgres", "image": "postgres:16-alpine", "state": "running",
     "status": "Up 2 days", "ports": [], "compose_project": "bi", "cpu_pct": 0.3, "mem_mb": 61.5,
     "mem_limit_mb": 512.0, "health": "healthy", "created_at": T0},
    {"id": "d1e2f3a4b5c6", "name": "uptime-kuma", "image": "louislam/uptime-kuma:1.23.16", "state": "running",
     "status": "Up 20 hours (healthy)", "ports": ["127.0.0.1:20031->3001/tcp"], "compose_project": "status",
     "cpu_pct": 1.6, "mem_mb": 118.0, "mem_limit_mb": 512.0, "health": "healthy", "created_at": T1},
]

def _finding(rule, msg, path, service="app", severity="error", overridable=True):
    return {"rule": rule, "severity": severity, "service": service, "path": path, "message": msg,
            "overridable": overridable}


COMPOSE = [
    {"uuid": u("compose", 1), "server": server_ref(0), "name": "cache", "status": "running", "services": 1,
     "revision": 3, "template": None,
     "validation": {"ok": True, "findings": [],
                    "rewrites": [{"service": "redis", "path": "services.redis.ports[0]", "before": "6380:6379",
                                  "after": "127.0.0.1:20011:6379"},
                                 {"service": "redis", "path": "services.redis.pids_limit", "before": None, "after": "256"}],
                    "overrides": [], "validated_yaml": None},
     "compose_yaml": "services:\n  redis:\n    image: redis:7.4-alpine\n    command: [\"redis-server\", \"--maxmemory\", \"256mb\"]\n    ports:\n      - \"6380:6379\"\n    mem_limit: 256m\n    cpus: 0.5\n    restart: unless-stopped\n    volumes:\n      - cache_data:/data\nvolumes:\n  cache_data: {}\n",
     "ports": [{"service": "redis", "container_port": 6379, "host_port": 20011, "protocol": "tcp"}],
     "images": [{"service": "redis", "image": "redis:7.4-alpine", "digest": "sha256:6a1f3b2c9d84",
                 "latest_digest": "sha256:6a1f3b2c9d84", "update_available": False, "rollback_available": True}],
     "websites": [], "last_image_update": {"state": "succeeded", "service": "redis", "from_digest": "sha256:52c0e8a1f7b3",
                                           "to_digest": "sha256:6a1f3b2c9d84", "reason": None, "at": T1},
     "volumes": ["cache_data"], **ts()},
    {"uuid": u("compose", 2), "server": server_ref(0), "name": "bi", "status": "partial", "services": 2,
     "revision": 1, "template": None,
     "validation": {"ok": True,
                    "findings": [_finding("missing_healthcheck", "Service metabase không khai báo healthcheck: cập nhật image chỉ kiểm trạng thái running",
                                          "services.metabase", "metabase", "warning", False)],
                    "rewrites": [{"service": "metabase", "path": "services.metabase.ports[0]", "before": "3000:3000",
                                  "after": "127.0.0.1:20021:3000"},
                                 {"service": "metabase", "path": "services.metabase.mem_limit", "before": None, "after": "1024m"}],
                    "overrides": [], "validated_yaml": None},
     "compose_yaml": "services:\n  metabase:\n    image: metabase/metabase:v0.50.0\n    ports:\n      - \"3000:3000\"\n    environment:\n      MB_DB_TYPE: postgres\n      MB_DB_HOST: postgres\n  postgres:\n    image: postgres:16-alpine\n    mem_limit: 512m\n    volumes:\n      - bi-data:/var/lib/postgresql/data\nvolumes:\n  bi-data: {}\n",
     "ports": [{"service": "metabase", "container_port": 3000, "host_port": 20021, "protocol": "tcp"}],
     "images": [{"service": "metabase", "image": "metabase/metabase:v0.50.0", "digest": "sha256:91d0c2e4b7a5",
                 "latest_digest": "sha256:a7e3f9b1c2d6", "update_available": True, "rollback_available": True},
                {"service": "postgres", "image": "postgres:16-alpine", "digest": "sha256:2b8c4e6f0a1d",
                 "latest_digest": "sha256:2b8c4e6f0a1d", "update_available": False, "rollback_available": False}],
     "websites": [],
     "last_image_update": {"state": "rolled_back", "service": "metabase", "from_digest": "sha256:91d0c2e4b7a5",
                           "to_digest": "sha256:a7e3f9b1c2d6",
                           "reason": "Container metabase thoát mã 137 sau 41 giây (health kiểm 60 giây): đã quay về image cũ",
                           "at": T2},
     "volumes": ["bi-data"], **ts()},
    {"uuid": u("compose", 3), "server": server_ref(0), "name": "status", "status": "running", "services": 1,
     "revision": 2, "template": "uptime-kuma",
     "validation": {"ok": True,
                    "findings": [_finding("cap_add", "cap_add NET_RAW ngoài allowlist (NET_BIND_SERVICE, CHOWN, SETUID, SETGID)",
                                          "services.app.cap_add[0]")],
                    "rewrites": [{"service": "app", "path": "services.app.ports[0]", "before": "3001:3001",
                                  "after": "127.0.0.1:20031:3001"}],
                    "overrides": [{"rule": "cap_add", "reason": "Uptime Kuma cần NET_RAW để ping ICMP tới server nội bộ",
                                   "by": user_ref(0), "at": T1}],
                    "validated_yaml": None},
     "compose_yaml": "services:\n  app:\n    image: louislam/uptime-kuma:1.23.16\n    ports:\n      - \"3001:3001\"\n    cap_add:\n      - NET_RAW\n    volumes:\n      - kuma-data:/app/data\n    mem_limit: 512m\n    cpus: 1\n    healthcheck:\n      test: [\"CMD\", \"extra/healthcheck\"]\n      interval: 30s\nvolumes:\n  kuma-data: {}\n",
     "ports": [{"service": "app", "container_port": 3001, "host_port": 20031, "protocol": "tcp"}],
     "images": [{"service": "app", "image": "louislam/uptime-kuma:1.23.16", "digest": "sha256:e4f5a6b7c8d9",
                 "latest_digest": "sha256:e4f5a6b7c8d9", "update_available": False, "rollback_available": False}],
     "websites": [],
     "last_image_update": None, "volumes": ["kuma-data"], **ts(T1, T2)},
]

COMPOSE_PREVIEW = {
    "ok": False,
    "findings": [_finding("privileged", "privileged: true cho container toàn quyền trên host", "services.app.privileged"),
                 _finding("bind_mount", "Bind mount /var/run/docker.sock cho container điều khiển Docker", "services.app.volumes[0]",
                          overridable=False),
                 _finding("missing_limits", "Thiếu mem_limit: sẽ tự thêm 512m theo mặc định server", "services.app",
                          severity="warning", overridable=False)],
    "rewrites": [{"service": "app", "path": "services.app.ports[0]", "before": "8080:80", "after": "127.0.0.1:20041:80"},
                 {"service": "app", "path": "services.app.mem_limit", "before": None, "after": "512m"}],
    "overrides": [], "validated_yaml": None,
}

# Cổng 20000–29999 đã cấp cho compose (D-97), suy từ ports của COMPOSE.
PORT_ALLOCATIONS = [
    {"port": pm["host_port"], "protocol": pm["protocol"], "server": c["server"],
     "compose_project": {"uuid": c["uuid"], "name": c["name"]}, "service": pm["service"],
     "container_port": pm["container_port"], "allocated_at": c["created_at"]}
    for c in COMPOSE for pm in c["ports"]
]

COMPOSE_REVISIONS = [
    {"number": 3, "compose_yaml": COMPOSE[0]["compose_yaml"], "validated_yaml": None, "ok": True, "findings": 0,
     "overrides": 0, "created_by": user_ref(0), "created_at": T1, "current": True},
    {"number": 2, "compose_yaml": COMPOSE[0]["compose_yaml"].replace("    mem_limit: 256m\n    cpus: 0.5\n", "    mem_limit: 128m\n"),
     "validated_yaml": None, "ok": True, "findings": 0, "overrides": 0, "created_by": user_ref(1),
     "created_at": "2026-11-19T09:40:00+07:00", "current": False},
    {"number": 1, "compose_yaml": "services:\n  redis:\n    image: redis:7.2-alpine\n    ports:\n      - \"6380:6379\"\n    privileged: true\n",
     "validated_yaml": None, "ok": False, "findings": 1, "overrides": 0, "created_by": user_ref(1),
     "created_at": T0, "current": False},
]

COMPOSE_TEMPLATES = [
    {"key": "uptime-kuma", "name": "Uptime Kuma", "description": "Theo dõi uptime website và dịch vụ nội bộ",
     "category": "monitoring", "web_service": "app",
     "compose_yaml": "services:\n  app:\n    image: louislam/uptime-kuma:1.23.16\n    ports:\n      - \"3001\"\n    volumes:\n      - kuma-data:/app/data\n    mem_limit: 512m\n    cpus: 1\nvolumes:\n  kuma-data: {}\n"},
    {"key": "n8n", "name": "n8n", "description": "Tự động hóa quy trình (workflow automation)", "category": "automation",
     "web_service": "app",
     "compose_yaml": "services:\n  app:\n    image: n8nio/n8n:1.72.1\n    ports:\n      - \"5678\"\n    environment:\n      N8N_SECURE_COOKIE: \"true\"\n    volumes:\n      - n8n-data:/home/node/.n8n\n    mem_limit: 1024m\n    cpus: 1\nvolumes:\n  n8n-data: {}\n"},
    {"key": "minio", "name": "MinIO", "description": "Lưu trữ đối tượng tương thích S3 cho nội bộ", "category": "storage",
     "web_service": "app",
     "compose_yaml": "services:\n  app:\n    image: minio/minio:RELEASE.2024-11-07T00-52-20Z\n    command: [\"server\", \"/data\", \"--console-address\", \":9001\"]\n    ports:\n      - \"9001\"\n    volumes:\n      - minio-data:/data\n    mem_limit: 1024m\nvolumes:\n  minio-data: {}\n"},
    {"key": "wordpress", "name": "WordPress (container)", "description": "WordPress + MariaDB trong Docker, tách khỏi hosting account",
     "category": "cms", "web_service": "wordpress",
     "compose_yaml": "services:\n  wordpress:\n    image: wordpress:6.7-php8.3-apache\n    ports:\n      - \"80\"\n    environment:\n      WORDPRESS_DB_HOST: db\n      WORDPRESS_DB_NAME: wp\n    volumes:\n      - wp-html:/var/www/html\n    mem_limit: 512m\n  db:\n    image: mariadb:11.4\n    volumes:\n      - wp-db:/var/lib/mysql\n    mem_limit: 512m\nvolumes:\n  wp-html: {}\n  wp-db: {}\n"},
]

DOCKER_IMAGES = [
    {"id": "sha256:6a1f3b2c9d84", "tags": ["redis:7.4-alpine"], "size_mb": 41.2, "created_at": T0, "in_use": True,
     "dangling": False, "update_available": False, "rollback_of": None},
    {"id": "sha256:52c0e8a1f7b3", "tags": ["itso-rollback/cache-redis:20261119140500"], "size_mb": 40.8, "created_at": T0,
     "in_use": False, "dangling": False, "update_available": False, "rollback_of": "redis:7.4-alpine"},
    {"id": "sha256:91d0c2e4b7a5", "tags": ["metabase/metabase:v0.50.0"], "size_mb": 812.4, "created_at": T0,
     "in_use": True, "dangling": False, "update_available": True, "rollback_of": None},
    {"id": "sha256:2b8c4e6f0a1d", "tags": ["postgres:16-alpine"], "size_mb": 263.7, "created_at": T0, "in_use": True,
     "dangling": False, "update_available": False, "rollback_of": None},
    {"id": "sha256:0f1e2d3c4b5a", "tags": [], "size_mb": 118.9, "created_at": T0, "in_use": False, "dangling": True,
     "update_available": False, "rollback_of": None},
]
DOCKER_VOLUMES = [
    {"name": "cache_data", "driver": "local", "size_mb": 120.0, "in_use": True, "used_by": ["itso-redis-cache"],
     "compose_project": "cache", "last_backup_at": "2026-11-20T02:10:00+07:00"},
    {"name": "bi-data", "driver": "local", "size_mb": 1840.5, "in_use": True, "used_by": ["bi-postgres"],
     "compose_project": "bi", "last_backup_at": "2026-11-20T02:12:00+07:00"},
    {"name": "kuma-data", "driver": "local", "size_mb": 64.3, "in_use": True, "used_by": ["uptime-kuma"],
     "compose_project": "status", "last_backup_at": None},
    {"name": "old-test-data", "driver": "local", "size_mb": 12.0, "in_use": False, "used_by": [],
     "compose_project": None, "last_backup_at": None},
]
DOCKER_NETWORKS = [
    {"id": "f1e2d3c4b5a6", "name": "cache_default", "driver": "bridge", "containers": 1, "internal": False},
    {"id": "a9b8c7d6e5f4", "name": "bi_default", "driver": "bridge", "containers": 2, "internal": False},
    {"id": "b1c2d3e4f5a6", "name": "status_default", "driver": "bridge", "containers": 1, "internal": False},
]

REGISTRIES = [{"uuid": u("registry", 1), "name": "GHCR nội bộ", "url": "https://ghcr.io", "username": "itso-bot",
               "last_test": {"ok": True, "message": "Đăng nhập thành công", "at": T1}, **ts()},
              {"uuid": u("registry", 2), "name": "Harbor văn phòng", "url": "https://harbor.itso.local", "username": "ci",
               "last_test": {"ok": False, "message": "401 Unauthorized: mật khẩu sai hoặc hết hạn", "at": T2}, **ts()}]

# ---------------------------------------------------------------- WordPress
WORDPRESS = [
    {"uuid": u("wordpress", 1), "website": site_ref(3), "hosting_account": acc_ref(2), "wp_version": "6.6.2",
     "latest_version": "6.7.1", "plugins_total": 14, "plugins_outdated": 3, "themes_outdated": 1,
     "auto_update": "minor", "update_window": "02:00-05:00",
     "hardening": {"file_edit_disabled": True, "xmlrpc_blocked": True, "php_in_uploads_blocked": False,
                   "wp_config_protected": True, "salts_rotated": False, "version_hidden": False},
     "maintenance": False, "admin_username": "marketing_admin", "php_version": "8.3", "state": "ready",
     "last_update": {"uuid": u("wp_update", 2), "state": "rolled_back", "at": T2},
     "staging_of": None, "updated_at": T1},
    # Trang giới thiệu của An Phát (account mẫu của Portal) cũng chạy WordPress.
    {"uuid": u("wordpress", 2), "website": site_ref(0), "hosting_account": acc_ref(0), "wp_version": "6.7.1",
     "latest_version": "6.7.1", "plugins_total": 6, "plugins_outdated": 1, "themes_outdated": 0,
     "auto_update": "all", "update_window": "01:00-04:00",
     "hardening": {"file_edit_disabled": True, "xmlrpc_blocked": True, "php_in_uploads_blocked": True,
                   "wp_config_protected": True, "salts_rotated": True, "version_hidden": False},
     "maintenance": False, "admin_username": "anphat_web", "php_version": "8.3", "state": "ready",
     "last_update": {"uuid": u("wp_update", 3), "state": "succeeded", "at": "2026-11-19T01:03:40+07:00"},
     "staging_of": None, "updated_at": T1},
]

WORDPRESS_DETAIL = {
    "site": None,  # điền sau khi WORDPRESS hoàn chỉnh
    "core": {"version": "6.6.2", "latest_version": "6.7.1", "checksums_ok": True},
    "components": [
        {"type": "plugin", "slug": "wp-mail-smtp", "name": "WP Mail SMTP", "version": "4.2.0", "latest_version": "4.3.0",
         "active": True, "auto_update": False},
        {"type": "plugin", "slug": "wordpress-seo", "name": "Yoast SEO", "version": "23.8", "latest_version": "23.9",
         "active": True, "auto_update": True},
        {"type": "plugin", "slug": "contact-form-7", "name": "Contact Form 7", "version": "6.0.1", "latest_version": "6.0.1",
         "active": True, "auto_update": True},
        {"type": "plugin", "slug": "elementor", "name": "Elementor", "version": "3.25.4", "latest_version": "3.25.9",
         "active": True, "auto_update": False},
        {"type": "plugin", "slug": "hello-dolly", "name": "Hello Dolly", "version": "1.7.2", "latest_version": None,
         "active": False, "auto_update": False},
        {"type": "theme", "slug": "astra", "name": "Astra", "version": "4.8.3", "latest_version": "4.8.6",
         "active": True, "auto_update": False},
        {"type": "theme", "slug": "twentytwentyfour", "name": "Twenty Twenty-Four", "version": "1.3", "latest_version": "1.3",
         "active": False, "auto_update": True},
    ],
    "staging": [],
}

WORDPRESS_UPDATES = [
    {"uuid": u("wp_update", 2), "site_uuid": u("wordpress", 1), "trigger": "manual", "state": "rolled_back",
     "items": [{"type": "plugin", "slug": "wp-mail-smtp", "from": "4.2.0", "to": "4.3.0"},
               {"type": "core", "slug": "wordpress", "from": "6.6.2", "to": "6.7.1"}],
     "steps": [{"key": "snapshot", "state": "done"}, {"key": "maintenance", "state": "done"},
               {"key": "update", "state": "done"}, {"key": "verify", "state": "failed"},
               {"key": "rollback", "state": "done"}],
     "snapshot_uuid": u("snapshot", 1),
     "error": "Kiểm tra sau cập nhật: trang chủ trả 500 (PHP Fatal error trong wp-mail-smtp/src/Core.php). Đã khôi phục file + DB từ snapshot.",
     "requested_by": user_ref(3), "started_at": T2, "finished_at": "2026-11-20T08:19:30+07:00"},
    {"uuid": u("wp_update", 1), "site_uuid": u("wordpress", 1), "trigger": "auto", "state": "succeeded",
     "items": [{"type": "plugin", "slug": "wordpress-seo", "from": "23.7", "to": "23.8"}],
     "steps": [{"key": "snapshot", "state": "done"}, {"key": "maintenance", "state": "done"},
               {"key": "update", "state": "done"}, {"key": "verify", "state": "done"},
               {"key": "rollback", "state": "skipped"}],
     "snapshot_uuid": u("snapshot", 1), "error": None, "requested_by": None,
     "started_at": "2026-11-19T03:00:00+07:00", "finished_at": "2026-11-19T03:02:10+07:00"},
    {"uuid": u("wp_update", 3), "site_uuid": u("wordpress", 2), "trigger": "auto", "state": "succeeded",
     "items": [{"type": "core", "slug": "wordpress", "from": "6.7", "to": "6.7.1"}],
     "steps": [{"key": "snapshot", "state": "done"}, {"key": "maintenance", "state": "done"},
               {"key": "update", "state": "done"}, {"key": "verify", "state": "done"},
               {"key": "rollback", "state": "skipped"}],
     "snapshot_uuid": None, "error": None, "requested_by": None,
     "started_at": "2026-11-19T01:00:00+07:00", "finished_at": "2026-11-19T01:03:40+07:00"},
]

# ---------------------------------------------------------------- Git deploy (module 22)
def _deploy(n, repo, sha, msg, author, when, state="succeeded", trigger="manual", rollback_of=None, by=0):
    return {"uuid": u("git_deployment", n), "repository_uuid": u("git_repository", repo), "commit_sha": sha,
            "commit_message": msg, "commit_author": author, "trigger": trigger, "state": state,
            "release_path": f"sites/{_GIT_SITE[repo]}/releases/{when[:10].replace('-', '')}{when[11:13]}{when[14:16]}",
            "rollback_of": rollback_of, "job_uuid": None, "requested_by": None if trigger == "webhook" else user_ref(by),
            "started_at": when, "finished_at": when[:17] + "48" + when[19:], "created_at": when}


_GIT_SITE = {1: "anphat.vn", 2: "marketing.itso.vn"}
GIT_DEPLOYMENTS = [
    _deploy(1, 1, "a41c9e2", "Trang liên hệ mới", "Nguyễn Văn Bảo", "2026-11-17T10:12:00+07:00"),
    _deploy(2, 1, "5d0b7f3", "Sửa lỗi form đặt hàng", "Nguyễn Văn Bảo", "2026-11-19T15:40:00+07:00", trigger="webhook"),
    _deploy(3, 2, "e9f2a10", "Banner chiến dịch tháng 11", "Phòng Marketing", "2026-11-18T09:05:00+07:00"),
    _deploy(4, 2, "c3b81d4", "Thêm landing page Tết", "Phòng Marketing", "2026-11-19T16:20:00+07:00", state="failed"),
]
GIT_REPOSITORIES = [
    {"uuid": u("git_repository", 1), "website": site_ref(0), "hosting_account": acc_ref(0),
     "repo_url": "git@github.com:anphat-it/website.git", "branch": "main",
     "deploy_key_public": "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIK7dpL itso-deploy-anphat.vn",
     "deploy_key_fingerprint": "SHA256:Qm3v8bK0yX2nV1pL5sT7wR9zA4cE6gH8jM0oP2qS4uW",
     "webhook_url": "https://panel.itso.local/api/v1/hooks/git/gh_7c1f0a9d2e",
     "auto_deploy": True, "build_command": "composer install --no-dev --optimize-autoloader",
     "shared_paths": [".env", "storage"], "keep_releases": 5,
     "current_deployment": {"uuid": u("git_deployment", 2), "commit_sha": "5d0b7f3",
                            "finished_at": "2026-11-19T15:40:48+07:00"}, **do(), **ts()},
    {"uuid": u("git_repository", 2), "website": site_ref(2), "hosting_account": acc_ref(1),
     "repo_url": "https://git.itso.local/marketing/site.git", "branch": "production",
     "deploy_key_public": "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIM4qRt itso-deploy-marketing.itso.vn",
     "deploy_key_fingerprint": "SHA256:Zx9c7V5b3N1m2L4k6J8h0G2f4D6s8A0p1O3i5U7y9T1",
     "webhook_url": "https://panel.itso.local/api/v1/hooks/git/gl_3b8e6d1f4a",
     "auto_deploy": False, "build_command": "npm ci && npm run build",
     "shared_paths": [], "keep_releases": 3,
     "current_deployment": {"uuid": u("git_deployment", 3), "commit_sha": "e9f2a10",
                            "finished_at": "2026-11-18T09:05:48+07:00"}, **do(), **ts()},
]

# ---------------------------------------------------------------- giám sát, thông báo, audit
METRICS = {"resource": {"type": "server", "uuid": SERVERS[0]["uuid"]}, "metric": "cpu_pct", "step_sec": 300,
           "points": [["2026-11-20T08:00:00+07:00", 31.2], ["2026-11-20T08:05:00+07:00", 36.9],
                      ["2026-11-20T08:10:00+07:00", 42.1], ["2026-11-20T08:15:00+07:00", 37.5]]}

ALERT_RULES = [
    {"uuid": u("alert_rule", 1), "name": "CPU server > 85% trong 10 phút", "metric": "cpu_pct", "scope_type": "server",
     "scope_uuid": None, "operator": "gt", "threshold": 85, "for_sec": 600, "severity": "high",
     "channels": ["email", "telegram"], "enabled": True, **ts()},
]

ALERTS = [
    {"uuid": u("alert", 1), "rule": {"uuid": ALERT_RULES[0]["uuid"], "name": ALERT_RULES[0]["name"]},
     "severity": "high", "state": "firing", "resource": {"type": "server", "uuid": SERVERS[2]["uuid"]},
     "value": 91.3, "started_at": T2, "resolved_at": None},
]

UPTIME = [
    {"uuid": u("uptime_check", 1), "website": site_ref(0), "url": "https://anphat.vn/", "interval_sec": 60,
     "last_status": 200, "last_latency_ms": 182, "uptime_30d": 99.97, "last_checked_at": T2},
]

NOTIFICATIONS = [
    {"uuid": u("notification", 1), "type": "certificate.expiring", "severity": "medium",
     "title": "Chứng chỉ lehoa.blog sắp hết hạn", "body": "Còn 12 ngày, tự gia hạn đang bật.",
     "link": f"/websites/{WEBSITES[3]['uuid']}", "read_at": None, "created_at": T2},
    {"uuid": u("notification", 2), "type": "backup.succeeded", "severity": "info",
     "title": "Backup hằng ngày hoàn tất", "body": "4 account, 23.1 GB, đã kiểm chứng.",
     "link": "/backups", "read_at": T2, "created_at": "2026-11-20T03:05:00+07:00"},
]

NOTIFICATION_PREFS = {"channels": {"email": True, "telegram": False, "in_app": True},
                      "events": {"backup.failed": ["email", "in_app"], "certificate.expiring": ["in_app"],
                                 "security.high": ["email", "in_app"]}, "updated_at": T0}

AUDIT = [
    {"uuid": u("audit", 1), "at": T2, "actor": user_ref(0), "impersonator": None, "actor_ip": "10.10.5.20",
     "action": "hosting_account.suspend", "resource": {"type": "hosting_account", "uuid": ACCOUNTS[2]["uuid"]},
     "server": server_ref(2), "job_uuid": None, "result": "success",
     "changes": {"lifecycle_state": ["active", "suspended"]}, "hash": "5e8f0c6b1d2a7e9f4c3b8a1d6e0f2c7b9a4d1e3f5c7b9d0e2f4a6c8e1b3d5f70"},
]

SETTINGS = {
    "general": {"panel_name": "ITSO Panel", "default_locale": "vi", "timezone": "Asia/Ho_Chi_Minh"},
    "security": {"admin_mfa_required": False, "session_lifetime_min": 120, "portal_captcha_after_failures": 3,
                 "portal_mfa_required": False},
    "smtp": {"host": "smtp.itso.local", "port": 587, "username": "panel@itso.local", "from": "ITSO Panel <panel@itso.local>",
             "encryption": "starttls"},
}

API_TOKENS = [
    {"uuid": u("api_token", 1), "name": "CLI srv-hn-01", "scopes": ["accounts:write", "servers:read"],
     "last_used_at": T2, "expires_at": "2027-05-20T00:00:00+07:00", "created_at": T0},
]

SESSIONS = [
    {"uuid": u("session", 1), "ip": "10.10.5.20", "user_agent": "Firefox 132 / Ubuntu", "current": True,
     "last_active_at": T2, "created_at": T2},
    {"uuid": u("session", 2), "ip": "10.10.5.31", "user_agent": "Chrome 131 / Windows", "current": False,
     "last_active_at": T1, "created_at": T1},
]

ROLES = [
    {"key": "SUPER_ADMIN", "realm": "admin", "name": "Super Admin", "permissions": ["*"]},
    {"key": "ADMIN", "realm": "admin", "name": "Admin",
     "permissions": ["servers.read", "accounts.read", "accounts.write", "websites.*", "databases.*", "backups.read"]},
    {"key": "USER", "realm": "portal", "name": "User", "permissions": ["own.*"]},
]

SCOPES = [{"scope_type": "server", "uuid": SERVERS[0]["uuid"], "name": "srv-hn-01"},
          {"scope_type": "hosting_account", "uuid": ACCOUNTS[2]["uuid"], "name": "lehoa"}]

CAPACITY = {"server": server_ref(0), "cpu_cores": 16, "ram_mb": 65536, "disk_mb": 1907729,
            "allocated_cpu_pct": 300, "allocated_ram_mb": 5120, "allocated_disk_mb": 25600, "account_count": 2,
            "max_accounts": 200, "accepting_new": True, "updated_at": T2}

SYSTEM_UPDATES = {"current_version": "0.4.0", "commit": "28bb3fc", "channel": "stable", "latest_version": None,
                  "update_available": False, "checked_at": None, "update_command": "sudo itso update --release-dir <thư mục>",
                  "releases": [{"version": "0.4.0", "active": True}, {"version": "0.3.0", "active": False}]}

SETUP_ACCESS = {"panel_domain": "panel.itso.local", "panel_port": 8443, "entrance_path": "/itso-a7k2",
                "allowlist": ["10.10.5.0/24", "203.0.113.7"]}

SETUP_STATUS = {"installed": False, "code_verified": False, "admin_created": False, "admin_mfa_enabled": False,
                "locale": "vi", "timezone": "Asia/Ho_Chi_Minh", "access": None, "steps_done": [], "restore_mode": False}

SETUP_STACK = {"server": server_ref(0), "ready": False, "job_uuid": None, "components": [
    {"key": "nginx", "name": "Nginx", "installed_version": "1.24.0", "state": "installed"},
    {"key": "php8.3", "name": "PHP 8.3 (FPM)", "installed_version": None, "state": "available"},
    {"key": "lego", "name": "lego (ACME)", "installed_version": None, "state": "available"},
]}

SERVICES = [
    {"name": "nginx", "active": True, "enabled": True, "version": "1.26.2", "since": T0},
    {"name": "php8.3-fpm", "active": True, "enabled": True, "version": "8.3.13", "since": T0},
    {"name": "mariadb", "active": True, "enabled": True, "version": "11.4.4", "since": T0},
    {"name": "fail2ban", "active": True, "enabled": True, "version": "1.1.0", "since": T0},
]

def _sw(key, name, cat, inst, latest, state=None, source="ubuntu", service=None, core=False, conflicts=(),
        requires=(), in_use=(), blocked=None):
    st = state or ("available" if inst is None else ("upgradable" if inst != latest else "installed"))
    return {"key": key, "name": name, "category": cat, "installed_version": inst, "latest_version": latest,
            "state": st, "source": source, "service": service, "core": core, "conflicts": list(conflicts),
            "requires": list(requires), "in_use": [{"kind": k, "count": c} for k, c in in_use], "remove_blocked": blocked}


SOFTWARE = [
    _sw("nginx", "Nginx", "web", "1.24.0", "1.24.0", service={"name": "nginx", "active": True}, core=True,
        in_use=[("website", 22)], blocked="Thành phần lõi: mọi website đi qua Nginx"),
    _sw("php8.3", "PHP 8.3 (FPM)", "php", "8.3.6", "8.3.6", core=True, in_use=[("website", 15), ("php_pool", 15)],
        blocked="Phiên bản PHP mặc định, đang có 15 website dùng"),
    _sw("php8.2", "PHP 8.2 (FPM)", "php", "8.2.26", "8.2.27", source="ppa-ondrej-php",
        in_use=[("website", 2), ("php_pool", 2)], blocked="Đang có 2 website dùng PHP 8.2"),
    _sw("php8.4", "PHP 8.4 (FPM)", "php", None, "8.4.2", source="ppa-ondrej-php"),
    _sw("php8.1", "PHP 8.1 (FPM)", "php", None, "8.1.31", source="ppa-ondrej-php"),
    _sw("mariadb", "MariaDB", "database", "10.11.8", "10.11.8", service={"name": "mariadb", "active": True}, core=True,
        conflicts=["mysql"], in_use=[("website", 14)], blocked="Đang có 14 database"),
    _sw("postgresql", "PostgreSQL 16", "database", "16.6", "16.6", service={"name": "postgresql", "active": True},
        in_use=[("website", 1)], blocked="Đang có 1 database"),
    _sw("redis", "Redis", "cache", "7.0.15", "7.0.15", service={"name": "redis-server", "active": True},
        conflicts=["valkey"], in_use=[("wordpress_site", 2)], blocked="Đang có 2 site WordPress dùng object cache"),
    _sw("valkey", "Valkey", "cache", None, "7.2.8", conflicts=["redis"]),
    _sw("memcached", "Memcached", "cache", None, "1.6.24"),
    _sw("nodejs", "Node.js 18 (runtime)", "runtime", None, "18.19.1"),
    _sw("composer", "Composer", "tools", "2.7.1", "2.7.1", requires=["php8.3"]),
    _sw("wp-cli", "WP-CLI", "tools", "2.11.0", "2.11.0", source="itso", requires=["php8.3"],
        in_use=[("wordpress_site", 5)], blocked="WordPress Toolkit đang quản lý 5 site"),
    _sw("docker", "Docker Engine + Compose", "docker", "27.5.1", "27.5.1", service={"name": "docker", "active": True},
        in_use=[("compose_project", 3)], blocked="Đang có 3 compose project"),
    _sw("fail2ban", "Fail2ban", "security", "1.0.2", "1.0.2", service={"name": "fail2ban", "active": True}, core=True,
        blocked="Thành phần lõi của Security Center"),
    _sw("clamav", "ClamAV", "security", "1.0.7", "1.0.8", service={"name": "clamav-daemon", "active": True}),
    _sw("restic", "restic", "base", "0.16.4", "0.16.4", core=True, blocked="Thành phần lõi của Backup Center"),
]

OS_UPDATES = {"enabled": True, "security_only": True, "auto_reboot": False, "pending_security": 2,
              "last_run_at": "2026-11-20T06:25:00+07:00", "updated_at": T1}

PHP_VERSIONS = [
    {"version": "8.3", "installed": True, "default": True, "sites_count": 1, "extensions": ["intl", "gd", "redis", "zip"]},
    {"version": "8.2", "installed": True, "default": False, "sites_count": 1, "extensions": ["intl", "gd", "zip"]},
    {"version": "8.4", "installed": False, "default": False, "sites_count": 0, "extensions": []},
    {"version": "8.1", "installed": False, "default": False, "sites_count": 0, "extensions": []},
]

NGINX_GLOBAL = {"worker_processes": "auto", "worker_connections": 4096, "client_max_body_size": "64m",
                "gzip": True, "http2": True, "server_tokens": False, "updated_at": T0}

CA_SHA256 = "e3b7c1d04f9a26b85c71e0d3a4f6b29c8d15e7a03b6c94f21d8e5a7c0b3f9e61"
ENROLLMENT = {"uuid": u("enrollment", 1), "token": "itso_enr_7Hk2pQ9xVb3mN6tRw4Yc8Lz1Ds5Fj0Ga",
              "command": ("curl -fsSLO https://admin.itso.local/install.sh && sudo bash install.sh --role node "
                          "--join https://admin.itso.local:28444 --token itso_enr_7Hk2pQ9xVb3mN6tRw4Yc8Lz1Ds5Fj0Ga "
                          f"--ca-sha256 {CA_SHA256}"),
              "ca_sha256": CA_SHA256,
              "expires_at": "2026-11-20T09:15:00+07:00", "created_at": T2}

PLACEMENT = [
    {"server": server_ref(1), "score": 92, "reasons": ["Đủ PHP 8.3, MariaDB 11.4", "Đĩa còn 87% sau khi cấp", "Cam kết thấp nhất: 12%"],
     "accepting_new": True, "eligible": True, "excluded_reasons": [], "commit_pct": 12},
    {"server": server_ref(0), "score": 71, "reasons": ["Đủ PHP 8.3, MariaDB 11.4", "Đĩa còn 56% sau khi cấp", "Cam kết 38%"],
     "accepting_new": True, "eligible": True, "excluded_reasons": [], "commit_pct": 38},
    {"server": server_ref(2), "score": 0, "reasons": [],
     "accepting_new": False, "eligible": False,
     "excluded_reasons": ["Mất kết nối từ 06:41", "Đang tắt nhận account mới", "Đĩa còn 9% (cần ≥ 15%)"], "commit_pct": 104},
]

MIGRATION_PREFLIGHT = {"ok": True, "target_server": server_ref(1), "checks": [
    {"key": "connection", "level": "ok", "message": "srv-hn-02 đang kết nối (mTLS)"},
    {"key": "php", "level": "ok", "message": "PHP 8.2 có trên server đích"},
    {"key": "database", "level": "warn", "message": "MariaDB 11.4 ở đích, 10.11 ở nguồn: dump tương thích, nên kiểm tra site sau khi chuyển"},
    {"key": "disk", "level": "ok", "message": "Cần 2,2 GB, đích còn 811 GB"},
    {"key": "username", "level": "ok", "message": "Username lehoa và UID 20004 còn trống ở đích"},
    {"key": "domain", "level": "ok", "message": "Không trùng domain trên server đích"},
    {"key": "dns", "level": "ok", "message": "Zone lehoa.vn do panel quản lý: tự đổi bản ghi khi cutover"}],
    "estimate": {"bytes": 2201000000, "downtime_sec": 95}}

DASHBOARD = {
    "counts": {"servers": 3, "hosting_accounts": 4, "websites": 4, "databases": 3, "users": 5, "packages": 3},
    "servers": [{"server": server_ref(i), "status": SERVERS[i]["status"], "cpu_pct": SERVERS[i]["resources"]["cpu_pct"],
                 "ram_pct": round(SERVERS[i]["resources"]["ram_used_mb"] * 100 / SERVERS[i]["resources"]["ram_mb"], 1),
                 "disk_pct": round(SERVERS[i]["resources"]["disk_used_mb"] * 100 / SERVERS[i]["resources"]["disk_mb"], 1)}
                for i in range(3)],
    "package_distribution": [{"code": "basic", "accounts": 1}, {"code": "business", "accounts": 3}, {"code": "pro", "accounts": 0}],
    "alerts_firing": 1, "security_events_24h": 38, "jobs_running": 1, "updated_at": T2,
}

PORTAL_OVERVIEW = {
    "accounts": [{"hosting_account": acc_ref(0), "lifecycle_state": "active", "usage": ACCOUNTS[0]["usage"]}],
    "warnings": [{"code": "disk_70", "message": "Dung lượng đã dùng 41% (8.2/20 GB)", "severity": "info"}],
    "recent_jobs": [{"uuid": JOBS[1]["uuid"], "type": "website.create", "state": "running", "progress": 60}],
    "notifications_unread": 1,
}

ME_ADMIN = {"user": USERS[0], "permissions": ["*"], "scopes": [], "mfa_verified_at": T2,
            "mfa_enrollment_required": False, "impersonating": None}
ME_PORTAL = {"user": USERS[2], "permissions": ["own.*"], "scopes": [], "mfa_verified_at": T2,
             "mfa_enrollment_required": False, "impersonating": None}

TERMINAL = {"ticket": "tkt_9QwErTy2uIoP", "ws_url": "wss://admin.itso.local/gateway/terminal",
            "expires_at": "2026-11-20T08:15:30+07:00", "mode": "account", "unix_user": "anphat",
            "session_uuid": u("terminal", 1)}

# ---- Phase 7: CAPTCHA, terminal root + ghi phiên, mã độc theo file, bảo mật Portal
CAPTCHA = {"challenge": "v1.1763601300.4f9a2c.b1e0d7c3a95f4e21", "difficulty": 12,
           "expires_at": "2026-11-20T08:20:00+07:00"}

TERMINAL_POLICY = {"server": server_ref(0), "root_enabled": False, "record_root": True, "record_user": False,
                   "max_sessions_per_account": 2, "idle_timeout_sec": 900}

TERMINAL_SESSIONS = [
    {"uuid": u("terminal", 1), "mode": "account", "unix_user": "anphat", "server": server_ref(0),
     "hosting_account": acc_ref(0), "opened_by": user_ref(0), "client_ip": "10.10.5.20",
     "started_at": T2, "ended_at": None, "ended_reason": None, "recorded": False, "recording_bytes": 0},
    {"uuid": u("terminal", 2), "mode": "root", "unix_user": "root", "server": server_ref(0),
     "hosting_account": None, "opened_by": user_ref(0), "client_ip": "10.10.5.20",
     "started_at": "2026-11-19T16:02:00+07:00", "ended_at": "2026-11-19T16:09:41+07:00", "ended_reason": "exit",
     "recorded": True, "recording_bytes": 1843},
    {"uuid": u("terminal", 3), "mode": "account", "unix_user": "lehoa", "server": server_ref(2),
     "hosting_account": acc_ref(2), "opened_by": user_ref(0), "client_ip": "10.10.5.31",
     "started_at": T1, "ended_at": "2026-11-19T14:22:10+07:00", "ended_reason": "idle",
     "recorded": False, "recording_bytes": 0},
]

TERMINAL_RECORDING = {"session_uuid": u("terminal", 2), "width": 100, "height": 24, "truncated": False,
                      "next_offset": None, "events": [
    {"t": 0.0, "data": "root@srv-hn-01:~# "},
    {"t": 1.4, "data": "systemctl status nginx --no-pager | head -3\r\n"},
    {"t": 1.6, "data": "\u25cf nginx.service - A high performance web server\r\n     Loaded: loaded\r\n     Active: active (running) since Wed 2026-11-19 09:12:04 +07\r\n"},
    {"t": 1.7, "data": "root@srv-hn-01:~# "},
    {"t": 4.9, "data": "nft list table inet itso | head -4\r\n"},
    {"t": 5.0, "data": "table inet itso {\r\n\tchain input {\r\n\t\ttype filter hook input priority filter; policy drop;\r\n\t\tct state established,related accept\r\n"},
    {"t": 5.1, "data": "root@srv-hn-01:~# "},
    {"t": 8.3, "data": "exit\r\n"},
]}

MALWARE_FINDINGS = [
    {"uuid": u("malware_finding", 1), "hosting_account": acc_ref(2), "website": site_ref(3),
     "path": "sites/lehoa.blog/public/wp-content/uploads/2026/11/x.php", "signature": "PHP.Webshell.Generic",
     "engine": "yara", "action": "quarantined", "found_at": T1},
    {"uuid": u("malware_finding", 2), "hosting_account": acc_ref(0), "website": site_ref(1),
     "path": "sites/shop.anphat.vn/public/tmp/eicar.com", "signature": "Eicar-Signature",
     "engine": "clamav", "action": "none", "found_at": T2},
]

PORTAL_SECURITY = {"accounts": [{
    "hosting_account": acc_ref(0),
    "websites": [{"website": site_ref(0), "waf_enabled": True, "waf_mode": "block", "blocked_24h": 37},
                 {"website": site_ref(1), "waf_enabled": True, "waf_mode": "detect", "blocked_24h": 0}],
    "findings_open": 1, "last_scan_at": T2, "scan_running": False}]}

UPLOAD = {"uuid": u("upload", 1), "path": "sites/anphat.vn/public/brochure.pdf", "size": 5242880,
          "chunk_size": 8388608, "received": 0, "expires_at": "2026-11-20T09:15:00+07:00", "status": "receiving",
          "job_uuid": None}

IMPERSONATION = {"uuid": u("impersonation", 1), "staff": user_ref(0), "target": user_ref(2),
                 "reason": "Hỗ trợ cấu hình SSL theo yêu cầu", "started_at": T2,
                 "expires_at": "2026-11-20T08:45:00+07:00", "portal_url": "https://portal.itso.local/?imp=1"}


def dataset() -> dict:
    """Toàn bộ dữ liệu demo theo tên tập."""
    return {k.lower(): v for k, v in globals().items()
            if k.isupper() and not k.startswith("_") and isinstance(v, (list, dict)) and k not in ("KIND",)}


# ================================================================ Phase 2: mở rộng dữ liệu demo
# Phần trên giữ nguyên (example OpenAPI tham chiếu theo chỉ số). Phần dưới thêm bản ghi để mọi trang
# demo có đủ dữ liệu, rồi TÍNH LẠI mọi số tổng hợp từ dữ liệu chi tiết để các trang luôn khớp nhau
# (vd. dashboard "22 website" = danh sách 22 dòng). Kiểm bằng contracts/tools/check_demo.py.

_PORTAL_USERS = [
    ("Công ty Bình Minh", "it@binhminh.vn", "binhminh", "binhminh.vn"),
    ("Trường THPT Sao Mai", "admin@saomai.edu.vn", "saomai", "saomai.edu.vn"),
    ("Phòng Nhân sự ITSO", "hr@itso.vn", "hritso", "tuyendung.itso.vn"),
    ("Nhà thuốc Thiện Tâm", "web@thientam.vn", "thientam", "thientam.vn"),
    ("Cà phê Gió Núi", "hello@gionui.vn", "gionui", "gionui.vn"),
    ("Dự án Cổng nội bộ", "portal@itso.vn", "intranet", "intranet.itso.vn"),
    ("Studio Mây Xanh", "contact@mayxanh.vn", "mayxanh", "mayxanh.vn"),
]
# (tên site phụ, loại, php) cho từng account mới; site đầu tiên dùng domain chính của account.
_EXTRA_SITES = {
    "binhminh": [("shop", "php", "8.3"), ("docs", "static", None)],
    "saomai": [("elearning", "php", "8.2")],
    "hritso": [],
    "thientam": [("dat-lich", "php", "8.3"), ("cdn", "static", None)],
    "gionui": [("menu", "static", None)],
    "intranet": [("wiki", "php", "8.3"), ("uptime", "docker", None)],
    "mayxanh": [("portfolio", "static", None), ("blog", "php", "8.3")],
    "pending01": [],
}
_SERVER_OF = {"binhminh": 0, "saomai": 1, "hritso": 1, "thientam": 0, "gionui": 1, "intranet": 0,
              "mayxanh": 1, "pending01": 1}
_PKG_OF = {"binhminh": 1, "saomai": 2, "hritso": 0, "thientam": 1, "gionui": 0, "intranet": 2, "mayxanh": 1,
           "pending01": 0}
_WP = {"blog.mayxanh.vn", "gionui.vn", "saomai.edu.vn", "thientam.vn"}
_DAY = ["2026-11-1%dT%02d:%02d:00+07:00" % (d, h, m) for d, h, m in
        [(2, 9, 10), (3, 10, 20), (4, 11, 30), (5, 14, 0), (6, 15, 45), (7, 16, 5), (8, 8, 40), (9, 13, 15)]]


def _expand() -> None:  # noqa: C901 — một chỗ để đọc toàn bộ quy tắc sinh dữ liệu
    # ---- người dùng: thêm 1 ADMIN có phạm vi + 7 USER
    USERS.append({"uuid": u("user", 6), "realm": "admin", "name": "Phạm Lan", "email": "lan.pham@itso.local",
                  "role": "ADMIN", "status": "active", "mfa_enabled": True, "locale": "vi",
                  "timezone": "Asia/Ho_Chi_Minh", "last_login_at": T2, **ts()})
    for i, (name, email, _, _) in enumerate(_PORTAL_USERS):
        USERS.append({"uuid": u("user", 7 + i), "realm": "portal", "name": name, "email": email,
                      "role": "USER", "status": "active", "mfa_enabled": i % 2 == 0,
                      "locale": "vi" if i != 4 else "en", "timezone": "Asia/Ho_Chi_Minh",
                      "last_login_at": T1 if i % 3 else T2, **ts(_DAY[i], T1)})
    # Super Admin thứ hai: xác nhận purge phải là SA khác người yêu cầu (D-46).
    USERS.append({"uuid": u("user", 14), "realm": "admin", "name": "Nguyễn Hải", "email": "hai.nguyen@itso.local",
                  "role": "SUPER_ADMIN", "status": "active", "mfa_enabled": True, "locale": "vi",
                  "timezone": "Asia/Ho_Chi_Minh", "last_login_at": T1, **ts()})

    # ---- account mới (8): 7 của user mới + 1 account đang tạo
    owners = {x[2]: 6 + i for i, x in enumerate(_PORTAL_USERS)}
    owners["pending01"] = 3
    uid = 20004
    for n, (username, srv) in enumerate(_SERVER_OF.items()):
        pending = username == "pending01"
        ACCOUNTS.append({
            "uuid": u("account", 5 + n), "username": username, "server": server_ref(srv),
            "package": pkg_ref(_PKG_OF[username], PACKAGES[_PKG_OF[username]]["current_version"]),
            "owner": user_ref(owners[username]), "uid": uid, "home_path": f"/home/{username}",
            "lifecycle_state": "provisioning" if pending else "active", "suspended_reason": None,
            "terminated_at": None, "purge_after": None, "legal_hold": False,
            "usage": usage(0 if pending else 1800 + 950 * n, 0 if pending else 40000 + 9000 * n,
                           0 if pending else 8 + 3 * n, 0 if pending else 300 + 120 * n,
                           0, 0, 0, 0, 0 if pending else 1500 + 700 * n, _PKG_OF[username]),
            **do(status="provisioning" if pending else "ready", spec=1, obs=0 if pending else 1),
            **ts(_DAY[n % len(_DAY)], T1)})
        uid += 1

    # ---- website, domain, chứng chỉ, database, SFTP, cron, snapshot cho account mới
    site_n, db_n, sftp_n, cron_n, snap_n = 5, 4, len(SFTP) + 1, 3, 3
    for i, (_, _, username, domain) in enumerate(_PORTAL_USERS):
        acc_idx = 4 + i
        names = [(domain, "wordpress" if domain in _WP else "php", "8.3")]
        names += [(f"{sub}.{domain}", "wordpress" if f"{sub}.{domain}" in _WP else t, p)
                  for sub, t, p in _EXTRA_SITES[username]]
        for d, kind, php in names:
            wtype = "php" if kind == "wordpress" else kind
            WEBSITES.append({
                "uuid": u("website", site_n), "hosting_account": acc_ref(acc_idx),
                "server": ACCOUNTS[acc_idx]["server"], "primary_domain": d, "type": wtype,
                "document_root": "public/dist" if wtype == "static" else ("." if wtype == "docker" else "public"),
                "php_version": php if wtype == "php" else None, "ssl_mode": "acme", "waf_enabled": wtype == "php",
                "domains_count": 1, "certificate_expires_at": EXP, **do(spec=1, obs=1),
                **ts(_DAY[i], T1)})
            if kind == "wordpress":
                WORDPRESS.append({
                    "uuid": u("wordpress", len(WORDPRESS) + 1), "website": site_ref(len(WEBSITES) - 1),
                    "hosting_account": acc_ref(acc_idx), "wp_version": "6.7.1" if i % 2 else "6.6.2",
                    "latest_version": "6.7.1", "plugins_total": 8 + i, "plugins_outdated": i % 3,
                    "themes_outdated": i % 2, "auto_update": "minor" if i != 2 else "off", "update_window": "02:00-05:00",
                    "hardening": {"file_edit_disabled": i % 2 == 1, "xmlrpc_blocked": True,
                                  "php_in_uploads_blocked": i % 2 == 1, "wp_config_protected": True,
                                  "salts_rotated": False, "version_hidden": i % 2 == 1},
                    "maintenance": False, "admin_username": f"{username}_admin", "php_version": php,
                    "state": "ready", "last_update": None, "staging_of": None, "updated_at": T1})
            site_n += 1
        db = f"{username}_web"
        DATABASES.append({"uuid": u("database", db_n), "hosting_account": acc_ref(acc_idx),
                          "server": ACCOUNTS[acc_idx]["server"], "engine": "mariadb" if i != 5 else "postgresql",
                          "name": db, "size_mb": round(48.5 + 37.25 * i, 2),
                          "charset": "utf8mb4" if i != 5 else "UTF8", "users": [db], **do(spec=1, obs=1),
                          **ts(_DAY[i], T1)})
        DB_USERS.append({"uuid": u("database_user", db_n - 1), "hosting_account": acc_ref(acc_idx),
                         "engine": "mariadb" if i != 5 else "postgresql", "username": db, "host": "localhost",
                         "max_connections": 10, "grants": [{"database": db, "privileges": ["ALL"]}],
                         **do(spec=1, obs=1), **ts(_DAY[i], T1)})
        db_n += 1
        SFTP.append({"uuid": u("sftp", sftp_n), "hosting_account": acc_ref(acc_idx), "username": username,
                     "protocol": "sftp", "root_path": ".", "read_only": False,
                     "last_login_at": T1 if i % 2 else None, **do(spec=1, obs=1), **ts(_DAY[i], T1)})
        sftp_n += 1
        if i % 2 == 0:
            CRON.append({"uuid": u("cron", cron_n), "hosting_account": acc_ref(acc_idx), "website": None,
                         "schedule": "0 3 * * *", "command": "php wp-cron.php" if domain in _WP else "php artisan backup:clean",
                         "working_dir": ".", "php_version": "8.3", "enabled": True, "timeout_sec": 3600,
                         "last_run_at": "2026-11-20T03:00:00+07:00", "last_status": "succeeded",
                         **do(spec=1, obs=1), **ts(_DAY[i], T1)})
            cron_n += 1
        SNAPSHOTS.append({"uuid": u("snapshot", snap_n), "hosting_account": acc_ref(acc_idx),
                          "destination": {"uuid": BACKUP_DESTS[1]["uuid"], "name": BACKUP_DESTS[1]["name"]},
                          "scope_type": "hosting_account", "restic_snapshot_id": f"{0x5a000000 + 7919 * snap_n:08x}",
                          "size_mb": float(ACCOUNTS[acc_idx]["usage"]["backup_mb"]["used"]),
                          "taken_at": "2026-11-20T01:%02d:00+07:00" % (14 + i), "verified_at": "2026-11-20T03:00:00+07:00",
                          "contents": ["files", "databases", "config"], "tags": ["daily"]})
        snap_n += 1

    # Domain + chứng chỉ cho mọi website chưa có (domain chính; site 1 đã có thêm alias www).
    have_dom = {d["website"]["uuid"] for d in DOMAINS}
    have_cert = {c["website"]["uuid"] for c in CERTS}
    for idx, w in enumerate(WEBSITES):
        if w["uuid"] not in have_dom:
            DOMAINS.append({"uuid": u("domain", len(DOMAINS) + 1), "website": site_ref(idx),
                            "name": w["primary_domain"], "type": "primary", "verified_at": w["created_at"],
                            **ts(w["created_at"], w["updated_at"])})
        if w["ssl_mode"] == "acme" and w["uuid"] not in have_cert:
            exp = w["certificate_expires_at"]
            CERTS.append({"uuid": u("certificate", len(CERTS) + 1), "website": site_ref(idx), "source": "acme",
                          "domains": [w["primary_domain"]], "issuer": "Let's Encrypt R11",
                          "not_before": "2026-11-18T07:00:00+07:00", "not_after": exp, "auto_renew": True,
                          "status": "expiring" if exp.startswith("2026-12") else "valid", **ts()})
        w["domains_count"] = sum(1 for d in DOMAINS if d["website"]["uuid"] == w["uuid"])

    # ---- thêm zone DNS: một zone của account mới, một zone nội bộ không gắn account
    bm = next(a for a in ACCOUNTS if a["username"] == "binhminh")
    DNS_ZONES.append({"uuid": u("dns_zone", 2), "name": "binhminh.vn", "provider": "manual",
                      "hosting_account": {"uuid": bm["uuid"], "username": "binhminh"}, "records_count": 4,
                      **ts(_DAY[1], T1)})
    DNS_ZONES.append({"uuid": u("dns_zone", 3), "name": "itso.vn", "provider": "powerdns", "hosting_account": None,
                      "records_count": 4, **ts(_DAY[0], T1)})

    # ---- job, audit, sự kiện bảo mật, thông báo
    job_specs = [
        ("hosting_account.create", "running", 40, "hosting_account", ACCOUNTS[-1]["uuid"], 1,
         [("account.ensure", "succeeded"), ("quota.apply", "running"), ("php.pool.apply", "pending")], None),
        ("website.ssl.renew", "succeeded", 100, "website", WEBSITES[0]["uuid"], 0,
         [("cert.issue", "succeeded"), ("cert.install", "succeeded")], None),
        ("backup.run", "succeeded", 100, "hosting_account", ACCOUNTS[0]["uuid"], 0,
         [("backup.run", "succeeded"), ("backup.check", "succeeded")], None),
        ("database.create", "failed", 50, "database",
         next(d["uuid"] for d in DATABASES if d["name"] == "intranet_web"), 0,
         [("db.pg.create", "succeeded"), ("db.pg.user_ensure", "failed")],
         {"code": "dependency_unavailable", "message": "PostgreSQL không phản hồi trong 30 giây", "step": 2}),
        ("service.restart", "succeeded", 100, "server", SERVERS[2]["uuid"], 2,
         [("service.control", "succeeded")], None),
        ("software.install", "queued", 0, "server", SERVERS[1]["uuid"], 1,
         [("software.install", "pending")], None),
        ("website.create", "succeeded", 100, "website", WEBSITES[-1]["uuid"], 1,
         [("fs.site_layout.ensure", "succeeded"), ("php.pool.apply", "succeeded"), ("nginx.vhost.apply", "succeeded"),
          ("cert.issue", "succeeded")], None),
        ("hosting_account.suspend", "succeeded", 100, "hosting_account", ACCOUNTS[2]["uuid"], 2,
         [("account.suspend", "succeeded")], None),
        # Node srv-hcm-01 mất kết nối (D-91): job mới chờ node tới hạn, job quá hạn lỗi agent_unreachable.
        ("service.restart", "waiting_agent", 0, "server", SERVERS[2]["uuid"], 2,
         [("service.control", "pending")], None),
        ("software.install", "failed", 0, "server", SERVERS[2]["uuid"], 2,
         [("software.install", "failed")],
         {"code": "agent_unreachable", "message": "Node srv-hcm-01 không kết nối lại trong 15 phút; job bị hủy, chưa thay đổi gì.",
          "step": 1}),
    ]
    for k, (jtype, state, prog, rtype, ruuid, srv, steps, err) in enumerate(job_specs):
        n = 5 + k
        at = _DAY[k % len(_DAY)] if state in ("succeeded", "failed") else T2
        done = state in ("succeeded", "failed")
        JOBS.append({
            "uuid": u("job", n), "type": jtype, "state": state, "progress": prog,
            "resource": {"type": rtype, "uuid": ruuid},
            "steps": [{"seq": s + 1, "op": op, "state": st,
                       "started_at": None if st == "pending" else at,
                       "finished_at": at if st in ("succeeded", "failed") else None}
                      for s, (op, st) in enumerate(steps)],
            "attempts": 1, "max_attempts": 3, "timeout_sec": 600, "error": err, "server": server_ref(srv),
            "requested_by": user_ref(0 if k % 2 == 0 else 1), "created_at": at,
            "started_at": None if state in ("queued", "waiting_agent") else at, "finished_at": at if done else None,
            "links": {"self": f"/api/v1/admin/jobs/{u('job', n)}", "events": f"/api/v1/admin/jobs/{u('job', n)}/events"}})

    actions = [("hosting_account.create", "hosting_account", ACCOUNTS[4]), ("website.create", "website", WEBSITES[6]),
               ("database.create", "database", DATABASES[4]), ("user.update", "user", USERS[7]),
               ("hosting_package.update", "hosting_package", PACKAGES[0]), ("server.update", "server", SERVERS[1]),
               ("backup_policy.update", "backup_policy", BACKUP_POLICIES[0]), ("auth.login", "user", USERS[1]),
               ("firewall.apply", "server", SERVERS[0]), ("website.ssl.renew", "website", WEBSITES[0]),
               ("hosting_account.create", "hosting_account", ACCOUNTS[8]), ("impersonation.start", "user", USERS[2])]
    for k, (action, rtype, obj) in enumerate(actions):
        AUDIT.append({"uuid": u("audit", 2 + k), "at": _DAY[k % len(_DAY)], "actor": user_ref(k % 2),
                      "impersonator": None, "actor_ip": f"10.10.5.{20 + k % 3}", "action": action,
                      "resource": {"type": rtype, "uuid": obj["uuid"]},
                      "server": server_ref(k % 3) if rtype in ("server", "hosting_account", "website", "database") else None,
                      "job_uuid": None, "result": "failure" if action == "auth.login" else "success",
                      "changes": {} if action == "auth.login" else {"updated_at": [T0, T1]},
                      "hash": f"{(0x9e3779b97f4a7c15 * (k + 2)) % (1 << 256):064x}"})

    for k, (etype, sev, srv, site, ip, msg) in enumerate([
        ("waf.block", "medium", 0, 6, "203.0.113.77", "Chặn XSS tại /lien-he"),
        ("ssh.bruteforce", "high", 2, None, "192.0.2.15", "fail2ban chặn IP sau 5 lần đăng nhập SSH sai"),
        ("waf.block", "low", 1, 9, "198.51.100.9", "Chặn quét đường dẫn /wp-login.php"),
        ("login.failed", "medium", 0, None, "203.0.113.200", "Đăng nhập portal sai 3 lần (it@binhminh.vn)"),
        ("fim.change", "high", 2, None, None, "Thay đổi /etc/ssh/sshd_config ngoài panel"),
        ("waf.block", "medium", 0, 1, "198.51.100.23", "Chặn SQL injection tại /cart"),
    ]):
        SECURITY_EVENTS.append({"uuid": u("security_event", 3 + k), "type": etype, "severity": sev,
                                "server": server_ref(srv), "website": site_ref(site) if site is not None else None,
                                "source_ip": ip, "message": msg, "acknowledged_at": None if k % 2 == 0 else T1,
                                "at": _DAY[(k + 3) % len(_DAY)]})

    for k, (ntype, sev, title, body, link) in enumerate([
        ("job.failed", "high", "Tạo database intranet_web thất bại", "PostgreSQL không phản hồi; có thể thử lại.",
         f"/jobs/{u('job', 8)}"),
        ("security.high", "high", "Thay đổi cấu hình SSH ngoài panel", "srv-hcm-01: /etc/ssh/sshd_config.", "/security"),
        ("alert.firing", "high", "CPU srv-hcm-01 vượt 85%", "91,3% trong 12 phút.", "/monitoring/alerts"),
        ("account.created", "info", "Đã tạo account mayxanh", "Gói Business trên srv-hn-02.", f"/hosting-accounts/{u('account', 11)}"),
    ]):
        NOTIFICATIONS.append({"uuid": u("notification", 3 + k), "type": ntype, "severity": sev, "title": title,
                              "body": body, "link": link, "read_at": None if k < 3 else T2, "created_at": T2})

    # ---- Prompt 2.6: giám sát, quét malware, chính sách backup, khôi phục thêm cho trang quản trị
    for k, (name, metric, scope, op, thr, for_sec, sev, ch, en) in enumerate([
        ("Disk server > 90%", "disk_pct", "server", "gt", 90, 300, "critical", ["email", "telegram", "in_app"], True),
        ("RAM server > 90% trong 15 phút", "ram_pct", "server", "gt", 90, 900, "medium", ["email"], True),
        ("Quota disk account > 95%", "quota_disk_pct", "hosting_account", "gt", 95, 0, "medium", ["in_app"], True),
        ("Website phản hồi chậm > 2 giây", "http_latency_ms", "website", "gt", 2000, 300, "low", ["in_app"], False),
    ]):
        ALERT_RULES.append({"uuid": u("alert_rule", 2 + k), "name": name, "metric": metric, "scope_type": scope,
                            "scope_uuid": None, "operator": op, "threshold": thr, "for_sec": for_sec,
                            "severity": sev, "channels": ch, "enabled": en, **ts()})
    ALERTS.append({"uuid": u("alert", 2), "rule": {"uuid": ALERT_RULES[1]["uuid"], "name": ALERT_RULES[1]["name"]},
                   "severity": "critical", "state": "resolved", "resource": {"type": "server", "uuid": SERVERS[0]["uuid"]},
                   "value": 91.8, "started_at": "2026-11-19T02:10:00+07:00", "resolved_at": "2026-11-19T02:40:00+07:00"})
    ALERTS.append({"uuid": u("alert", 3), "rule": {"uuid": ALERT_RULES[3]["uuid"], "name": ALERT_RULES[3]["name"]},
                   "severity": "medium", "state": "acknowledged",
                   "resource": {"type": "hosting_account", "uuid": ACCOUNTS[7]["uuid"]},
                   "value": 96.4, "started_at": "2026-11-20T07:40:00+07:00", "resolved_at": None})
    for k, (site, status, ms, up) in enumerate([(1, 200, 240, 99.95), (4, 200, 310, 99.9), (7, 200, 198, 100.0),
                                               (15, 502, None, 98.72), (18, 200, 155, 99.99)]):
        UPTIME.append({"uuid": u("uptime_check", 2 + k), "website": site_ref(site),
                       "url": f"https://{WEBSITES[site]['primary_domain']}/", "interval_sec": 60,
                       "last_status": status, "last_latency_ms": ms, "uptime_30d": up, "last_checked_at": T2})
    for k, (site, acc, files) in enumerate([(0, 0, 9120), (4, 4, 14388), (7, 5, 22051)]):
        MALWARE_SCANS.append({"uuid": u("malware_scan", 2 + k), "website": site_ref(site),
                              "hosting_account": acc_ref(acc), "engine": "clamav+yara", "state": "succeeded",
                              "files_scanned": files, "findings": 0, "started_at": "2026-11-20T02:00:00+07:00",
                              "finished_at": "2026-11-20T02:20:00+07:00"})
    BACKUP_POLICIES.append({"uuid": u("backup_policy", 2), "name": "Cấu hình panel hằng tuần", "scope_type": "panel",
                            "scope_uuid": None, "schedule": "30 2 * * 0", "destination_uuids": [BACKUP_DESTS[1]["uuid"]],
                            "retention": {"weekly": 8, "monthly": 12}, "enabled": True,
                            "last_run_at": "2026-11-15T02:30:00+07:00", "last_status": "succeeded", **ts()})
    RESTORES.append({"uuid": u("restore", 2), "snapshot_uuid": SNAPSHOTS[0]["uuid"], "hosting_account": acc_ref(0),
                     "target_server": server_ref(0), "mode": "overwrite", "items": ["database:anphat_shop"],
                     "state": "failed", "job_uuid": None, "requested_by": user_ref(0),
                     "created_at": "2026-11-18T16:20:00+07:00", "finished_at": "2026-11-18T16:21:10+07:00"})

    _phase8()
    _recompute()


def _iso_plus_days(at: str, days: int) -> str:
    from datetime import datetime, timedelta
    return (datetime.fromisoformat(at) + timedelta(days=days)).isoformat()


def _phase8() -> None:  # noqa: C901
    """Phase 8 (mockup 8.0): repo theo đích × account/server, kiểm chứng, đích SFTP, bộ khôi phục, DR (D-82…D-87)."""
    by_name = {a["username"]: a for a in ACCOUNTS}
    # Quota backup: mktitso vượt quota (cảnh báo), gionui vượt 120 % (tạm dừng backup lịch, không xóa).
    by_name["mktitso"]["usage"]["backup_mb"]["used"] = 10900
    by_name["gionui"]["usage"]["backup_mb"]["used"] = 12700

    local, s3 = BACKUP_DESTS[0], BACKUP_DESTS[1]
    local.update({"last_check_error": None, "detected": {"append_only": False, "object_lock_days": None},
                  "ssh_public_key": None, "host_key_sha256": None, "prune": "panel",
                  "recovery_kit_acknowledged_at": "2026-11-10T09:00:00+07:00"})
    s3.update({"last_check_error": None, "detected": {"append_only": True, "object_lock_days": 30},
               "ssh_public_key": None, "host_key_sha256": None, "prune": "cli",
               "recovery_kit_acknowledged_at": "2026-11-10T09:05:00+07:00"})
    BACKUP_DESTS.append({
        "uuid": u("backup_destination", 3), "name": "SFTP văn phòng HCM", "type": "sftp", "hosting_account": None,
        "append_only": False, "immutable_days": None,
        "config": {"host": "backup.hcm.itso.local", "port": "22", "user": "itso-backup", "path": "/srv/backup/itso"},
        "used_mb": 286000, "last_check_at": "2026-11-20T04:00:00+07:00", "last_check_ok": False,
        "last_check_error": "Host key của backup.hcm.itso.local khác bản đã ghim (SHA256:Qm4x…). Kiểm tra máy đích trước khi ghim lại.",
        "detected": {"append_only": False, "object_lock_days": None},
        "ssh_public_key": "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDemoKeyItsoBackupSftpHcm0000000000000 itso-backup@srv-hn-01",
        "host_key_sha256": "SHA256:Zk2pV7wq0YH3dJ8bT5nR1cL9mF4sA6eX2uG0iK7oP3Q", "prune": "panel",
        "recovery_kit_acknowledged_at": None, "repositories": 0, **ts("2026-11-14T10:00:00+07:00", T2)})

    # Chính sách: phạm vi + nội dung + loại trừ; đích bất biến → panel không xóa snapshot (retention_mode=cli).
    imm = {d["uuid"] for d in BACKUP_DESTS if d["append_only"] or d["immutable_days"]}
    BACKUP_POLICIES[0].update({"contents": ["files", "databases", "config"],
                               "excludes": ["tmp/**", "**/cache/**", "**/*.log"],
                               "next_run_at": "2026-11-21T01:00:00+07:00"})
    BACKUP_POLICIES[1].update({"contents": ["config"], "excludes": [], "next_run_at": "2026-11-22T02:30:00+07:00"})
    BACKUP_POLICIES.append({"uuid": u("backup_policy", 3), "name": "Database mỗi 6 giờ", "scope_type": "all_accounts",
                            "scope_uuid": None, "contents": ["databases"], "excludes": [], "schedule": "0 */6 * * *",
                            "destination_uuids": [local["uuid"]], "retention": {"hourly": 8, "daily": 7},
                            "enabled": True, "last_run_at": "2026-11-20T06:00:00+07:00",
                            "next_run_at": "2026-11-20T12:00:00+07:00", "last_status": "succeeded", **ts()})
    BACKUP_POLICIES.append({"uuid": u("backup_policy", 4), "name": "Cấu hình srv-hn-01 hằng ngày", "scope_type": "server",
                            "scope_uuid": SERVERS[0]["uuid"], "contents": ["config"], "excludes": [],
                            "schedule": "15 2 * * *", "destination_uuids": [local["uuid"], BACKUP_DESTS[2]["uuid"]],
                            "retention": {"daily": 14}, "enabled": True, "last_run_at": "2026-11-20T02:15:00+07:00",
                            "next_run_at": "2026-11-21T02:15:00+07:00", "last_status": "failed", **ts()})
    for pol in BACKUP_POLICIES:
        pol["retention_mode"] = "cli" if imm & set(pol["destination_uuids"]) else "panel"

    # Snapshot: repo, website, DB, phiên bản panel, hạn bất biến.
    dbs_of = {}
    for d in DATABASES:
        dbs_of.setdefault(d["hosting_account"]["uuid"], []).append(d["name"])
    for sn in SNAPSHOTS:
        acc = sn["hosting_account"]
        dest = next(d for d in BACKUP_DESTS if d["uuid"] == sn["destination"]["uuid"])
        sn.update({"website": None, "panel_version": "0.1.0-alpha", "repository_uuid": None,
                   "databases": dbs_of.get(acc["uuid"], []) if acc and "databases" in sn["contents"] else [],
                   "locked_until": _iso_plus_days(sn["taken_at"], dest["immutable_days"]) if dest["immutable_days"] else None})
    anphat = ACCOUNTS[0]
    extra = [
        # (account idx | None, dest, scope, contents, id, size, taken, verified, tags, website idx)
        (0, local, "database", ["databases"], "6c1d22a0", 410.0, "2026-11-20T06:02:00+07:00", None, ["6h"], None),
        (0, local, "website", ["files"], "6c0f5b19", 2100.5, "2026-11-19T22:40:00+07:00", "2026-11-20T03:00:00+07:00",
         ["manual", "trước khi nâng cấp"], 0),
        (None, local, "server_config", ["config"], "6b9e0c77", 38.2, "2026-11-20T02:15:00+07:00", None, ["daily"], None),
        (None, s3, "panel", ["config", "databases"], "6b3e91f0", 92.6, "2026-11-15T02:31:00+07:00",
         "2026-11-15T04:00:00+07:00", ["weekly"], None),
    ]
    for k, (ai, dest, scope, contents, rid, size, taken, verified, tags, wi) in enumerate(extra):
        acc = acc_ref(ai) if ai is not None else None
        SNAPSHOTS.append({
            "uuid": u("snapshot", 100 + k), "hosting_account": acc,
            "destination": {"uuid": dest["uuid"], "name": dest["name"]}, "repository_uuid": None,
            "scope_type": scope, "website": site_ref(wi) if wi is not None else None,
            "databases": dbs_of.get(anphat["uuid"], []) if scope == "database" else [],
            "restic_snapshot_id": rid, "size_mb": size, "taken_at": taken, "verified_at": verified,
            "contents": contents, "tags": tags, "panel_version": "0.1.0-alpha",
            "locked_until": _iso_plus_days(taken, dest["immutable_days"]) if dest["immutable_days"] else None})

    # Repo = đích × account (hoặc × server cho cấu hình/panel); mật khẩu riêng mỗi repo (không bao giờ ra API trừ bộ khôi phục).
    def quota_state(a):
        used, lim = a["usage"]["backup_mb"]["used"], a["usage"]["backup_mb"]["limit"]
        return "paused" if lim and used > lim * 1.2 else "warn" if lim and used > lim else "ok"

    n = 1
    live = [a for a in ACCOUNTS if a["lifecycle_state"] in ("active", "suspended")]
    for d, share, count in ((s3, 1.0, 14), (local, 0.55, 7)):
        for a in live:
            snaps = [x for x in SNAPSHOTS if x["hosting_account"] and x["hosting_account"]["uuid"] == a["uuid"]
                     and x["destination"]["uuid"] == d["uuid"]]
            last = max((x["taken_at"] for x in snaps), default="2026-11-20T01:10:00+07:00")
            BACKUP_REPOS.append({
                "uuid": u("backup_repository", n), "destination": {"uuid": d["uuid"], "name": d["name"], "type": d["type"]},
                "scope_type": "hosting_account", "hosting_account": {"uuid": a["uuid"], "username": a["username"]},
                "server": a["server"], "path": f"itso/{a['server']['uuid']}/acct-{a['uuid']}",
                "size_mb": round(a["usage"]["backup_mb"]["used"] * share, 1), "snapshots": count,
                "last_snapshot_at": last, "last_check_at": "2026-11-16T03:00:00+07:00", "last_check_ok": True,
                "quota_state": quota_state(a)})
            for x in snaps:
                x["repository_uuid"] = u("backup_repository", n)
            n += 1
        BACKUP_REPOS.append({
            "uuid": u("backup_repository", n), "destination": {"uuid": d["uuid"], "name": d["name"], "type": d["type"]},
            "scope_type": "server", "hosting_account": None, "server": server_ref(0),
            "path": f"itso/{SERVERS[0]['uuid']}/server", "size_mb": 131.0 if d is s3 else 76.4,
            "snapshots": 8 if d is s3 else 14, "last_snapshot_at": "2026-11-20T02:15:00+07:00",
            "last_check_at": "2026-11-16T03:00:00+07:00", "last_check_ok": True, "quota_state": "ok"})
        for x in SNAPSHOTS:
            if x["hosting_account"] is None and x["destination"]["uuid"] == d["uuid"]:
                x["repository_uuid"] = u("backup_repository", n)
        n += 1
    for d in BACKUP_DESTS:
        d["repositories"] = sum(1 for r in BACKUP_REPOS if r["destination"]["uuid"] == d["uuid"])

    # Kiểm chứng: check hằng tuần (đọc 5 % dữ liệu) + restore test hằng tháng (so sha256 với manifest).
    sftp = BACKUP_DESTS[2]
    ver = [
        ("check", s3, None, None, "succeeded", 5, None, 0, None, "2026-11-16T03:00:00+07:00", "2026-11-16T03:41:00+07:00"),
        ("check", local, None, None, "succeeded", 5, None, 0, None, "2026-11-16T03:00:00+07:00", "2026-11-16T03:12:00+07:00"),
        ("check", sftp, None, None, "failed", None, None, 0, sftp["last_check_error"], "2026-11-20T04:00:00+07:00",
         "2026-11-20T04:00:09+07:00"),
        ("restore_test", s3, 0, SNAPSHOTS[0]["uuid"], "succeeded", None, 9120, 0, None, "2026-11-20T03:00:00+07:00",
         "2026-11-20T03:18:00+07:00"),
        ("restore_test", s3, 7, None, "failed", None, 14388, 1,
         "1 file khác sha256 so với manifest: sites/thientam.vn/public/index.php (đã ghi sau khi chụp snapshot)",
         "2026-11-01T03:00:00+07:00", "2026-11-01T03:22:00+07:00"),
        ("restore_test", s3, 7, None, "succeeded", None, 14402, 0, None, "2026-11-20T03:00:00+07:00",
         "2026-11-20T03:25:00+07:00"),
    ]
    for k, (kind, d, ai, snap, state, pct, files, mism, err, st, fin) in enumerate(ver):
        if ai is not None and snap is None:
            snap = next((x["uuid"] for x in SNAPSHOTS if x["hosting_account"]
                         and x["hosting_account"]["uuid"] == ACCOUNTS[ai]["uuid"]), None)
        BACKUP_VERIFICATIONS.append({
            "uuid": u("backup_verification", k + 1), "kind": kind, "destination": {"uuid": d["uuid"], "name": d["name"]},
            "hosting_account": acc_ref(ai) if ai is not None else None, "snapshot_uuid": snap, "state": state,
            "read_data_percent": pct, "files_checked": files, "mismatches": mism, "error": err,
            "started_at": st, "finished_at": fin})

    # Khôi phục: kết quả (thư mục bản mới, DB mới), lỗi.
    RESTORES[0].update({"result": {"restored_paths": ["backups/restore-20261119-1405/sites/anphat.vn"], "databases": [],
                                   "pre_restore_snapshot_uuid": None}, "error": None})
    RESTORES[1].update({"result": None,
                        "error": "Dump trước khi ghi đè anphat_shop thất bại: vượt quota đĩa của account. DB hiện tại không bị thay đổi."})
    RESTORES.append({"uuid": u("restore", 3), "snapshot_uuid": SNAPSHOTS[0]["uuid"], "hosting_account": acc_ref(0),
                     "target_server": server_ref(0), "mode": "new", "items": ["database:anphat_shop"],
                     "state": "succeeded", "job_uuid": None, "requested_by": user_ref(1),
                     "created_at": "2026-11-19T10:02:00+07:00", "finished_at": "2026-11-19T10:04:30+07:00",
                     "result": {"restored_paths": [], "databases": ["anphat_shop_r20261119"],
                                "pre_restore_snapshot_uuid": None}, "error": None})

    # Account đã chấm dứt chờ purge nhưng snapshot cuối chưa kiểm chứng → chưa xác nhận purge được (D-87).
    import copy
    old = copy.deepcopy(ACCOUNTS[3])
    old.update({"uuid": u("account", 40), "username": "hoidong", "uid": 20020, "home_path": "/home/hoidong",
                "owner": user_ref(2), "terminated_at": "2026-11-12T09:00:00+07:00",
                "purge_after": "2026-12-12T09:00:00+07:00", **ts("2026-10-02T09:00:00+07:00", "2026-11-12T09:00:00+07:00")})
    old["usage"]["backup_mb"]["used"] = 820
    ACCOUNTS.append(old)
    final = {"uuid": u("snapshot", 120), "hosting_account": {"uuid": old["uuid"], "username": "hoidong"},
             "destination": {"uuid": s3["uuid"], "name": s3["name"]}, "repository_uuid": None,
             "scope_type": "hosting_account", "website": None, "databases": [], "restic_snapshot_id": "6d02b7e3",
             "size_mb": 820.0, "taken_at": "2026-11-20T07:40:00+07:00", "verified_at": None,
             "contents": ["files", "databases", "config"], "tags": ["final", "pre-purge"], "panel_version": "0.1.0-alpha",
             "locked_until": _iso_plus_days("2026-11-20T07:40:00+07:00", 30)}
    SNAPSHOTS.append(final)
    PURGES.append({"uuid": u("purge", 2), "hosting_account": {"uuid": old["uuid"], "username": "hoidong"},
                   "requested_by": user_ref(0), "confirmed_by": None, "final_backup_snapshot_uuid": final["uuid"],
                   "backup_verified_at": None, "scheduled_for": "2026-12-12T09:00:00+07:00", "completed_at": None,
                   "objects": [], **ts("2026-11-20T07:35:00+07:00", "2026-11-20T07:40:00+07:00")})

    BACKUP_OVERVIEW.update({
        "rules": [{"key": "copies", "ok": True, "value": 3, "reason": None},
                  {"key": "media", "ok": True, "value": 2, "reason": None},
                  {"key": "offsite", "ok": True, "value": 1, "reason": None},
                  {"key": "immutable", "ok": True, "value": 1, "reason": None},
                  {"key": "errors", "ok": False, "value": 2, "reason": "SFTP văn phòng HCM kiểm tra lỗi; Cấu hình srv-hn-01 hằng ngày thất bại"}],
        "last_backup_at": "2026-11-20T06:02:00+07:00", "last_verified_at": "2026-11-20T03:25:00+07:00", "failed_24h": 1,
        "destinations": [{"uuid": d["uuid"], "name": d["name"], "type": d["type"], "used_mb": d["used_mb"],
                          "immutable": bool(d["append_only"] or d["immutable_days"]), "last_check_ok": d["last_check_ok"]}
                         for d in BACKUP_DESTS],
        "running": [],
        "quota": [{"hosting_account": {"uuid": a["uuid"], "username": a["username"]},
                   "used_mb": a["usage"]["backup_mb"]["used"], "limit_mb": a["usage"]["backup_mb"]["limit"],
                   "state": quota_state(a)} for a in live if quota_state(a) != "ok"],
    })


def _recompute() -> None:
    """Mọi số tổng hợp tính từ dữ liệu chi tiết: không có số viết tay lệch nhau."""
    def count(items, key, uuid):
        return sum(1 for x in items if (x.get(key) or {}).get("uuid") == uuid)

    live = [a for a in ACCOUNTS if a["lifecycle_state"] != "terminated"]
    for a in ACCOUNTS:
        us = a["usage"]
        us["websites"]["used"] = count(WEBSITES, "hosting_account", a["uuid"])
        us["databases"]["used"] = count(DATABASES, "hosting_account", a["uuid"])
        us["ftp_accounts"]["used"] = count(SFTP, "hosting_account", a["uuid"])
        us["cron_jobs"]["used"] = count(CRON, "hosting_account", a["uuid"])
    for s in SERVERS:
        s["account_count"] = sum(1 for a in live if a["server"]["uuid"] == s["uuid"])
    for p in PACKAGES:
        p["account_count"] = sum(1 for a in live if a["package"]["uuid"] == p["uuid"])
    for v in PACKAGE_VERSIONS:
        v["account_count"] = sum(1 for a in live if a["package"]["uuid"] == v["package_uuid"]
                                 and a["package"]["version"] == v["version"])
    # Zone đầu dùng DNS_RECORDS; zone thêm ở Phase 2 có 4 record mặc định (A @, CNAME www, MX, TXT SPF)
    # do API giả lập sinh ra khi đọc lần đầu.
    for i, z in enumerate(DNS_ZONES):
        z["records_count"] = len(DNS_RECORDS) if i == 0 else 4
    CAPACITY["account_count"] = SERVERS[0]["account_count"]

    DASHBOARD["counts"] = {"servers": len(SERVERS), "hosting_accounts": len(live), "websites": len(WEBSITES),
                           "databases": len(DATABASES), "users": len(USERS), "packages": len(PACKAGES)}
    DASHBOARD["package_distribution"] = [{"code": p["code"], "accounts": p["account_count"]} for p in PACKAGES]
    DASHBOARD["alerts_firing"] = sum(1 for a in ALERTS if a["state"] == "firing")
    DASHBOARD["jobs_running"] = sum(1 for j in JOBS if j["state"] == "running")
    DASHBOARD["security_events_24h"] = sum(SECURITY_OVERVIEW["events_24h"].values())

    PORTAL_OVERVIEW["accounts"] = [{"hosting_account": {"uuid": a["uuid"], "username": a["username"]},
                                    "lifecycle_state": a["lifecycle_state"], "usage": a["usage"]}
                                   for a in live if a["owner"]["uuid"] == USERS[2]["uuid"]]
    PORTAL_OVERVIEW["notifications_unread"] = sum(1 for n in NOTIFICATIONS if n["read_at"] is None)


_expand()

WORDPRESS_DETAIL["site"] = WORDPRESS[0]
for _p in BACKUP_POLICIES:
    _p.setdefault("volume_consistency", None)
for _s in SNAPSHOTS:
    _s.setdefault("volumes", [])
BACKUP_POLICIES.append({**BACKUP_POLICIES[0], "uuid": u("backup_policy", 9), "name": "Docker volume hằng đêm",
                        "scope_type": "compose_project", "scope_uuid": COMPOSE[1]["uuid"], "contents": ["docker_volumes"],
                        "volume_consistency": "pause", "excludes": [], "schedule": "10 2 * * *",
                        "last_status": "succeeded"})
SNAPSHOTS.append({**SNAPSHOTS[0], "uuid": u("snapshot", 40), "hosting_account": None, "scope_type": "compose_project",
                  "website": None, "databases": [], "volumes": ["bi-data"], "contents": ["docker_volumes"],
                  "restic_snapshot_id": "7d3e9a1f", "size_mb": 1790.2, "taken_at": "2026-11-20T02:12:00+07:00",
                  "tags": ["docker", "compose:bi"]})
_UPTIME = next(w for w in WEBSITES if w["primary_domain"] == "uptime.intranet.itso.vn")
COMPOSE[2]["websites"] = [{"uuid": _UPTIME["uuid"], "domain": _UPTIME["primary_domain"], "service": "app", "ssl": True}]

NODE_ENROLL_REQUEST = {
    "token": "itso_enr_7Hk2pQ9xVb3mN6tRw4Yc8Lz1Ds5Fj0Ga",
    "csr": "-----BEGIN CERTIFICATE REQUEST-----\nMIHzMIGaAgEAMDgxNjA0BgNVBAMMLTAxOTM4YTAyLTAwMDQtNzAwMC04MDAwLTAw\n-----END CERTIFICATE REQUEST-----\n",
    "hostname": "srv-hn-03.itso.local", "ip_addresses": ["10.10.1.13"],
    "facts": {"os": "Ubuntu 24.04.1 LTS", "kernel": "6.8.0-48-generic", "arch": "amd64", "agent_version": "0.2.0-dev"},
}
NODE_ENROLLMENT = {
    "server_uuid": "01938a02-0004-7000-8000-000002000004",
    "cert_pem": "-----BEGIN CERTIFICATE-----\nMIIBkTCCATegAwIBAgIUQ2hhcmdl\n-----END CERTIFICATE-----\n",
    "chain_pem": "-----BEGIN CERTIFICATE-----\nMIIBnDCCAUKgAwIBAgIUSVRTTy1DQQ\n-----END CERTIFICATE-----\n",
    "ca_sha256": CA_SHA256, "hmac_key": "q3Vx9-Lm2Pz7Rt4Kc8Wn1Ys6Hd0Bf5Ga3Je9Ui2Oa7E",
    "relay_url": "https://admin.itso.local:28444", "cert_not_after": "2026-12-21T09:00:00+07:00",
}

# ================================================================ Phase 11: giám sát, cảnh báo, thông báo (11.0)
METRICS.update({"unit": "pct", "source": "samples", "limit": None})
for _r in ALERT_RULES:
    _r.update({"is_default": False, "repeat_sec": 14400, "firing_count": 0})
ALERT_RULES[1]["is_default"] = True  # Disk server > 90%
for _k, (_name, _metric, _scope, _op, _thr, _for, _sev, _ch) in enumerate([
    ("Server mất kết nối", "agent_offline_sec", "server", "gte", 90, 0, "critical", ["in_app", "email", "telegram"]),
    ("Inode server > 90%", "inode_pct", "server", "gt", 90, 300, "high", ["in_app", "email"]),
    ("Dịch vụ lõi dừng", "service_down", "server", "gte", 1, 120, "high", ["in_app", "email"]),
    ("Website không phản hồi", "uptime_down", "website", "gte", 1, 0, "high", ["in_app", "email", "webhook"]),
    ("Chứng chỉ còn ≤ 7 ngày", "cert_days", "website", "lte", 7, 0, "medium", ["in_app", "email"]),
    ("Backup lỗi", "backup_failed", "hosting_account", "gte", 1, 0, "high", ["in_app", "email"]),
]):
    ALERT_RULES.append({"uuid": u("alert_rule", 10 + _k), "name": _name, "metric": _metric, "scope_type": _scope,
                        "scope_uuid": None, "operator": _op, "threshold": _thr, "for_sec": _for, "severity": _sev,
                        "channels": _ch, "enabled": True, "is_default": True, "repeat_sec": 14400, "firing_count": 0,
                        **ts()})
_RULE = {r["name"]: r for r in ALERT_RULES}


def _alert_ref(name):
    return {"uuid": _RULE[name]["uuid"], "name": name}


ALERTS[0].update({"message": "CPU srv-hcm-01 91,3% (ngưỡng 85%) trong 10 phút", "server": server_ref(2),
                  "acknowledged_by": None, "acknowledged_at": None, "silenced_until": None, "last_notified_at": T2})
ALERTS[1].update({"message": "Disk srv-hn-01 91,8% (ngưỡng 90%)", "server": server_ref(0), "acknowledged_by": None,
                  "acknowledged_at": None, "silenced_until": None, "last_notified_at": "2026-11-19T02:15:00+07:00"})
ALERTS[2].update({"state": "firing", "message": "Quota disk thientam 96,4% (ngưỡng 95%)", "server": server_ref(0),
                  "acknowledged_by": user_ref(1), "acknowledged_at": "2026-11-20T07:52:00+07:00", "silenced_until": None,
                  "last_notified_at": "2026-11-20T07:41:00+07:00"})
ALERTS.extend([
    {"uuid": u("alert", 4), "rule": _alert_ref("Server mất kết nối"), "severity": "critical", "state": "firing",
     "resource": {"type": "server", "uuid": SERVERS[2]["uuid"]}, "value": 1260,
     "message": "srv-hcm-01 không gửi heartbeat 21 phút; job mới chờ node quay lại", "server": server_ref(2),
     "started_at": "2026-11-20T07:54:00+07:00", "resolved_at": None, "acknowledged_by": None, "acknowledged_at": None,
     "silenced_until": None, "last_notified_at": "2026-11-20T07:54:30+07:00"},
    {"uuid": u("alert", 5), "rule": _alert_ref("Website không phản hồi"), "severity": "high", "state": "firing",
     "resource": {"type": "website", "uuid": WEBSITES[15]["uuid"]}, "value": 1,
     "message": "intranet.itso.vn trả 502 ba lần liên tiếp", "server": server_ref(0),
     "started_at": "2026-11-20T08:02:00+07:00", "resolved_at": None, "acknowledged_by": None, "acknowledged_at": None,
     "silenced_until": "2026-11-20T09:02:00+07:00", "last_notified_at": "2026-11-20T08:02:10+07:00"},
    {"uuid": u("alert", 6), "rule": {"uuid": ALERT_RULES[2]["uuid"], "name": ALERT_RULES[2]["name"]},
     "severity": "medium", "state": "pending", "resource": {"type": "server", "uuid": SERVERS[1]["uuid"]}, "value": 92.6,
     "message": "RAM srv-hn-02 92,6% (ngưỡng 90%) mới 6/15 phút", "server": server_ref(1),
     "started_at": "2026-11-20T08:09:00+07:00", "resolved_at": None, "acknowledged_by": None, "acknowledged_at": None,
     "silenced_until": None, "last_notified_at": None},
    {"uuid": u("alert", 7), "rule": _alert_ref("Chứng chỉ còn ≤ 7 ngày"), "severity": "medium", "state": "resolved",
     "resource": {"type": "website", "uuid": WEBSITES[7]["uuid"]}, "value": 6,
     "message": "saomai.edu.vn còn 6 ngày; đã gia hạn", "server": server_ref(1),
     "started_at": "2026-11-17T03:17:00+07:00", "resolved_at": "2026-11-17T03:19:00+07:00", "acknowledged_by": None,
     "acknowledged_at": None, "silenced_until": None, "last_notified_at": "2026-11-17T03:17:20+07:00"},
])
for _r in ALERT_RULES:
    _r["firing_count"] = sum(1 for a in ALERTS if a["rule"]["uuid"] == _r["uuid"] and a["state"] == "firing")
DASHBOARD["alerts_firing"] = sum(1 for a in ALERTS if a["state"] == "firing")
DASHBOARD["alerts_recent"] = sorted([a for a in ALERTS if a["state"] == "firing"],
                                    key=lambda a: a["started_at"], reverse=True)[:5]
ALERT_PREVIEW = {"matches": 1, "evaluated_at": T2, "resources": [
    {"resource": {"type": "server", "uuid": SERVERS[0]["uuid"]}, "label": "srv-hn-01", "value": 81.4}]}

_CERT = {0: "2027-01-28T07:00:00+07:00", 1: "2027-01-28T07:00:00+07:00", 4: "2027-02-03T07:00:00+07:00",
         7: "2027-02-13T07:00:00+07:00", 15: "2026-12-01T07:00:00+07:00", 18: "2026-12-26T07:00:00+07:00"}
for _c in UPTIME:
    _idx = next(i for i, w in enumerate(WEBSITES) if w["uuid"] == _c["website"]["uuid"])
    _down = _c["last_status"] is None or _c["last_status"] >= 400
    _c.update({"enabled": True, "path": "/", "keyword": None, "state": "down" if _down else "up",
               "consecutive_failures": 4 if _down else 0,
               "last_error": "HTTP 502 Bad Gateway" if _down else None,
               "uptime_24h": 96.5 if _down else 100.0, "uptime_7d": 98.9 if _down else min(100.0, _c["uptime_30d"] + 0.02),
               "cert_expires_at": _CERT.get(_idx), "down_since": "2026-11-20T08:00:00+07:00" if _down else None})
UPTIME[0]["keyword"] = "An Phát"
UPTIME.append({"uuid": u("uptime_check", 9), "website": site_ref(13), "url": "https://gionui.vn/wp-login.php",
               "interval_sec": 300, "last_status": None, "last_latency_ms": None, "uptime_30d": 99.8,
               "last_checked_at": "2026-11-18T17:00:00+07:00", "enabled": False, "path": "/wp-login.php", "keyword": None,
               "state": "paused", "consecutive_failures": 0, "last_error": None, "uptime_24h": 100.0, "uptime_7d": 99.8,
               "cert_expires_at": None, "down_since": None})
UPTIME_RESULTS = []
for _k in range(24):
    _m = 15 - _k
    _at = "2026-11-20T%02d:%02d:00+07:00" % (8 + (_m // 60) if _m >= 0 else 7, _m % 60)
    _ok = _k not in (9, 10)
    UPTIME_RESULTS.append({"at": _at, "ok": _ok, "status": 200 if _ok else 503,
                           "latency_ms": 160 + (_k * 37) % 90 if _ok else 10000,
                           "error": None if _ok else "HTTP 503 Service Unavailable"})

ACCOUNT_USAGE = []
for _i, (_cpu, _io_r, _io_w, _tasks) in {0: (35.0, 210_000, 95_000, 42), 1: (6.5, 12_000, 4_000, 11),
                                          4: (18.2, 88_000, 61_000, 27), 7: (54.8, 340_000, 260_000, 63),
                                          9: (12.1, 40_000, 22_000, 19)}.items():
    _a = ACCOUNTS[_i]
    _u = _a["usage"]
    ACCOUNT_USAGE.append({"hosting_account": acc_ref(_i), "server": _a["server"], "cpu_pct": _cpu,
                          "ram_mb": float(_u["ram_mb"]["used"]), "ram_limit_mb": _u["ram_mb"]["limit"],
                          "io_read_bps": float(_io_r), "io_write_bps": float(_io_w), "tasks": _tasks,
                          "disk_mb": float(_u["disk_mb"]["used"]), "disk_limit_mb": _u["disk_mb"]["limit"],
                          "sampled_at": "2026-11-20T08:15:00+07:00"})
ACCOUNT_USAGE.sort(key=lambda r: -r["cpu_pct"])

NOTIFICATION_CHANNELS = [
    {"uuid": u("notification_channel", 1), "type": "email", "name": "Nhóm vận hành",
     "enabled": True, "config": {"recipients": ["ops@itso.vn", "truc-ca@itso.vn"], "chat_id": None, "url": None,
                                 "allow_private_network": False},
     "secret_set": False, "last_delivery": {"state": "sent", "at": "2026-11-20T07:54:31+07:00", "error": None}, **ts()},
    {"uuid": u("notification_channel", 2), "type": "telegram", "name": "Telegram trực ca",
     "enabled": True, "config": {"recipients": [], "chat_id": "-1001234567890", "url": None, "allow_private_network": False},
     "secret_set": True, "last_delivery": {"state": "sent", "at": "2026-11-20T07:54:32+07:00", "error": None}, **ts()},
    {"uuid": u("notification_channel", 3), "type": "webhook", "name": "Webhook Mattermost",
     "enabled": True, "config": {"recipients": [], "chat_id": None, "url": "https://chat.itso.vn/hooks/k3x9w2",
                                 "allow_private_network": False},
     "secret_set": True, "last_delivery": {"state": "failed", "at": "2026-11-20T08:02:41+07:00",
                                           "error": "HTTP 500 sau 3 lần thử"}, **ts()},
    {"uuid": u("notification_channel", 4), "type": "webhook", "name": "Webhook phòng máy (mạng riêng)",
     "enabled": False, "config": {"recipients": [], "chat_id": None, "url": "http://10.10.5.30:8080/alert",
                                  "allow_private_network": True},
     "secret_set": True, "last_delivery": None, **ts()},
]


def _ch(i):
    c = NOTIFICATION_CHANNELS[i]
    return {"uuid": c["uuid"], "name": c["name"], "type": c["type"]}


NOTIFICATION_DELIVERIES = [
    {"uuid": u("notification_delivery", 1), "channel": _ch(0), "event_type": "alert.firing",
     "title": "[CRITICAL] srv-hcm-01 mất kết nối", "severity": "critical", "state": "sent", "attempts": 1,
     "error": None, "response_code": 250, "created_at": "2026-11-20T07:54:30+07:00",
     "sent_at": "2026-11-20T07:54:31+07:00", "next_retry_at": None},
    {"uuid": u("notification_delivery", 2), "channel": _ch(2), "event_type": "alert.firing",
     "title": "[HIGH] intranet.itso.vn không phản hồi", "severity": "high", "state": "failed", "attempts": 3,
     "error": "HTTP 500 Internal Server Error", "response_code": 500, "created_at": "2026-11-20T08:02:10+07:00",
     "sent_at": None, "next_retry_at": None},
    {"uuid": u("notification_delivery", 3), "channel": _ch(1), "event_type": "alert.firing",
     "title": "[CRITICAL] srv-hcm-01 mất kết nối", "severity": "critical", "state": "sent", "attempts": 1,
     "error": None, "response_code": 200, "created_at": "2026-11-20T07:54:30+07:00",
     "sent_at": "2026-11-20T07:54:32+07:00", "next_retry_at": None},
    {"uuid": u("notification_delivery", 4), "channel": _ch(2), "event_type": "backup.failed",
     "title": "Backup thientam lỗi", "severity": "high", "state": "retrying", "attempts": 2,
     "error": "Hết thời gian chờ (5 giây)", "response_code": None, "created_at": "2026-11-20T08:10:00+07:00",
     "sent_at": None, "next_retry_at": "2026-11-20T08:25:00+07:00"},
    {"uuid": u("notification_delivery", 5), "channel": _ch(3), "event_type": "channel.test",
     "title": "Tin thử từ ITSO Panel", "severity": "info", "state": "blocked", "attempts": 0,
     "error": "Địa chỉ 169.254.169.254 thuộc dải link-local, luôn bị chặn", "response_code": None,
     "created_at": "2026-11-19T15:20:00+07:00", "sent_at": None, "next_retry_at": None},
    {"uuid": u("notification_delivery", 6), "channel": _ch(0), "event_type": "alert.resolved",
     "title": "[RESOLVED] Disk srv-hn-01 về 84%", "severity": "info", "state": "sent", "attempts": 1, "error": None,
     "response_code": 250, "created_at": "2026-11-19T02:40:10+07:00", "sent_at": "2026-11-19T02:40:11+07:00",
     "next_retry_at": None},
]
for _c in NOTIFICATION_CHANNELS:
    _d = next((d for d in sorted(NOTIFICATION_DELIVERIES, key=lambda d: d["created_at"], reverse=True)
               if d["channel"]["uuid"] == _c["uuid"] and d["state"] in ("sent", "failed", "blocked")), None)
    _c["last_delivery"] = ({"state": _d["state"], "at": _d["sent_at"] or _d["created_at"], "error": _d["error"]}
                           if _d else None)

_ALL = ["super_admin", "admin"]
NOTIFICATION_EVENTS = [
    {"type": t, "group": g, "severity": sev, "audiences": aud, "channels": ch, "in_app_locked": sev == "critical"}
    for t, g, sev, aud, ch in [
        ("alert.firing", "monitoring", "high", _ALL, ["in_app", "email", "telegram"]),
        ("alert.resolved", "monitoring", "info", _ALL, ["in_app", "email"]),
        ("server.unreachable", "monitoring", "critical", _ALL, ["in_app", "email", "telegram"]),
        ("website.down", "monitoring", "high", _ALL + ["user"], ["in_app", "email"]),
        ("website.up", "monitoring", "info", _ALL + ["user"], ["in_app"]),
        ("quota.warning", "account", "medium", _ALL + ["user"], ["in_app", "email"]),
        ("quota.exceeded", "account", "high", _ALL + ["user"], ["in_app", "email"]),
        ("account.suspended", "account", "high", _ALL + ["user"], ["in_app", "email"]),
        ("account.unsuspended", "account", "info", ["user"], ["in_app", "email"]),
        ("certificate.expiring", "ssl", "medium", _ALL + ["user"], ["in_app", "email"]),
        ("certificate.renew_failed", "ssl", "high", _ALL + ["user"], ["in_app", "email"]),
        ("backup.failed", "backup", "high", _ALL + ["user"], ["in_app", "email"]),
        ("backup.succeeded", "backup", "info", _ALL, ["in_app"]),
        ("job.failed", "jobs", "medium", _ALL + ["user"], ["in_app"]),
        ("security.high", "security", "critical", _ALL, ["in_app", "email", "telegram"]),
        ("wordpress.rolled_back", "wordpress", "high", _ALL + ["user"], ["in_app", "email"]),
    ]
]


# ================================================================ Phase 12 (mockup 12.0, D-108…D-115)
# Import từ panel khác (aaPanel, HestiaCP, Nginx thuần) trên cùng máy: quét chỉ đọc → kế hoạch → chọn + map gói/USER
# → chạy theo account → báo cáo khác biệt → cutover/rollback. Máy nguồn không bị sửa (D-108).
def _w(code, msg):
    return {"code": code, "message": msg}


def _target(username, pkg=None, user=None, new_user=None):
    return {"username": username, "package": pkg_ref(*pkg) if pkg else None,
            "user": user_ref(user) if user is not None else None, "new_user": new_user}


_IMP = [u("import", n) for n in (1, 2, 3)]
IMPORT_ITEMS = [
    # Import 1: aaPanel trên srv-hn-01, đã quét, đang lập kế hoạch.
    {"uuid": u("import_item", 1), "import_uuid": _IMP[0], "domain": "shop.anphatgroup.vn",
     "aliases": ["www.shop.anphatgroup.vn"], "docroot": "/www/wwwroot/shop.anphatgroup.vn", "php_version": "8.2",
     "ssl": "valid", "ssl_expires_at": "2027-01-30T07:00:00+07:00", "size_mb": 1840,
     "databases": [{"name": "shop_anphat", "size_mb": 412}], "crons": 2, "system_user": "www",
     "warnings": [], "selected": True,
     "target": _target("shopanphat", (1, 1), 2), "state": "pending", "progress": 0, "result": None},
    {"uuid": u("import_item", 2), "import_uuid": _IMP[0], "domain": "tintuc.anphatgroup.vn", "aliases": [],
     "docroot": "/www/wwwroot/tintuc.anphatgroup.vn", "php_version": "7.4", "ssl": "expired",
     "ssl_expires_at": "2026-10-02T07:00:00+07:00", "size_mb": 620,
     "databases": [{"name": "tintuc", "size_mb": 96}], "crons": 0, "system_user": "www",
     "warnings": [_w("php_missing", "PHP 7.4 không có trong ITSO; sẽ dùng PHP 8.1 (kiểm tra tương thích trước cutover)"),
                  _w("ssl_expired", "Chứng chỉ đã hết hạn; sẽ cấp mới bằng ACME sau cutover")],
     "selected": True, "target": _target("tintucap", (0, 2), 2), "state": "pending", "progress": 0, "result": None},
    {"uuid": u("import_item", 3), "import_uuid": _IMP[0], "domain": "anphat.vn", "aliases": ["www.anphat.vn"],
     "docroot": "/www/wwwroot/anphat.vn", "php_version": "8.3", "ssl": "valid",
     "ssl_expires_at": "2027-02-16T07:00:00+07:00", "size_mb": 2310,
     "databases": [{"name": "anphat_wp", "size_mb": 188}], "crons": 1, "system_user": "www",
     "warnings": [_w("domain_exists", "Domain anphat.vn đã có trong ITSO (account anphat); bỏ chọn hoặc xóa site cũ trước")],
     "selected": False, "target": _target("anphatold", (1, 1), 2), "state": "skipped", "progress": 0, "result": None},
    {"uuid": u("import_item", 4), "import_uuid": _IMP[0], "domain": "kho.anphatgroup.vn", "aliases": [],
     "docroot": "/www/wwwroot/kho.anphatgroup.vn", "php_version": "8.1", "ssl": "none", "ssl_expires_at": None,
     "size_mb": 9650, "databases": [{"name": "kho_erp", "size_mb": 38400}], "crons": 4, "system_user": "www",
     "warnings": [_w("db_large", "Database kho_erp 37,5 GB vượt hạn mức gói Business (10 GB/DB)"),
                  _w("quota_exceeded", "Dung lượng vượt gói đã chọn; chọn gói Pro")],
     "selected": True, "target": _target("khoap", (2, 1), None, {"name": "Kho An Phát", "email": "kho@anphatgroup.vn"}),
     "state": "pending", "progress": 0, "result": None},
    # Import 2: HestiaCP trên srv-hn-02, đã chạy xong, chờ cutover.
    {"uuid": u("import_item", 5), "import_uuid": _IMP[1], "domain": "hr.itso.vn", "aliases": [],
     "docroot": "/home/hr/web/hr.itso.vn/public_html", "php_version": "8.3", "ssl": "valid",
     "ssl_expires_at": "2027-01-12T07:00:00+07:00", "size_mb": 740,
     "databases": [{"name": "hr_portal", "size_mb": 210}], "crons": 1, "system_user": "hr", "warnings": [],
     "selected": True, "target": _target("hrportal", (1, 1), 3), "state": "done", "progress": 100,
     "result": {"hosting_account": None, "files": 18342, "bytes": 775946240, "skipped": 3,
                "skipped_reasons": ["2 symlink trỏ ra ngoài docroot", "1 socket"], "db_tables": 47, "db_rows_match": True,
                "certificate": "reused", "error": None}},
    {"uuid": u("import_item", 6), "import_uuid": _IMP[1], "domain": "wiki.itso.vn", "aliases": ["docs.itso.vn"],
     "docroot": "/home/hr/web/wiki.itso.vn/public_html", "php_version": "8.2", "ssl": "valid",
     "ssl_expires_at": "2027-01-12T07:00:00+07:00", "size_mb": 312, "databases": [], "crons": 0,
     "system_user": "hr", "warnings": [], "selected": True, "target": _target("hrportal", (1, 1), 3), "state": "done",
     "progress": 100,
     "result": {"hosting_account": None, "files": 4210, "bytes": 327155712, "skipped": 0, "skipped_reasons": [],
                "db_tables": 0, "db_rows_match": True, "certificate": "reused", "error": None}},
    {"uuid": u("import_item", 7), "import_uuid": _IMP[1], "domain": "cu.itso.vn", "aliases": [],
     "docroot": "/home/legacy/web/cu.itso.vn/public_html", "php_version": "8.1", "ssl": "none", "ssl_expires_at": None,
     "size_mb": 85, "databases": [{"name": "legacy_cu", "size_mb": 12}], "crons": 0, "system_user": "legacy",
     "warnings": [], "selected": True, "target": _target("legacycu", (0, 2), 3), "state": "failed", "progress": 60,
     "result": {"hosting_account": None, "files": 2104, "bytes": 89128960, "skipped": 0, "skipped_reasons": [],
                "db_tables": 0, "db_rows_match": False, "certificate": None,
                "error": "Dump legacy_cu lỗi: bảng wp_options bị hỏng (Incorrect key file); sửa ở máy nguồn rồi chạy lại mục này"}},
]
IMPORTS = [
    {"uuid": _IMP[0], "source": "aapanel", "server": server_ref(0), "state": "planned",
     "source_version": "aaPanel 7.0.11", "scanned_at": "2026-11-20T07:40:00+07:00", "error": None,
     "summary": {"sites": 4, "databases": 4, "crons": 7, "warnings": 5, "selected": 3},
     "cutover_at": None, "created_by": user_ref(0), **ts("2026-11-20T07:38:00+07:00", "2026-11-20T07:52:00+07:00")},
    {"uuid": _IMP[1], "source": "hestia", "server": server_ref(1), "state": "partially_failed",
     "source_version": "HestiaCP 1.8.12", "scanned_at": "2026-11-19T09:05:00+07:00", "error": None,
     "summary": {"sites": 3, "databases": 2, "crons": 1, "warnings": 0, "selected": 3},
     "cutover_at": None, "created_by": user_ref(0), **ts("2026-11-19T09:02:00+07:00", "2026-11-19T10:41:00+07:00")},
    {"uuid": _IMP[2], "source": "nginx", "server": server_ref(0), "state": "scan_failed", "source_version": None,
     "scanned_at": "2026-11-18T16:20:00+07:00",
     "error": "Không tìm thấy vhost nào có root/server_name trong /etc/nginx/sites-enabled",
     "summary": {"sites": 0, "databases": 0, "crons": 0, "warnings": 0, "selected": 0},
     "cutover_at": None, "created_by": user_ref(0), **ts("2026-11-18T16:19:00+07:00", "2026-11-18T16:20:00+07:00")},
]

# CIS Ubuntu 24.04 L1 (phần liên quan máy chủ hosting), chỉ đọc (D-109).
def _cis(cid, group, title, status, evidence, remediation=None, fix_href=None):
    return {"id": cid, "group": group, "title": title, "status": status, "evidence": evidence,
            "remediation": remediation, "fix_href": fix_href}


CIS_REPORT = {
    "server": server_ref(0), "profile": "CIS Ubuntu 24.04 L1 (hosting)", "audited_at": "2026-11-20T06:00:00+07:00",
    "items": [
        _cis("1.1.2.1", "filesystem", "/tmp là phân vùng riêng", "pass", "tmpfs on /tmp"),
        _cis("1.1.2.3", "filesystem", "/tmp có nosuid", "pass", "tmpfs /tmp rw,nosuid,nodev,noexec"),
        _cis("1.1.2.4", "filesystem", "/tmp có noexec", "pass", "tmpfs /tmp rw,nosuid,nodev,noexec"),
        _cis("1.1.3.1", "filesystem", "/var là phân vùng riêng", "fail", "/var nằm trên /",
             "Tách /var khi cài lại máy; không sửa được tại chỗ an toàn"),
        _cis("1.3.1.2", "access", "AppArmor bật khi khởi động", "pass", "apparmor=1 security=apparmor"),
        _cis("1.3.1.3", "access", "Mọi profile AppArmor ở enforce hoặc complain", "pass", "54 profile, 0 unconfined"),
        _cis("1.5.1", "access", "ASLR bật (kernel.randomize_va_space = 2)", "pass", "kernel.randomize_va_space = 2"),
        _cis("1.5.3", "access", "Tắt core dump cho chương trình setuid", "fail", "fs.suid_dumpable = 2",
             "Đặt fs.suid_dumpable = 0 trong /etc/sysctl.d"),
        _cis("2.1.1", "services", "Không chạy autofs", "na", "autofs không cài"),
        _cis("2.1.6", "services", "Không chạy dịch vụ NFS", "pass", "nfs-server không cài"),
        _cis("2.1.12", "services", "Không chạy rpcbind", "pass", "rpcbind không cài"),
        _cis("2.1.16", "services", "Không chạy SNMP", "pass", "snmpd không cài"),
        _cis("2.1.21", "services", "MTA chỉ nghe trên loopback", "pass", "postfix inet_interfaces = loopback-only"),
        _cis("2.4.1.2", "access", "Quyền /etc/crontab 600 root:root", "fail", "/etc/crontab 644 root:root",
             "chmod 600 /etc/crontab"),
        _cis("3.3.1", "network", "Tắt IP forwarding", "na", "Docker đang bật trên máy (cần forwarding)"),
        _cis("3.3.2", "network", "Không gửi ICMP redirect", "pass", "net.ipv4.conf.all.send_redirects = 0"),
        _cis("3.3.5", "network", "Bỏ qua ICMP redirect", "pass", "net.ipv4.conf.all.accept_redirects = 0"),
        _cis("3.3.8", "network", "Bật TCP SYN cookies", "pass", "net.ipv4.tcp_syncookies = 1"),
        _cis("3.3.9", "network", "Bỏ qua IPv6 router advertisement", "fail", "net.ipv6.conf.all.accept_ra = 1",
             "Đặt net.ipv6.conf.all.accept_ra = 0 nếu không dùng SLAAC"),
        _cis("4.1.1", "network", "Có tường lửa với policy mặc định chặn", "pass", "table inet itso, policy drop",
             None, "/admin/servers/%s/firewall" % SERVERS[0]["uuid"]),
        _cis("5.1.4", "access", "SSH: giới hạn người dùng được đăng nhập", "pass", "AllowGroups itso-ssh sudo"),
        _cis("5.1.7", "access", "SSH: ClientAliveInterval ≤ 300", "pass", "ClientAliveInterval 300"),
        _cis("5.1.12", "access", "SSH: MaxAuthTries ≤ 4", "pass", "MaxAuthTries 3", None, "/admin/security/ssh"),
        _cis("5.1.20", "access", "SSH: PermitRootLogin no", "pass", "PermitRootLogin no", None, "/admin/security/ssh"),
        _cis("5.1.21", "access", "SSH: PasswordAuthentication no", "pass", "PasswordAuthentication no", None,
             "/admin/security/ssh"),
        _cis("5.3.3.2.1", "accounts", "Mật khẩu tối thiểu 14 ký tự (pam_pwquality)", "fail", "minlen chưa đặt",
             "Đặt minlen = 14 trong /etc/security/pwquality.conf"),
        _cis("5.4.2.1", "accounts", "Chỉ root có UID 0", "pass", "root"),
        _cis("5.4.2.4", "accounts", "Không có tài khoản mật khẩu rỗng", "pass", "0 tài khoản"),
        _cis("6.1.1", "logging", "auditd đã cài và chạy", "fail", "auditd không cài",
             "Cài auditd (Software › auditd) và bật quy tắc tối thiểu"),
        _cis("6.2.1.1", "logging", "journald lưu bền vững", "pass", "Storage=persistent"),
        _cis("6.2.2.1", "logging", "Quyền file log hợp lệ", "pass", "/var/log: không file nào ghi được bởi other"),
        _cis("7.1.1", "filesystem", "Quyền /etc/passwd 644", "pass", "644 root:root"),
        _cis("7.1.5", "filesystem", "Quyền /etc/shadow 640", "pass", "640 root:shadow"),
        _cis("7.1.11", "filesystem", "Không có file ghi được bởi mọi người ngoài /tmp", "pass", "0 file"),
        _cis("8.1.1", "updates", "unattended-upgrades bật cho bản vá bảo mật", "pass", "security_only=true",
             None, "/admin/servers/%s/software" % SERVERS[0]["uuid"]),
        _cis("8.1.2", "updates", "Không còn bản vá bảo mật chờ cài", "fail", "4 gói (openssl, libc6, …)",
             "Chờ unattended-upgrades hoặc cài trong cửa sổ bảo trì", "/admin/servers/%s/software" % SERVERS[0]["uuid"]),
    ],
}
CIS_REPORT["passed"] = sum(1 for x in CIS_REPORT["items"] if x["status"] == "pass")
CIS_REPORT["failed"] = sum(1 for x in CIS_REPORT["items"] if x["status"] == "fail")
CIS_REPORT["not_applicable"] = sum(1 for x in CIS_REPORT["items"] if x["status"] == "na")
CIS_REPORT["score"] = round(100 * CIS_REPORT["passed"] / (CIS_REPORT["passed"] + CIS_REPORT["failed"]))

# Cập nhật hệ thống: lịch sử update/rollback + journal dở dang sau mất điện (D-114).
SYSTEM_UPDATES.update({
    "current_version": "0.5.0-beta", "commit": "359ae17", "channel": "beta", "latest_version": "1.0.0-rc.1",
    "update_available": True, "checked_at": "2026-11-20T06:00:00+07:00",
    "update_command": "sudo itso update --release-dir /var/lib/itso/releases/incoming",
    "repair_command": "sudo itso repair --fix",
    "releases": [{"version": "0.5.0-beta", "active": True}, {"version": "0.1.0-alpha", "active": False}],
    "journal": {"version_to": "1.0.0-rc.1", "step": "migrated", "started_at": "2026-11-20T02:10:00+07:00",
                "interrupted": True,
                "hint": "Update bị ngắt sau bước migrate (mất điện). Chạy lệnh repair để hoàn tất hoặc quay lại 0.5.0-beta."},
    "history": [
        {"action": "update", "version_from": "0.5.0-beta", "version_to": "1.0.0-rc.1", "result": "interrupted",
         "started_at": "2026-11-20T02:10:00+07:00", "finished_at": None, "duration_sec": None,
         "by": "root (CLI) trên srv-hn-01", "note": "Mất điện sau bước migrate"},
        {"action": "update", "version_from": "0.1.0-alpha", "version_to": "0.5.0-beta", "result": "succeeded",
         "started_at": "2026-11-18T22:00:00+07:00", "finished_at": "2026-11-18T22:03:41+07:00", "duration_sec": 221,
         "by": "root (CLI) trên srv-hn-01", "note": None},
        {"action": "rollback", "version_from": "0.5.0-beta", "version_to": "0.1.0-alpha", "result": "succeeded",
         "started_at": "2026-11-18T21:40:00+07:00", "finished_at": "2026-11-18T21:41:12+07:00", "duration_sec": 72,
         "by": "tự động (health check lỗi)", "note": "Panel không trả lời /healthz sau 60 giây → quay lại bản cũ"},
        {"action": "update", "version_from": "0.1.0-alpha", "version_to": "0.5.0-beta", "result": "rolled_back",
         "started_at": "2026-11-18T21:35:00+07:00", "finished_at": "2026-11-18T21:41:12+07:00", "duration_sec": 372,
         "by": "root (CLI) trên srv-hn-01", "note": None},
    ],
})

# Sẵn sàng production: kiểm tự động từ dữ liệu panel + trạng thái Gate G1–G8 (D-115).
def _rc(key, group, title, status, detail, href=None):
    return {"key": key, "group": group, "title": title, "status": status, "detail": detail, "href": href}


def _gate(gid, title, status, automated, verified_at=None):
    return {"id": gid, "title": title, "status": status, "automated": automated,
            "evidence_doc": "docs/gate/%s.md" % gid, "verified_at": verified_at}


READINESS = {
    "checked_at": T2,
    "checks": [
        _rc("admin_mfa", "access", "MFA bật cho mọi quản trị viên", "pass", "2/2 quản trị viên", "/admin/users"),
        _rc("admin_allowlist", "access", "Admin Panel giới hạn theo IP allowlist", "pass", "2 dải",
            "/admin/security/allowlist"),
        _rc("backup_immutable", "backup", "Có đích backup bất biến (append-only/immutable)", "warn",
            "1/2 đích; đích S3 chưa bật object lock", "/admin/backups"),
        _rc("backup_recent", "backup", "Mọi account có snapshot trong 24 giờ", "pass", "12/12 account", "/admin/backups"),
        _rc("restore_test", "backup", "Có restore test thành công trong 7 ngày", "fail", "Lần gần nhất 12 ngày trước",
            "/admin/backups"),
        _rc("cis_score", "security", "Điểm CIS ≥ 80 trên mọi server", "warn", "srv-hn-01: %d, srv-hn-02: chưa quét" % CIS_REPORT["score"],
            "/admin/security/cis"),
        _rc("security_updates", "updates", "Không còn bản vá bảo mật chờ cài quá 7 ngày", "fail", "srv-hn-01: 4 gói",
            "/admin/servers/%s/software" % SERVERS[0]["uuid"]),
        _rc("update_journal", "updates", "Không có update dở dang", "fail", "Journal dở ở bước migrate",
            "/admin/system/updates"),
        _rc("cert_expiry", "security", "Không chứng chỉ nào hết hạn trong 14 ngày", "pass", "0 chứng chỉ", "/admin/ssl"),
        _rc("alert_channels", "monitoring", "Có kênh thông báo ngoài panel hoạt động", "pass", "3 kênh đang bật",
            "/admin/monitoring/channels"),
        _rc("agents_online", "monitoring", "Mọi server đang kết nối", "fail", "srv-hcm-01 mất kết nối",
            "/admin/servers"),
    ],
    "gate": [
        _gate("G1", "Cách ly account trên 2 server", "pending_vm", "Pest ma trận quyền + Go test đường dẫn: đạt"),
        _gate("G2", "Quota disk/inode/CPU/RAM", "pending_vm", "Go test quota (sandbox): đạt"),
        _gate("G3", "Leo thang đặc quyền (webshell, portal, giả định Laravel RCE)", "pending_vm",
              "Fuzz agent + make no-exec: đạt"),
        _gate("G4", "Khôi phục ngẫu nhiên 10 account + 1 sang server khác + immutable", "pending_vm",
              "e2e stack thật backup/restore: đạt"),
        _gate("G5", "Nâng 3 phiên bản + rollback giữa chừng", "pending_vm", "Go test journal (crash từng bước): đạt"),
        _gate("G6", "DR control plane + cả server", "pending_vm", "Pest DR + e2e wizard khôi phục: đạt"),
        _gate("G7", "Chuyển 5 account giữa server", "pending_vm", "Pest MigrationTest: đạt"),
        _gate("G8", "Gỡ cài đặt giữ site/home/DB", "pending_vm", "test-installer uninstall: đạt"),
    ],
}
READINESS["score"] = round(100 * sum(1 for c in READINESS["checks"] if c["status"] == "pass") / len(READINESS["checks"]))
READINESS["ready"] = all(c["status"] == "pass" for c in READINESS["checks"]) and all(
    g["status"] == "pass" for g in READINESS["gate"])
