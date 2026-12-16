<?php

declare(strict_types=1);

namespace App\Console\Commands;

use App\Domain\Audit\AuditLogger;
use App\Models\LoginAttempt;
use Illuminate\Console\Command;

/**
 * Gỡ khóa đăng nhập do nhập sai nhiều lần (menu `itso` mục 10, như "clear login limit" của aaPanel; D-116).
 * LoginThrottle đếm lần sai liên tiếp trong bảng login_attempts: xóa các lần sai là hết khóa. Ghi audit.
 */
final class LoginUnlockCommand extends Command
{
    protected $signature = 'itso:login-unlock';

    protected $description = 'Gỡ khóa đăng nhập (xóa các lần đăng nhập sai)';

    public function handle(AuditLogger $audit): int
    {
        $n = LoginAttempt::query()->where('success', false)->delete();
        $audit->record('auth.login_unlock_cli', null, ['failed_attempts_cleared' => $n, 'via' => 'itso 10'], 'success');
        $this->info($n > 0 ? "Đã gỡ khóa đăng nhập (xóa {$n} lần đăng nhập sai)." : 'Không có lần đăng nhập sai nào, không bị khóa.');

        return self::SUCCESS;
    }
}
