import { useState } from 'react';
import { useQueries, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  ArrowRight,
  Boxes,
  Database,
  Globe,
  RefreshCw,
  Server,
  ShieldAlert,
  type LucideIcon,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useFmt } from '@/shared/format/useFmt';
import { cn } from '@/shared/lib/utils';
import { ErrorState } from '@/shared/page/states';
import { useSession } from '@/shared/session/SessionContext';
import { AppLink } from '@/ui/AppLink';
import { SeverityBadge, StatusBadge } from '@/ui/Badge';
import { Button } from '@/ui/Button';
import { Card, CardContent, CardHeader } from '@/ui/Card';
import { AreaChart, DonutChart } from '@/ui/Charts';
import { Skeleton } from '@/ui/Feedback';
import { Gauge } from '@/ui/Gauge';
import { ProgressBar } from '@/ui/ProgressBar';
import { Select } from '@/ui/Select';
import { get, list, type Row } from '../api';
import { auditLabel } from '../labels';
import { SystemStatusCard } from './SystemStatusCard';

type Range = '1h' | '24h' | '7d';

function ViewAll({ href }: { href: string }) {
  const { t } = useTranslation('common');
  return (
    <AppLink
      href={href}
      className="inline-flex shrink-0 items-center gap-1 text-sm text-primary-text hover:underline"
    >
      {t('actions.viewAll')}
      <ArrowRight aria-hidden className="size-3.5" />
    </AppLink>
  );
}

/** Thẻ trạng thái kiểu aaPanel: chữ ở góc dưới trái, vòng phần trăm ở góc phải. */
function ResourceCard({
  title,
  label,
  value,
  detail,
  thresholds,
}: {
  title: string;
  label: string;
  value: number;
  detail: string;
  thresholds: { warn: number; danger: number };
}) {
  return (
    <Card className="flex items-end justify-between gap-3 px-4 py-3">
      <div className="min-w-0 pb-1">
        <p className="text-sm text-muted">{title}</p>
        <p className="truncate font-medium tabular-nums">{detail}</p>
      </div>
      <Gauge
        label={label}
        value={value}
        detail={detail}
        size={84}
        hideText
        tone="success"
        thresholds={thresholds}
      />
    </Card>
  );
}

function OverviewTile({
  href,
  icon: Icon,
  title,
  main,
  side,
  foot,
  tone = 'success',
}: {
  href: string;
  icon: LucideIcon;
  title: string;
  main: string;
  side?: string;
  foot?: string;
  tone?: 'success' | 'warning';
}) {
  return (
    <AppLink
      href={href}
      className="flex flex-col gap-1 rounded-md border border-transparent bg-surface-2 px-3 py-2.5 hover:border-border-strong focus-visible:outline-2 focus-visible:outline-ring"
    >
      <span className="flex items-center justify-between gap-2 font-medium">
        {title}
        <Icon aria-hidden className="size-4 text-primary-text" />
      </span>
      <span className="flex justify-between gap-2 text-sm">
        <span className={tone === 'warning' ? 'text-warning-text' : 'text-success-text'}>
          {main}
        </span>
        {side && <span className="text-muted">{side}</span>}
      </span>
      {foot && <span className="text-xs text-muted">{foot}</span>}
    </AppLink>
  );
}

type ServerRow = Row<'/api/v1/admin/servers'>;

/** Phần mềm đã cài trên máy chủ đang xem (ô vuông như mục Software của aaPanel). */
function SoftwareCard({ server }: { server: ServerRow | undefined }) {
  const { t } = useTranslation('admin');
  const id = server?.uuid ?? '';
  const sw = useQuery({
    queryKey: ['admin', 'server', id, 'software'],
    queryFn: () => list('/api/v1/admin/servers/{id}/software', undefined, { path: { id } }),
    enabled: id !== '',
  });
  const installed = (sw.data ?? []).filter((x) => x.state !== 'available');
  return (
    <Card>
      <CardHeader
        title={t('dashboard.software')}
        description={server?.name}
        action={id ? <ViewAll href={`/admin/servers/${id}/software`} /> : undefined}
      />
      <CardContent>
        {sw.isPending ? (
          <Skeleton className="h-52" />
        ) : (
          <ul className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-4">
            {installed.map((x) => (
              <li key={x.key}>
                <AppLink
                  href={`/admin/servers/${id}/software`}
                  className="flex h-full flex-col items-center gap-1.5 rounded-md border border-border px-2 py-3 text-center hover:border-border-strong hover:bg-surface-hover focus-visible:outline-2 focus-visible:outline-ring"
                >
                  <span className="grid size-9 place-items-center rounded-md bg-primary-soft text-sm font-semibold text-primary-text uppercase">
                    {x.name.slice(0, 2)}
                  </span>
                  <span className="w-full truncate text-sm font-medium">{x.name}</span>
                  <span
                    className={cn(
                      'text-xs tabular-nums',
                      x.state === 'upgradable' ? 'text-warning-text' : 'text-muted',
                    )}
                  >
                    {x.state === 'upgradable'
                      ? t('dashboard.swUpdate', { version: x.latest_version })
                      : x.installed_version}
                  </span>
                </AppLink>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

/** Bảng điều khiển theo mockup: số liệu lấy từ API (khớp các trang danh sách). */
export default function DashboardPage() {
  const { t } = useTranslation('admin');
  const fmt = useFmt();
  const { user } = useSession();
  const qc = useQueryClient();
  const [range, setRange] = useState<Range>('24h');
  const [scope, setScope] = useState('all');

  const summary = useQuery({
    queryKey: ['admin', 'dashboard'],
    queryFn: () => get('/api/v1/admin/dashboard/summary'),
    refetchInterval: 30_000, // D-106: dashboard poll 30 giây (không WebSocket)
  });
  const servers = useQuery({
    queryKey: ['admin', 'servers', 'all'],
    queryFn: () => list('/api/v1/admin/servers'),
  });
  const websites = useQuery({
    queryKey: ['admin', 'websites', 'all'],
    queryFn: () => list('/api/v1/admin/websites'),
  });
  const packages = useQuery({
    queryKey: ['admin', 'packages', 'all'],
    queryFn: () => list('/api/v1/admin/hosting-packages'),
    enabled: user.role === 'SUPER_ADMIN',
  });
  const activity = useQuery({
    queryKey: ['admin', 'audit', 'recent'],
    queryFn: () => get('/api/v1/admin/audit-logs', { query: { limit: 5, sort: '-at' } }),
  });
  const events = useQuery({
    queryKey: ['admin', 'security-events', 'recent'],
    queryFn: () => get('/api/v1/admin/security/events', { query: { limit: 3, sort: '-at' } }),
  });
  const serverIds = (servers.data ?? []).map((s) => s.uuid);
  const net = useQueries({
    queries: serverIds.flatMap((id) =>
      (['net_in', 'net_out'] as const).map((metric) => ({
        queryKey: ['admin', 'metrics', id, metric, range],
        queryFn: () =>
          get('/api/v1/admin/metrics/servers/{id}', { path: { id }, query: { metric, range } }),
      })),
    ),
  });

  const s = summary.data;
  const srv = servers.data ?? [];
  const online = srv.filter((x) => x.status === 'ready').length;

  // Lưu lượng mạng: cộng các server theo từng mốc thời gian.
  const byTime = new Map<string, { time: string; in: number; out: number }>();
  net.forEach((q, i) => {
    const key = i % 2 === 0 ? 'in' : 'out';
    for (const [ts, v] of q.data?.points ?? []) {
      const row = byTime.get(ts) ?? { time: ts, in: 0, out: 0 };
      row[key] += (v * 8) / 1_000_000; // Mbps
      byTime.set(ts, row);
    }
  });
  const netRows = [...byTime.values()].map((r) => ({
    time: range === '7d' ? fmt.date(r.time) : r.time.slice(11, 16),
    in: Math.round(r.in),
    out: Math.round(r.out),
  }));
  const lastNet = netRows.at(-1);

  const sites = websites.data ?? [];

  const pkgName = new Map((packages.data ?? []).map((p) => [p.code, p.name]));
  const dist = (s?.package_distribution ?? []).filter((p) => p.accounts > 0);
  const distTotal = dist.reduce((a, p) => a + p.accounts, 0);

  const refresh = () => void qc.invalidateQueries({ queryKey: ['admin'] });

  // Server đang xem trên các thẻ trạng thái (kiểu aaPanel nhưng nhiều máy chủ): "all" = cộng dồn.
  const sel = scope === 'all' ? undefined : srv.find((x) => x.uuid === scope);
  const scoped = sel ? [sel] : srv;
  const load = scoped.reduce((a, x) => a + (x.resources.load_1m ?? 0), 0);
  const loadCores = scoped.reduce((a, x) => a + x.resources.cpu_cores, 0);
  const loadPct = loadCores ? (load * 100) / loadCores : 0;
  const loadState = loadPct >= 90 ? 'high' : loadPct >= 70 ? 'busy' : 'normal';
  const sum = (f: (x: (typeof srv)[number]) => number) => scoped.reduce((a, x) => a + f(x), 0);
  const cpuUsed = sum((x) => (x.resources.cpu_cores * x.resources.cpu_pct) / 100);
  const ramT = sum((x) => x.resources.ram_mb);
  const ramU = sum((x) => x.resources.ram_used_mb);
  const diskT = sum((x) => x.resources.disk_mb);
  const diskU = sum((x) => x.resources.disk_used_mb);
  const stopped = sites.filter((w) => w.status !== 'ready').length;

  return (
    <>
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <h1 className="sr-only">{t('dashboard.welcome', { name: user.name })}</h1>
        <div
          role="radiogroup"
          aria-label={t('dashboard.scope')}
          className="flex min-w-0 gap-1 overflow-x-auto rounded-lg border border-border bg-surface p-1"
        >
          {[{ uuid: 'all', name: t('dashboard.allServers') }, ...srv].map((x) => (
            <button
              key={x.uuid}
              type="button"
              role="radio"
              aria-checked={scope === x.uuid}
              onClick={() => setScope(x.uuid)}
              className={cn(
                'shrink-0 cursor-pointer rounded-md px-3 py-1 text-sm whitespace-nowrap text-muted hover:bg-surface-hover hover:text-fg focus-visible:outline-2 focus-visible:outline-ring',
                scope === x.uuid && 'bg-primary-soft font-medium text-primary-text',
              )}
            >
              {x.name}
            </button>
          ))}
        </div>
        <div className="ml-auto flex items-center gap-2">
          {s && (
            <span className="hidden text-sm text-muted sm:inline">
              {t('dashboard.updated', { time: fmt.dateTime(s.updated_at) })}
            </span>
          )}
          <Button
            variant="outline"
            size="icon"
            onClick={refresh}
            aria-label={t('dashboard.refresh')}
          >
            <RefreshCw aria-hidden />
          </Button>
        </div>
      </div>

      {summary.isError && (
        <div className="mb-4">
          <ErrorState error={summary.error} onRetry={() => void summary.refetch()} />
        </div>
      )}

      <section
        aria-label={t('dashboard.resources')}
        className="grid grid-cols-2 gap-3 xl:grid-cols-4"
      >
        {servers.isPending ? (
          Array.from({ length: 4 }, (_, i) => <Skeleton key={i} className="h-30" />)
        ) : (
          <>
            <ResourceCard
              title={t(`dashboard.load.${loadState}`)}
              label={t('dashboard.load.label')}
              value={loadPct}
              detail={t('dashboard.load.detail', { value: fmt.num(load, 2) })}
              thresholds={{ warn: 70, danger: 90 }}
            />
            <ResourceCard
              title={t('dashboard.cpu')}
              label={t('dashboard.cpu')}
              value={loadCores ? (cpuUsed * 100) / loadCores : 0}
              detail={t('dashboard.cores', { count: loadCores })}
              thresholds={{ warn: 75, danger: 90 }}
            />
            <ResourceCard
              title={t('dashboard.ram')}
              label={t('dashboard.ram')}
              value={ramT ? (ramU * 100) / ramT : 0}
              detail={`${fmt.mb(ramU)} / ${fmt.mb(ramT)}`}
              thresholds={{ warn: 80, danger: 92 }}
            />
            <ResourceCard
              title={t('dashboard.disk')}
              label={t('dashboard.disk')}
              value={diskT ? (diskU * 100) / diskT : 0}
              detail={`${fmt.mb(diskU)} / ${fmt.mb(diskT)}`}
              thresholds={{ warn: 80, danger: 90 }}
            />
          </>
        )}
      </section>

      <Card className="mt-3">
        <CardHeader title={t('dashboard.overview')} />
        <CardContent className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
          {s === undefined ? (
            Array.from({ length: 5 }, (_, i) => <Skeleton key={i} className="h-18" />)
          ) : (
            <>
              <OverviewTile
                href="/admin/websites"
                icon={Globe}
                title={t('dashboard.stats.websites')}
                main={t('dashboard.ov.running', { count: sites.length - stopped })}
                side={t('dashboard.ov.stopped', { count: stopped })}
                foot={t('dashboard.ov.all', { count: s.counts.websites ?? 0 })}
              />
              <OverviewTile
                href="/admin/databases"
                icon={Database}
                title={t('dashboard.stats.databases')}
                main={t('dashboard.ov.all', { count: s.counts.databases ?? 0 })}
              />
              <OverviewTile
                href="/admin/hosting-accounts"
                icon={Boxes}
                title={t('dashboard.stats.accounts')}
                main={t('dashboard.ov.all', { count: s.counts.hosting_accounts ?? 0 })}
                foot={t('dashboard.stats.jobsRunning', { count: s.jobs_running })}
              />
              <OverviewTile
                href="/admin/servers"
                icon={Server}
                title={t('dashboard.stats.servers')}
                main={t('dashboard.stats.online', { count: online })}
                side={t('dashboard.ov.all', { count: s.counts.servers ?? 0 })}
              />
              <OverviewTile
                href="/admin/security"
                icon={ShieldAlert}
                title={t('dashboard.ov.security')}
                main={t('dashboard.ov.events', { count: s.security_events_24h })}
                foot={t('dashboard.ov.alerts', { count: s.alerts_firing })}
                tone={s.alerts_firing > 0 ? 'warning' : 'success'}
              />
            </>
          )}
        </CardContent>
      </Card>

      <div className="mt-3 grid gap-3 xl:grid-cols-2">
        <SoftwareCard server={sel ?? srv[0]} />
        <Card>
          <CardHeader
            title={t('dashboard.network')}
            action={
              <Select
                aria-label={t('dashboard.range')}
                className="h-8 w-32"
                value={range}
                onValueChange={(v) => setRange(v as Range)}
                options={(['1h', '24h', '7d'] as const).map((r) => ({
                  value: r,
                  label: t(`dashboard.ranges.${r}`),
                }))}
              />
            }
          />
          <CardContent>
            <dl className="mb-3 grid grid-cols-2 gap-2 rounded-md bg-surface-2 p-3 text-center sm:grid-cols-4">
              {(
                [
                  ['upload', lastNet?.out],
                  ['download', lastNet?.in],
                  ['peakUp', Math.max(0, ...netRows.map((r) => r.out))],
                  ['peakDown', Math.max(0, ...netRows.map((r) => r.in))],
                ] as const
              ).map(([k, v]) => (
                <div key={k}>
                  <dt className="text-xs text-muted">{t(`dashboard.net.${k}`)}</dt>
                  <dd className="font-semibold tabular-nums">{fmt.num(v ?? 0)} Mbps</dd>
                </div>
              ))}
            </dl>
            {netRows.length === 0 ? (
              <Skeleton className="h-52" />
            ) : (
              <AreaChart
                ariaLabel={t('dashboard.networkAria', { range: t(`dashboard.ranges.${range}`) })}
                data={netRows}
                xKey="time"
                unit=" Mbps"
                height={200}
                series={[
                  { key: 'in', label: t('dashboard.download') },
                  { key: 'out', label: t('dashboard.upload') },
                ]}
              />
            )}
          </CardContent>
        </Card>
      </div>

      <div className="mt-3 grid gap-3 xl:grid-cols-5">
        <Card className="xl:col-span-3">
          <CardHeader
            title={t('dashboard.serverList')}
            action={<ViewAll href="/admin/servers" />}
          />
          <CardContent className="flex flex-col divide-y divide-border p-0">
            {servers.isPending && <Skeleton className="m-5 h-32" />}
            {srv.map((x) => {
              const sv = s?.servers.find((y) => y.server.uuid === x.uuid);
              return (
                <div
                  key={x.uuid}
                  className="grid gap-3 px-5 py-3 sm:grid-cols-[1.4fr_2fr_auto] sm:items-center"
                >
                  <div className="min-w-0">
                    <AppLink
                      href={`/admin/servers/${x.uuid}`}
                      className="font-medium hover:underline"
                    >
                      {x.name}
                    </AppLink>
                    <p className="truncate text-sm text-muted">
                      {x.ip_addresses.at(-1)} · {x.role_tags.join(', ')}
                    </p>
                  </div>
                  <div className="grid grid-cols-3 gap-3">
                    {(
                      [
                        ['cpu', sv?.cpu_pct ?? x.resources.cpu_pct],
                        ['ram', sv?.ram_pct ?? 0],
                        ['disk', sv?.disk_pct ?? 0],
                      ] as const
                    ).map(([k, v]) => (
                      <div key={k} className="min-w-0">
                        <p className="text-xs text-muted tabular-nums">
                          {t(`dashboard.${k}`)} {fmt.pct(v)}
                        </p>
                        <ProgressBar
                          label={`${x.name} ${t(`dashboard.${k}`)}`}
                          value={v}
                          thresholds={{ warn: 75, danger: 90 }}
                        />
                      </div>
                    ))}
                  </div>
                  <StatusBadge status={x.status} />
                </div>
              );
            })}
          </CardContent>
        </Card>
        <Card className="xl:col-span-2">
          <CardHeader
            title={t('dashboard.activity')}
            action={<ViewAll href="/admin/audit-logs" />}
          />
          <CardContent>
            {activity.isPending ? (
              <Skeleton className="h-40" />
            ) : (
              <ul className="flex flex-col gap-3">
                {(activity.data ?? []).map((a) => (
                  <li key={a.uuid} className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="font-medium">{auditLabel(t, a.action)}</p>
                      <p className="truncate text-sm text-muted">
                        {a.actor?.name ?? t('dashboard.system')}
                        {a.server ? ` · ${a.server.name}` : ''}
                      </p>
                    </div>
                    <time
                      dateTime={a.at}
                      className="shrink-0 text-xs text-muted"
                      title={fmt.dateTime(a.at)}
                    >
                      {fmt.rel(a.at)}
                    </time>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="mt-3 grid gap-3 lg:grid-cols-3">
        <Card>
          <CardHeader title={t('dashboard.packageDist')} />
          <CardContent>
            {s === undefined ? (
              <Skeleton className="h-48" />
            ) : (
              <DonutChart
                ariaLabel={t('dashboard.packageAria', { count: distTotal })}
                data={dist.map((p) => ({
                  label: pkgName.get(p.code) ?? p.code,
                  value: p.accounts,
                }))}
                centerLabel={{ value: fmt.num(distTotal), caption: t('dashboard.accountsCaption') }}
              />
            )}
          </CardContent>
        </Card>
        <Card>
          <CardHeader
            title={t('dashboard.securityAlerts')}
            action={<ViewAll href="/admin/security" />}
          />
          <CardContent>
            {events.isPending ? (
              <Skeleton className="h-40" />
            ) : (
              <ul className="flex flex-col gap-3">
                {(events.data ?? []).map((e) => (
                  <li key={e.uuid} className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="font-medium">{e.message}</p>
                      <p className="truncate text-sm text-muted">
                        {e.source_ip ?? ''} {e.website ? `· ${e.website.primary_domain}` : ''}
                      </p>
                    </div>
                    <div className="flex shrink-0 flex-col items-end gap-1">
                      <SeverityBadge severity={e.severity} />
                      <time dateTime={e.at} className="text-xs text-muted">
                        {fmt.rel(e.at)}
                      </time>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
        <Card>
          <CardHeader
            title={t('dashboard.monAlerts')}
            action={<ViewAll href="/admin/monitoring/alerts" />}
          />
          <CardContent>
            {s === undefined ? (
              <Skeleton className="h-40" />
            ) : (s.alerts_recent ?? []).length === 0 ? (
              <p className="text-sm text-muted">{t('dashboard.monAlertsNone')}</p>
            ) : (
              <ul className="flex flex-col gap-3">
                {(s.alerts_recent ?? []).map((a) => (
                  <li key={a.uuid} className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="font-medium">{a.message ?? a.rule.name}</p>
                      <p className="truncate text-sm text-muted">
                        {a.rule.name}
                        {a.server ? ` · ${a.server.name}` : ''}
                      </p>
                    </div>
                    <div className="flex shrink-0 flex-col items-end gap-1">
                      <StatusBadge status={a.state} />
                      <time dateTime={a.started_at} className="text-xs text-muted">
                        {fmt.rel(a.started_at)}
                      </time>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>
      <SystemStatusCard />
    </>
  );
}
