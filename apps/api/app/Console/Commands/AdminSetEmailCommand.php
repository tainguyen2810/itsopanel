<?php

declare(strict_types=1);

namespace App\Console\Commands;

use App\Domain\Audit\AuditLogger;
use App\Domain\Users\UserService;
use App\Models\User;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;

/**
 * Đổi email đăng nhập của tài khoản admin từ máy chủ (menu `itso` mục 6, như "đổi username" của aaPanel; D-116).
 * Thu hồi mọi phiên, ghi audit. Chỉ realm admin.
 */
final class AdminSetEmailCommand extends Command
{
    protected $signature = 'itso:admin-set-email {--email= : Email hiện tại} {--new-email= : Email mới}';

    protected $description = 'Đổi email đăng nhập của tài khoản admin';

    public function handle(UserService $users, AuditLogger $audit): int
    {
        $user = AdminResetPasswordCommand::findAdmin($this);
        if ($user === null) {
            return self::FAILURE;
        }
        $new = mb_strtolower(trim((string) $this->option('new-email')));
        if ($new === '' || mb_strlen($new) > 190 || filter_var($new, FILTER_VALIDATE_EMAIL) === false) {
            $this->error('Cần --new-email hợp lệ.');

            return self::FAILURE;
        }
        if ($new === $user->email) {
            $this->info("Tài khoản đã là {$new}.");

            return self::SUCCESS;
        }
        if (User::query()->where('realm', 'admin')->whereRaw('lower(email) = ?', [$new])->exists()) {
            $this->error("Email {$new} đã được tài khoản admin khác dùng.");

            return self::FAILURE;
        }
        $old = $user->email;
        DB::transaction(function () use ($user, $new, $old, $users, $audit): void {
            $user->forceFill(['email' => $new])->save();
            $users->revokeSessions($user);
            $audit->record('user.email_changed_cli', $user, ['from' => $old, 'to' => $new, 'via' => 'itso 6'], 'success', null, null, null);
        });
        $this->info("Đã đổi tài khoản đăng nhập {$old} → {$new} (mọi phiên cũ đã bị thu hồi).");

        return self::SUCCESS;
    }
}
