package ops

import (
	"bytes"
	"context"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/pem"
	"math/big"
	"os"
	"path/filepath"
	"time"

	"itso.local/agent/internal/platform"
)

// Pure-FTPd (FTPS phụ, D-73, ADR 0020): gói Ubuntu mặc định xác thực qua PAM/Unix và không bật TLS, nên virtual user
// tạo bằng pure-pw không đăng nhập được và FTP thuần vẫn mở. ensurePureFTPd đặt cấu hình cố định: chỉ PureDB, bắt
// buộc TLS (TLS=2), chroot mọi user, không anonymous, chỉ uid account (≥ 20000), rồi restart nếu có thay đổi.
const (
	pureConfDir = "/etc/pure-ftpd/conf"
	pureAuthDir = "/etc/pure-ftpd/auth"
	pureDBPath  = "/etc/pure-ftpd/pureftpd.pdb"
	purePasswd  = "/etc/pure-ftpd/pureftpd.passwd"
	// PureFTPdCert là file PEM (khóa + chứng chỉ) mà gói Debian/Ubuntu đọc khi TLS bật.
	PureFTPdCert = "/etc/ssl/private/pure-ftpd.pem"
)

var pureConf = []struct{ name, value string }{
	{"TLS", "2"}, {"PureDB", pureDBPath}, {"PAMAuthentication", "no"}, {"UnixAuthentication", "no"},
	{"ChrootEveryone", "yes"}, {"NoAnonymous", "yes"}, {"MinUID", "20000"}, {"DontResolve", "yes"},
}

// pureAuthLinks: thứ tự backend xác thực (thư mục auth/ của wrapper Debian). Chỉ giữ PureDB.
var pureAuthDrop = []string{"65unix", "70pam"}

func (d *Deps) ensurePureFTPd(ctx context.Context) error {
	if !d.FS.Exists(pureConfDir) {
		return nil // chưa cài pure-ftpd: ftp.user.ensure sẽ báo dependency_unavailable ở pure-pw
	}
	changed := false
	for _, c := range pureConf {
		ch, err := d.FS.WriteAtomic(pureConfDir+"/"+c.name, []byte(c.value+"\n"), 0o644, platform.Owner{})
		if err != nil {
			return opErr(err)
		}
		changed = changed || ch
	}
	authDir, err := d.FS.Path(pureAuthDir)
	if err != nil {
		return opErr(err)
	}
	if err := os.MkdirAll(authDir, 0o755); err != nil {
		return opErr(err)
	}
	for _, n := range pureAuthDrop {
		if err := os.Remove(filepath.Join(authDir, n)); err == nil {
			changed = true
		}
	}
	link := filepath.Join(authDir, "50pure")
	if cur, _ := os.Readlink(link); cur != "../conf/PureDB" {
		_ = os.Remove(link)
		if err := os.Symlink("../conf/PureDB", link); err != nil {
			return opErr(err)
		}
		changed = true
	}
	// Wrapper Debian từ chối khởi động khi conf/PureDB trỏ tới file .pdb chưa có (trước user FTP đầu tiên).
	if !d.FS.Exists(pureDBPath) {
		if !d.FS.Exists(purePasswd) {
			if _, err := d.FS.WriteAtomic(purePasswd, nil, 0o600, platform.Owner{}); err != nil {
				return opErr(err)
			}
		}
		if _, err := d.must(ctx, "dependency_unavailable", "pure-pw", "mkdb"); err != nil {
			return err
		}
		changed = true
	}
	if !d.FS.Exists(PureFTPdCert) {
		pemData, err := selfSignedPEM()
		if err != nil {
			return opErr(err)
		}
		if err := d.FS.MkdirAll("/etc/ssl/private"); err != nil {
			return opErr(err)
		}
		if _, err := d.FS.WriteAtomic(PureFTPdCert, pemData, 0o600, platform.Owner{}); err != nil {
			return opErr(err)
		}
		changed = true
	}
	if changed {
		if _, err := d.must(ctx, "dependency_unavailable", "systemctl", "restart", "pure-ftpd.service"); err != nil {
			return err
		}
	}
	return nil
}

// selfSignedPEM sinh khóa ECDSA P-256 + chứng chỉ tự ký 10 năm cho FTPS (client FTP thường chấp nhận/ghim tay).
func selfSignedPEM() ([]byte, error) {
	key, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		return nil, err
	}
	host, _ := os.Hostname()
	if host == "" {
		host = "localhost"
	}
	serial, err := rand.Int(rand.Reader, new(big.Int).Lsh(big.NewInt(1), 120))
	if err != nil {
		return nil, err
	}
	now := time.Now()
	tpl := &x509.Certificate{
		SerialNumber: serial, Subject: pkix.Name{CommonName: host, Organization: []string{"ITSO Panel FTPS"}},
		NotBefore: now.Add(-time.Hour), NotAfter: now.AddDate(10, 0, 0), DNSNames: []string{host},
		KeyUsage: x509.KeyUsageDigitalSignature, ExtKeyUsage: []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth},
	}
	der, err := x509.CreateCertificate(rand.Reader, tpl, tpl, &key.PublicKey, key)
	if err != nil {
		return nil, err
	}
	kb, err := x509.MarshalECPrivateKey(key)
	if err != nil {
		return nil, err
	}
	var b bytes.Buffer
	_ = pem.Encode(&b, &pem.Block{Type: "EC PRIVATE KEY", Bytes: kb})
	_ = pem.Encode(&b, &pem.Block{Type: "CERTIFICATE", Bytes: der})
	return b.Bytes(), nil
}
