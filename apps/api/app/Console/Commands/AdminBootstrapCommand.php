<?php

declare(strict_types=1);

namespace App\Console\Commands;

use App\Domain\Audit\AuditLogger;
use App\Domain\Security\SecurityBaseline;
use App\Domain\Setup\SetupWizard;
use App\Domain\Users\UserService;
use App\Models\User;
use Illuminate\Console\Command;
use Illuminate\Support\Carbon;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\Validator;
use Throwable;

/**
 * D-116: `itso install` tạo Super Admin đầu tiên (cài một lệnh như aaPanel, không qua wizard web). Mật khẩu đọc từ
 * stdin (`--password-stdin`) để không lộ trong argv. Panel đã có SUPER_ADMIN → không đổi gì, in "exists".
 * MFA là khuyến nghị (người dùng chọn 2026-12-15); bắt buộc khi bật security.admin_mfa_required trong Cài đặt.
 * Đánh dấu wizard đã xong (setup.installed_at) và xếp job nền bảo mật (fail2ban + FIM; tường lửa để trong panel).
 *
 * Kết quả cho itso (dòng cuối stdout): "ITSO_ADMIN created <email>" hoặc "ITSO_ADMIN exists <email>".
 */
final class AdminBootstrapCommand extends Command
{
    protected $signature = 'itso:admin-bootstrap {--email= : Email đăng nhập} {--name=Super Admin : Tên hiển thị}
        {--password-stdin : Đọc mật khẩu (một dòng) từ stdin}';

    protected $description = 'Tạo Super Admin đầu tiên khi cài panel (itso install)';

    /** Test thay nguồn stdin. */
    public static string $stdin = 'php://stdin';

    public function handle(UserService $users, AuditLogger $audit, SetupWizard $wizard): int
    {
        $existing = User::query()->where('realm', 'admin')
            ->whereHas('roles', fn ($q) => $q->where('key', 'SUPER_ADMIN'))->orderBy('id')->first();
        if ($existing !== null) {
            $this->line("ITSO_ADMIN exists {$existing->email}");

            return self::SUCCESS;
        }
        if ($this->option('password-stdin') !== true) {
            $this->error('Cần --password-stdin (mật khẩu không nhận qua tham số dòng lệnh).');

            return self::FAILURE;
        }
        $in = ['email' => mb_strtolower(trim((string) $this->option('email'))), 'name' => trim((string) $this->option('name')),
            'password' => $this->readPassword()];
        $v = Validator::make($in, [
            'email' => ['required', 'string', 'email', 'max:190'],
            'name' => ['required', 'string', 'min:2', 'max:120'],
            'password' => ['required', 'string', 'min:12', 'max:200'],
        ]);
        if ($v->fails()) {
            foreach ($v->errors()->all() as $e) {
                $this->error($e);
            }

            return self::FAILURE;
        }
        $user = DB::transaction(function () use ($in, $users, $audit, $wizard): User {
            $u = User::query()->create(['realm' => 'admin', 'name' => $in['name'], 'email' => $in['email'],
                'password_hash' => Hash::make($in['password']), 'locale' => $wizard->locale(),
                'timezone' => $wizard->timezone(), 'status' => 'active']);
            $users->setRole($u, 'SUPER_ADMIN');
            $wizard->put('installed_at', Carbon::now()->toIso8601String(), $u->id);
            $wizard->put('installed_by', 'itso install', $u->id);
            $audit->record('setup.admin_bootstrap', $u, ['email' => $u->email, 'via' => 'itso install'], 'success', null, null, $u);

            return $u;
        });
        $this->baseline($user);
        $this->line("ITSO_ADMIN created {$user->email}");

        return self::SUCCESS;
    }

    private function readPassword(): string
    {
        return self::stdinLine();
    }

    /** Một dòng từ stdin (mật khẩu do itso truyền vào, không qua argv). */
    public static function stdinLine(): string
    {
        $h = @fopen(self::$stdin, 'r');
        if ($h === false) {
            return '';
        }
        $line = fgets($h);
        fclose($h);

        return is_string($line) ? rtrim($line, "\r\n") : '';
    }

    /** Nền bảo mật như khi xong wizard (Phase 7), trừ tường lửa. Lỗi không chặn cài: job/agent tự thử lại. */
    private function baseline(User $user): void
    {
        $server = SetupWizard::localServer();
        if ($server === null) {
            return;
        }
        try {
            app(SecurityBaseline::class)->apply($server, $user, '127.0.0.1', [], firewall: false);
        } catch (Throwable $e) {
            $this->warn('Chưa xếp được job nền bảo mật (bật lại ở Bảo mật trong panel): '.$e->getMessage());
        }
    }
}
