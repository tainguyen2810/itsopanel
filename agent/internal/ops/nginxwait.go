package ops

import (
	"os"
	"path/filepath"
	"strings"
	"time"
)

// `systemctl reload nginx.service` trả về ngay khi master nhận SIGHUP; worker mới khởi động sau đó một chút và trong
// lúc ấy worker cũ vẫn nhận kết nối với cấu hình trước. Op trả về mà website vừa tạo chưa phục vụ được: request ngay
// sau đó rơi vào server mặc định (444), hoặc WAF vừa bật/tắt chưa có hiệu lực. Agent đợi tới khi master có worker mới
// (tối đa 3 giây; không thấy master thì bỏ qua). Chỉ trên máy thật (FS gốc "/").
const nginxPIDFile = "/run/nginx.pid"

func isNginxReload(bin string, args []string) bool {
	return bin == "systemctl" && len(args) == 2 && (args[0] == "reload" || args[0] == "reload-or-restart") &&
		args[1] == "nginx.service"
}

// nginxWorkers trả PID các tiến trình con của master nginx (nil nếu không đọc được master).
func nginxWorkers() (string, map[string]bool) {
	b, err := os.ReadFile(nginxPIDFile)
	if err != nil {
		return "", nil
	}
	master := strings.TrimSpace(string(b))
	stats, _ := filepath.Glob("/proc/[0-9]*/stat")
	kids := map[string]bool{}
	for _, s := range stats {
		raw, err := os.ReadFile(s)
		if err != nil {
			continue
		}
		// pid (comm) state ppid …; comm có thể chứa dấu cách nên cắt sau ')' cuối.
		i := strings.LastIndexByte(string(raw), ')')
		if i < 0 {
			continue
		}
		f := strings.Fields(string(raw[i+1:]))
		if len(f) > 1 && f[1] == master {
			kids[filepath.Base(filepath.Dir(s))] = true
		}
	}
	return master, kids
}

// waitNginxReload đợi master có ít nhất một worker không nằm trong tập cũ, rồi thêm 100 ms để worker cũ đóng socket nghe.
func waitNginxReload(master string, old map[string]bool) {
	if master == "" {
		return
	}
	deadline := time.Now().Add(3 * time.Second)
	for time.Now().Before(deadline) {
		m, kids := nginxWorkers()
		if m != master {
			return
		}
		for k := range kids {
			if !old[k] {
				time.Sleep(100 * time.Millisecond)
				return
			}
		}
		time.Sleep(50 * time.Millisecond)
	}
}
