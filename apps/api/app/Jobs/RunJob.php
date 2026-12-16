<?php

declare(strict_types=1);

namespace App\Jobs;

use App\Domain\Jobs\JobRunner;
use App\Models\Job;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Queue\Queueable;

/** Worker queue (Redis) chạy một job nghiệp vụ theo id (D-60). Retry do JobRunner quản lý, không dùng retry của queue. */
final class RunJob implements ShouldQueue
{
    use Queueable;

    public int $tries = 1;

    /**
     * Thời gian tối đa worker chờ job này: theo timeout_sec của job (+5 phút cho bước cuối). Mặc định của queue:work là
     * 60 giây: op agent dài (backup.run 2 GB của lượt chuyển account) bị worker giết giữa chừng, job kẹt "running"
     * mãi (VM test 16/12/2026). retry_after của queue (config/queue.php) phải lớn hơn giá trị này.
     */
    public int $timeout;

    public function __construct(public readonly int $jobId)
    {
        $sec = (int) (Job::query()->whereKey($jobId)->value('timeout_sec') ?? 3600);
        $this->timeout = max(120, $sec + 300);
    }

    public function handle(JobRunner $runner): void
    {
        $runner->run($this->jobId);
    }
}
