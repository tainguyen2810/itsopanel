package install

import (
	"context"
	"fmt"
	"strings"

	"itso.local/agent/internal/platform"
)

// ProcGroup thấy mọi tiến trình dù /proc có hidepid (07 §82: agent và giám sát).
const ProcGroup = "itso-proc"

// procMembers: user hệ thống cần thấy tiến trình của user khác. polkitd kiểm tiến trình gọi tới (pkexec, logind);
// thiếu nó polkit từ chối mọi yêu cầu khi hidepid bật.
var procMembers = []string{"itso", "polkitd"}

// ensureHidePID gắn /proc với hidepid=invisible,gid=itso-proc: account hosting chỉ thấy tiến trình của chính mình
// (E7, Gate G1). Ghi /etc/fstab để giữ sau reboot và remount ngay. Idempotent.
func (e *Env) ensureHidePID(ctx context.Context) error {
	gid, ok := e.gid(ProcGroup)
	if !ok {
		return fmt.Errorf("thiếu group %s", ProcGroup)
	}
	for _, u := range procMembers {
		if _, ok := e.uid(u); ok && !e.inGroup(u, ProcGroup) {
			if _, err := e.cmd(ctx, "gpasswd", "-a", u, ProcGroup); err != nil {
				return err
			}
		}
	}
	opts := fmt.Sprintf("hidepid=invisible,gid=%d", gid)
	if _, err := e.FS.WriteAtomic("/etc/fstab", []byte(fstabWithProc(e.readFile("/etc/fstab"), opts)), 0o644, platform.Owner{}); err != nil {
		return err
	}
	_, err := e.cmd(ctx, "mount", "-o", "remount,"+opts, "/proc")
	return err
}

// fstabWithProc thay (hoặc thêm) dòng /proc trong fstab, giữ nguyên các dòng khác.
func fstabWithProc(fstab, opts string) string {
	line := "proc /proc proc defaults," + opts + " 0 0"
	var out []string
	found := false
	for _, l := range strings.Split(strings.TrimRight(fstab, "\n"), "\n") {
		f := strings.Fields(l)
		if len(f) >= 3 && !strings.HasPrefix(f[0], "#") && f[1] == "/proc" {
			if !found {
				out = append(out, line)
			}
			found = true
			continue
		}
		out = append(out, l)
	}
	if !found {
		out = append(out, "# ITSO Panel: account hosting không thấy tiến trình của nhau", line)
	}
	return strings.TrimLeft(strings.Join(out, "\n"), "\n") + "\n"
}
