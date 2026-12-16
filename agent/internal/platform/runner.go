// Package platform là lớp nền tảng của agent (D-63, ADR 0013): mọi lệnh hệ thống đi qua Runner
// (argv cố định, binary tuyệt đối từ bảng cố định, không shell) và mọi file hệ thống đi qua FS
// (gốc cấu hình được, ghi atomic). Chỉ package này được import os/exec trong agent.
package platform

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"strings"
	"syscall"
)

// Bins là bảng tên logic → đường dẫn tuyệt đối trên Ubuntu 24.04. Không có shell, env, sudo, su.
var Bins = map[string]string{
	"useradd":     "/usr/sbin/useradd",
	"usermod":     "/usr/sbin/usermod",
	"userdel":     "/usr/sbin/userdel",
	"groupadd":    "/usr/sbin/groupadd",
	"groupdel":    "/usr/sbin/groupdel",
	"gpasswd":     "/usr/bin/gpasswd",
	"setfacl":     "/usr/bin/setfacl",
	"getfacl":     "/usr/bin/getfacl",
	"setquota":    "/usr/sbin/setquota",
	"repquota":    "/usr/sbin/repquota",
	"quotaon":     "/usr/sbin/quotaon",
	"quotacheck":  "/usr/sbin/quotacheck",
	"systemctl":   "/usr/bin/systemctl",
	"hostnamectl": "/usr/bin/hostnamectl",
	"apt-get":     "/usr/bin/apt-get",
	"dpkg-query":  "/usr/bin/dpkg-query",
	"shutdown":    "/usr/sbin/shutdown",
	"findmnt":     "/usr/bin/findmnt",
	// Installer / CLI itso (Prompt 4.4).
	"ss":               "/usr/bin/ss",
	"journalctl":       "/usr/bin/journalctl",
	"pg_createcluster": "/usr/bin/pg_createcluster",
	"pg_dropcluster":   "/usr/bin/pg_dropcluster",
	"pg_dump":          "/usr/bin/pg_dump",
	"psql":             "/usr/bin/psql",
	"pg_restore":       "/usr/bin/pg_restore",
	"frankenphp":       "/opt/itso/current/bin/frankenphp",
	"mount":            "/usr/bin/mount", // chỉ installer: remount /proc hidepid (install/proc.go)
	// Website (Phase 5, D-67…D-69). Chỉ PHP 8.3 (kho Ubuntu 24.04).
	"nginx":      "/usr/sbin/nginx",
	"php-fpm8.3": "/usr/sbin/php-fpm8.3",
	"lego":       "/usr/bin/lego",
	// Phase 6 (D-71…D-74). itso-fs-helper: chính binary agent, chạy lại dưới uid account (ADR 0019).
	"itso-fs-helper": "/proc/self/exe",
	"mariadb":        "/usr/bin/mariadb",
	"mariadb-dump":   "/usr/bin/mariadb-dump",
	"chpasswd":       "/usr/sbin/chpasswd",
	"pure-pw":        "/usr/bin/pure-pw",
	"sshd":           "/usr/sbin/sshd",
	"systemd-run":    "/usr/bin/systemd-run",
	// Phase 7 (D-76, D-77): tường lửa và fail2ban.
	"nft":             "/usr/sbin/nft",
	"fail2ban-client": "/usr/bin/fail2ban-client",
	// Chỉ chạy bằng root với --version; quét thật chạy qua systemd-run dưới uid account (ADR 0026).
	"clamdscan": "/usr/bin/clamdscan",
	"yara":      "/usr/bin/yara",
	// Phase 8 (D-82…D-87): restic từ kho Ubuntu; ở máy thật luôn chạy qua systemd-run trong itso-maint.slice.
	"restic": "/usr/bin/restic",
	// Phase 10 (D-94, D-100): PHP từ PPA, apt-cache đọc bản ứng viên, docker compose (argv, không shell).
	"php-fpm8.1": "/usr/sbin/php-fpm8.1",
	"php-fpm8.2": "/usr/sbin/php-fpm8.2",
	"php-fpm8.4": "/usr/sbin/php-fpm8.4",
	"apt-cache":  "/usr/bin/apt-cache",
	// docker: CHỈ để chạy `docker --config … compose -p itso_<uuid> …` (argv cố định, ops/compose.go); mọi thao tác
	// khác đi qua Engine API. iptables-restore: nạp chuỗi DOCKER-USER (stdin).
	"docker":           "/usr/bin/docker",
	"iptables-restore": "/usr/sbin/iptables-restore",
}

// allowedEnv là biến môi trường được phép đặt thêm cho một lệnh (ngoài env tối giản cố định).
var allowedEnv = map[string]bool{"LEGO_CA_CERTIFICATES": true}

// forbidden là tên không bao giờ được thêm vào Bins (kiểm trong test).
var forbidden = []string{"sh", "bash", "dash", "zsh", "env", "sudo", "su", "busybox", "python3", "perl"}

// Cmd là một lệnh có argv cố định.
type Cmd struct {
	Bin   string   // tên logic trong Bins
	Args  []string // argv (không gồm argv[0])
	Stdin []byte
	// As (tùy chọn): chạy dưới uid/gid này (setresuid trong tiến trình con), không qua su/sudo.
	As *Cred
	// Env (tùy chọn): "KEY=VALUE" với KEY trong allowedEnv.
	Env []string
}

// Cred là uid/gid để hạ quyền tiến trình con.
type Cred struct {
	UID, GID uint32
	// Groups: group phụ (rỗng → giữ hành vi cũ, không đặt group phụ). Lệnh của installer chạy dưới user hệ thống
	// cần group phụ của user đó (itso → itso-redis, itso-agent-clients), VM test G6 16/12/2026.
	Groups []uint32
}

func (c Cmd) String() string {
	s := strings.Join(append([]string{c.Bin}, c.Args...), " ")
	if c.As != nil {
		s = fmt.Sprintf("[uid=%d] %s", c.As.UID, s)
	}
	return s
}

// Result là kết quả chạy lệnh.
type Result struct {
	ExitCode int
	Stdout   []byte
	Stderr   []byte
}

// ErrBinNotAllowed khi tên lệnh không có trong bảng.
var ErrBinNotAllowed = errors.New("platform: lệnh không có trong bảng cho phép")

// Runner chạy lệnh hệ thống.
type Runner interface {
	Run(ctx context.Context, c Cmd) (Result, error)
}

// Check kiểm Cmd trước khi chạy: bin trong bảng, argv không có NUL/xuống dòng.
func Check(c Cmd) (string, error) {
	path, ok := Bins[c.Bin]
	if !ok {
		return "", fmt.Errorf("%w: %q", ErrBinNotAllowed, c.Bin)
	}
	for _, a := range c.Args {
		if strings.ContainsAny(a, "\x00\n\r") {
			return "", fmt.Errorf("platform: argv chứa ký tự cấm: %q", a)
		}
	}
	for _, e := range c.Env {
		k, v, okKV := strings.Cut(e, "=")
		if !okKV || !allowedEnv[k] || strings.ContainsAny(v, "\x00\n\r") {
			return "", fmt.Errorf("platform: biến môi trường không được phép: %q", k)
		}
	}
	return path, nil
}

const maxOutput = 1 << 20

type capped struct{ bytes.Buffer }

func (c *capped) Write(p []byte) (int, error) {
	if room := maxOutput - c.Len(); room > 0 {
		if len(p) > room {
			_, _ = c.Buffer.Write(p[:room])
		} else {
			_, _ = c.Buffer.Write(p)
		}
	}
	return len(p), nil
}

// outsideSandbox: lệnh chạy script của gói (postinst) nên không được thừa hưởng sandbox của itso-agent.service
// (RestrictSUIDSGID chặn chmod u+s và openat2, ProtectKernelTunables chặn sysctl…): mariadb-server, pure-ftpd… cài lỗi.
// Chạy qua systemd-run thành unit tạm thời ngoài sandbox, vẫn đợi xong và lấy stdout/stderr, exit code như cũ.
var outsideSandbox = map[string]bool{"apt-get": true}

// AptLockTimeout: apt-get đợi khóa dpkg tối đa 10 phút (apt ≥ 1.9).
const AptLockTimeout = "DPkg::Lock::Timeout=600"

func outsideArgs(path string, args []string) []string {
	a := []string{"--quiet", "--wait", "--pipe", "--collect", "--service-type=exec", "--slice=itso-maint.slice",
		"--setenv=DEBIAN_FRONTEND=noninteractive", "--setenv=LANG=C.UTF-8", "--setenv=LC_ALL=C.UTF-8", "--", path}
	return append(a, args...)
}

// ExecRunner chạy lệnh thật (máy Ubuntu 24.04).
type ExecRunner struct{}

// Run chạy argv trực tiếp (không shell), env tối giản, output tối đa 1 MiB mỗi luồng.
func (ExecRunner) Run(ctx context.Context, c Cmd) (Result, error) {
	path, err := Check(c)
	if err != nil {
		return Result{ExitCode: -1}, err
	}
	args := c.Args
	if c.Bin == "apt-get" {
		// Hai job cùng server (vd. cài nginx và PHP song song) gọi apt-get cùng lúc: chờ khóa dpkg thay vì lỗi
		// "Could not get lock /var/lib/dpkg/lock-frontend" (VM test 16/12/2026).
		args = append([]string{"-o", AptLockTimeout}, args...)
	}
	cmd := exec.CommandContext(ctx, path, args...)
	if outsideSandbox[c.Bin] && c.As == nil && os.Geteuid() == 0 {
		cmd = exec.CommandContext(ctx, Bins["systemd-run"], outsideArgs(path, args)...)
	}
	cmd.Env = []string{"PATH=/usr/sbin:/usr/bin:/sbin:/bin", "LANG=C.UTF-8", "LC_ALL=C.UTF-8", "DEBIAN_FRONTEND=noninteractive"}
	cmd.Env = append(cmd.Env, c.Env...)
	cmd.Dir = "/"
	if c.As != nil {
		cr := &syscall.Credential{Uid: c.As.UID, Gid: c.As.GID, NoSetGroups: true}
		if len(c.As.Groups) > 0 {
			cr.NoSetGroups, cr.Groups = false, c.As.Groups
		}
		cmd.SysProcAttr = &syscall.SysProcAttr{Credential: cr}
	}
	var out, errb capped
	cmd.Stdout, cmd.Stderr = &out, &errb
	if c.Stdin != nil {
		cmd.Stdin = bytes.NewReader(c.Stdin)
	}
	err = cmd.Run()
	res := Result{Stdout: out.Bytes(), Stderr: errb.Bytes()}
	var ee *exec.ExitError
	switch {
	case err == nil:
		return res, nil
	case errors.As(err, &ee):
		res.ExitCode = ee.ExitCode()
		return res, nil // exit code ≠ 0 không phải lỗi Go; handler quyết định
	default:
		res.ExitCode = -1
		return res, err
	}
}

// Proc là một tiến trình chạy theo luồng (dump/import DB, helper File Manager): stdin/stdout là luồng thay vì
// buffer, có thể nhận fd bổ sung (fd 3…) do agent mở sẵn. Kiểm như Cmd (bin trong bảng, argv không NUL/xuống dòng).
type Proc struct {
	Bin        string
	Args       []string
	As         *Cred
	Stdin      io.Reader
	Stdout     io.Writer
	Stderr     io.Writer
	ExtraFiles []*os.File
	// Dir: thư mục làm việc (mặc định "/").
	Dir string
	// Env (tùy chọn): "KEY=VALUE" với KEY trong allowedEnv (không bao giờ qua argv).
	Env []string
}

func (p Proc) cmd() Cmd { return Cmd{Bin: p.Bin, Args: p.Args, As: p.As, Env: p.Env} }

// Streamer chạy Proc và trả mã thoát (exit ≠ 0 không phải lỗi Go).
type Streamer interface {
	Stream(ctx context.Context, p Proc) (int, error)
}

// Stream chạy tiến trình thật với luồng vào/ra. As: setresuid/setresgid về uid/gid, không group phụ (Groups rỗng).
func (ExecRunner) Stream(ctx context.Context, p Proc) (int, error) {
	path, err := Check(p.cmd())
	if err != nil {
		return -1, err
	}
	cmd := exec.CommandContext(ctx, path, p.Args...)
	cmd.Env = []string{"PATH=/usr/sbin:/usr/bin:/sbin:/bin", "LANG=C.UTF-8", "LC_ALL=C.UTF-8"}
	cmd.Env = append(cmd.Env, p.Env...)
	cmd.Dir = "/"
	if p.Dir != "" {
		cmd.Dir = p.Dir
	}
	attr := &syscall.SysProcAttr{Setsid: true}
	if p.As != nil {
		attr.Credential = &syscall.Credential{Uid: p.As.UID, Gid: p.As.GID, Groups: []uint32{}}
	}
	cmd.SysProcAttr = attr
	cmd.Stdin, cmd.Stdout, cmd.ExtraFiles = p.Stdin, p.Stdout, p.ExtraFiles
	var errb capped
	cmd.Stderr = &errb
	if p.Stderr != nil {
		cmd.Stderr = io.MultiWriter(p.Stderr, &errb)
	}
	err = cmd.Run()
	var ee *exec.ExitError
	switch {
	case err == nil:
		return 0, nil
	case errors.As(err, &ee):
		return ee.ExitCode(), nil
	default:
		return -1, err
	}
}
