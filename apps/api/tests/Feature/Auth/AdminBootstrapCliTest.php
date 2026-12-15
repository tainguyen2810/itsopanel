<?php

use App\Console\Commands\AdminBootstrapCommand;
use App\Domain\Setup\SetupWizard;
use App\Models\AuditLog;
use App\Models\User;
use Illuminate\Support\Facades\Hash;

// D-116: `itso install` tạo Super Admin bằng itso:admin-bootstrap (mật khẩu qua stdin), không qua wizard web.

function bootstrapStdin(string $content): void
{
    $f = tempnam(sys_get_temp_dir(), 'itso-pw');
    file_put_contents($f, $content);
    AdminBootstrapCommand::$stdin = $f;
}

afterEach(function () {
    AdminBootstrapCommand::$stdin = 'php://stdin';
});

it('tạo Super Admin từ stdin, khóa wizard, ghi audit không có mật khẩu; chạy lại không đổi gì', function () {
    bootstrapStdin("mat-khau-rat-dai-2026\n");
    $this->artisan('itso:admin-bootstrap', ['--email' => 'Ops@Itso.Vn', '--name' => 'Vận hành', '--password-stdin' => true])
        ->expectsOutputToContain('ITSO_ADMIN created ops@itso.vn')
        ->assertSuccessful();

    $u = User::query()->where('email', 'ops@itso.vn')->firstOrFail();
    expect($u->realm)->toBe('admin')->and($u->roleKey())->toBe('SUPER_ADMIN')->and($u->name)->toBe('Vận hành')
        ->and(Hash::check('mat-khau-rat-dai-2026', $u->password_hash))->toBeTrue()
        ->and($u->mfaCredentials()->count())->toBe(0); // MFA bật ở lần đăng nhập đầu (RequireMfa)
    $wizard = app(SetupWizard::class);
    expect($wizard->installed())->toBeTrue()->and($wizard->get('installed_by'))->toBe('itso install');
    $log = AuditLog::query()->where('action', 'setup.admin_bootstrap')->firstOrFail();
    expect(json_encode($log->changes))->not->toContain('mat-khau');

    // Wizard web đã khóa.
    $spa = $this->spa('admin');
    $spa->get('/api/v1/auth/csrf')->assertNoContent();
    expect($spa->get('/api/v1/admin/setup/status')->json('data.installed'))->toBeTrue();

    // Chạy lại (itso install lần 2, DB cũ): giữ tài khoản cũ.
    bootstrapStdin("mat-khau-khac-han-2027\n");
    $this->artisan('itso:admin-bootstrap', ['--email' => 'khac@itso.vn', '--password-stdin' => true])
        ->expectsOutputToContain('ITSO_ADMIN exists ops@itso.vn')
        ->assertSuccessful();
    expect(User::query()->where('realm', 'admin')->count())->toBe(1)
        ->and(Hash::check('mat-khau-rat-dai-2026', $u->refresh()->password_hash))->toBeTrue();
});

it('SA chưa bật MFA chỉ được đăng ký TOTP sau khi đăng nhập', function () {
    bootstrapStdin("mat-khau-rat-dai-2026\n");
    $this->artisan('itso:admin-bootstrap', ['--email' => 'admin@itso.local', '--password-stdin' => true])->assertSuccessful();
    $spa = $this->spa('admin');
    $spa->get('/api/v1/auth/csrf')->assertNoContent();
    $spa->post('/api/v1/auth/login', ['email' => 'admin@itso.local', 'password' => 'mat-khau-rat-dai-2026'])->assertOk();
    expect($spa->get('/api/v1/admin/users')->json('code'))->toBe('mfa_required');
    expect($spa->post('/api/v1/auth/mfa/totp:enroll')->status())->toBeLessThan(300);
});

it('từ chối mật khẩu ngắn, email sai, thiếu --password-stdin', function () {
    bootstrapStdin("ngan\n");
    $this->artisan('itso:admin-bootstrap', ['--email' => 'a@itso.vn', '--password-stdin' => true])->assertFailed();
    bootstrapStdin("mat-khau-rat-dai-2026\n");
    $this->artisan('itso:admin-bootstrap', ['--email' => 'khong-hop-le', '--password-stdin' => true])->assertFailed();
    $this->artisan('itso:admin-bootstrap', ['--email' => 'a@itso.vn'])->assertFailed();
    expect(User::query()->where('realm', 'admin')->count())->toBe(0);
});

it('menu itso: đổi mật khẩu (stdin, không bắt đổi lại), đổi email, gỡ khóa đăng nhập', function () {
    $u = User::factory()->superAdmin()->create(['email' => 'qt@example.vn']);
    User::factory()->admin()->create(['email' => 'khac@example.vn']);

    bootstrapStdin("mat-khau-moi-dai-2027\n");
    $this->artisan('itso:admin-reset-password', ['--email' => 'qt@example.vn', '--password-stdin' => true])
        ->expectsOutputToContain('Đã đổi mật khẩu cho qt@example.vn')->assertSuccessful();
    expect(Hash::check('mat-khau-moi-dai-2027', $u->refresh()->password_hash))->toBeTrue()
        ->and($u->must_change_password)->toBeFalse();
    bootstrapStdin("ngan\n");
    $this->artisan('itso:admin-reset-password', ['--email' => 'qt@example.vn', '--password-stdin' => true])->assertFailed();
    expect(Hash::check('mat-khau-moi-dai-2027', $u->refresh()->password_hash))->toBeTrue();

    $this->artisan('itso:admin-set-email', ['--email' => 'qt@example.vn', '--new-email' => 'Boss@Example.vn'])
        ->expectsOutputToContain('qt@example.vn → boss@example.vn')->assertSuccessful();
    expect($u->refresh()->email)->toBe('boss@example.vn')
        ->and(AuditLog::query()->where('action', 'user.email_changed_cli')->exists())->toBeTrue();
    $this->artisan('itso:admin-set-email', ['--email' => 'boss@example.vn', '--new-email' => 'khac@example.vn'])->assertFailed();
    $this->artisan('itso:admin-set-email', ['--email' => 'boss@example.vn', '--new-email' => 'khong-hop-le'])->assertFailed();

    $spa = $this->spa('admin');
    $spa->get('/api/v1/auth/csrf')->assertNoContent();
    for ($i = 0; $i < 6; $i++) {
        $spa->post('/api/v1/auth/login', ['email' => 'boss@example.vn', 'password' => 'sai-mat-khau-'.$i]);
    }
    expect($spa->post('/api/v1/auth/login', ['email' => 'boss@example.vn', 'password' => 'mat-khau-moi-dai-2027'])->status())->toBe(429);
    $this->artisan('itso:login-unlock')->expectsOutputToContain('Đã gỡ khóa đăng nhập')->assertSuccessful();
    $spa->post('/api/v1/auth/login', ['email' => 'boss@example.vn', 'password' => 'mat-khau-moi-dai-2027'])->assertOk();
});
